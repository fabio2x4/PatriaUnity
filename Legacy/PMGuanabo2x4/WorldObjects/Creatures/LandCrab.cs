using System;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Models;
using PMGuanabo2x4.Services.Combat;
using PMGuanabo2x4.Sprites;

namespace PMGuanabo2x4.Creatures
{
    /// <summary>
    /// A red land crab on the beach. It potters about its spot, takes fright when he comes at it or
    /// crowds it, warns the crabs near it, and scuttles sideways to its hole and ducks in, peeking out
    /// once he has gone. With no hole, or with him between it and its hole, it runs; cornered, it raises
    /// its claws and pinches him if he steps into it. A stand-in until Fabio draws it.
    /// </summary>
    public sealed class LandCrab : Walker
    {
        private enum Mind { Idle, Flee, Duck, Hidden, Peek, Threat, Pinch }

        private Mind mind = Mind.Idle;
        private float clock;
        private float time;
        private float wanderTo;
        private float rest;
        private float fleeTo;
        private float fearX;
        private float calm;
        private float cooldown;
        private bool landed;
        private float lastHimX = float.NaN;

        //--- Where the parts join, in each picture's own pixels, read off art/props.
        private static readonly Vector2 ShellOrigin = new Vector2(24, 18);
        private static readonly Vector2 ShoulderAt = new Vector2(40, 18);
        private static readonly Vector2 ClawOrigin = new Vector2(3, 8);
        private static readonly Vector2 LegOrigin = new Vector2(2, 4);
        private static readonly Vector2 LegFoot = new Vector2(28, 14);
        private static readonly Vector2 HoleOrigin = new Vector2(20, 3);

        /// <summary>Hips along the shell's right side, front to back.</summary>
        private static readonly Vector2[] HipAt = { new Vector2(39, 20), new Vector2(36, 23), new Vector2(32, 25) };

        /// <summary>Shell height over the sand: standing, eyes out of the hole, and down it.</summary>
        private const float Standing = 18.0f;
        private const float PeekLift = -10.0f;
        private const float DownLift = -32.0f;

        private const float WalkSpeed = 40.0f;
        private const float FleeSpeed = 260.0f;

        /// <summary>He frightens it coming at it inside Notice, or just by being inside Crowd.</summary>
        private const float Notice = 230.0f;
        private const float Crowd = 120.0f;

        /// <summary>How far off he must be, and for how long, before it comes up again.</summary>
        private const float Calm = 300.0f;
        private const float CalmSeconds = 1.5f;

        /// <summary>How far its fright carries to the crabs around it.</summary>
        private const float WarnRadius = 200.0f;

        private readonly Texture2D shell, claw, leg, hole;
        private readonly float home;

        //--- The pose now, eased toward what the mind wants. Degrees, clockwise on screen, 0 pointing out.
        private float lift = Standing;
        private readonly float[] clawAngle = { 25, 25 };
        private float lunge;
        private float gait;

        public LandCrab(Level level, CreatureModel model)
            : base(level, model)
        {
            shell = Load("PR041LANDSHELL");
            claw = Load("PR042LANDCLAW");
            leg = Load("PR043LANDLEG");
            hole = Load("PR044CRABHOLE");
            home = Root.X;
            wanderTo = home;
            rest = 1.0f + (float)Game2x4.rnd.NextDouble() * 2.0f;
        }

        private bool HasHole { get { return model.BurrowX > 0.0f; } }

        /// <summary>The run it keeps to: its MinX–MaxX, or a stretch round its spot if the file gives none.</summary>
        private float Left { get { return model.MinX > 0.0f ? model.MinX : home - 400.0f; } }
        private float Right { get { return model.MaxX > 0.0f ? model.MaxX : home + 400.0f; } }

        public override bool Present { get { return true; } }

        /// <summary>Its shell's top, standing.</summary>
        protected override float Height { get { return (Standing + 14.0f) * Scale; } }

        public override Rectangle Body
        {
            get
            {
                float s = Scale;
                return new Rectangle((int)(Root.X - (22 * s)), (int)(Root.Y - lift - (14 * s)), (int)(44 * s), (int)(26 * s));
            }
        }

        public override Rectangle Bounds
        {
            get
            {
                float s = Scale;
                int x = (int)Math.Min(Root.X - (60 * s), HasHole ? model.BurrowX - 30 : float.MaxValue);
                int right = (int)Math.Max(Root.X + (60 * s), HasHole ? model.BurrowX + 30 : float.MinValue);
                return new Rectangle(x, (int)(Root.Y - (80 * s)), right - x, (int)(100 * s));
            }
        }

        /// <summary>A kick only sends it running; it is not the fight.</summary>
        public override KickResult Kicked(int fromSide)
        {
            if (mind != Mind.Hidden && mind != Mind.Duck)
            {
                Frighten(Root.X - (fromSide * 50.0f), true);
            }

            return KickResult.Missed;
        }

        public override void Alarm(float fromX)
        {
            if (mind == Mind.Idle)
            {
                Trace("is warned off");
                Frighten(fromX, false);
            }
        }

        /// <summary>A stone knocked down near it frightens it away from the knock, and the beach with it.</summary>
        public override void Hear(Vector2 at)
        {
            if (mind == Mind.Idle || mind == Mind.Peek)
            {
                Trace("takes fright at a stone at " + (int)at.X);
                Frighten(at.X, true);
            }
        }

        public override bool Struck(Vector2 at)
        {
            Hear(at);
            return true;
        }

        public override void Update(float elapsed, UserControlledSprite player)
        {
            if (elapsed <= 0.0f)
            {
                return;
            }

            time += elapsed;
            clock += elapsed;
            cooldown = Math.Max(0.0f, cooldown - elapsed);

            Rectangle him = player.CollisionRectangle;
            float dx = him.Center.X - Root.X;
            float moving = float.IsNaN(lastHimX) ? 0.0f : (him.Center.X - lastHimX) / elapsed;
            lastHimX = him.Center.X;

            //--- Coming at it: moving its way at more than a stroll.
            bool coming = Math.Sign(moving) == -Math.Sign(dx) && Math.Abs(moving) > 60.0f;
            bool scared = Math.Abs(dx) < Crowd || (coming && Math.Abs(dx) < Notice);
            float before = Root.X;

            Think(elapsed, player, him, dx, scared);
            Settle(elapsed);

            gait += Math.Abs(Root.X - before) / 6.0f;
            Pose(elapsed, dx);
        }

        private void Go(Mind next)
        {
            if (next != mind)
            {
                Trace(mind + " -> " + next + " at " + (int)Root.X + ", " + time.ToString("F2") + "s");
            }

            mind = next;
            clock = 0.0f;
            landed = false;
        }

        //--- Takes fright at him standing at that x, warning the others if it saw him itself.
        private void Frighten(float fromX, bool warn)
        {
            fearX = fromX;
            int away = Root.X >= fromX ? 1 : -1;

            //--- Its hole, unless he stands between it and the hole; then away from him to the end of its run.
            bool holeClear = HasHole && (Math.Sign(model.BurrowX - Root.X) != -away || Math.Abs(model.BurrowX - Root.X) + 30.0f < Math.Abs(fromX - Root.X));
            //--- Each stops a little short of the end, by its own amount, so a cornered few stand apart.
            float shy = ((int)home / 10 % 4) * 16.0f;
            fleeTo = holeClear ? model.BurrowX : (away > 0 ? Right - shy : Left + shy);
            Go(Mind.Flee);

            if (warn)
            {
                level.AlarmCreatures(this, fromX, WarnRadius);
            }
        }

        private void Think(float elapsed, UserControlledSprite player, Rectangle him, float dx, bool scared)
        {
            switch (mind)
            {
                case Mind.Idle:
                    if (scared)
                    {
                        Trace("takes fright at " + (int)Math.Abs(dx));
                        Frighten(him.Center.X, true);
                        break;
                    }

                    //--- Potters about its spot: a few steps, a rest.
                    rest -= elapsed;
                    if (rest <= 0.0f)
                    {
                        wanderTo = MathHelper.Clamp(home + (((float)Game2x4.rnd.NextDouble() * 2.0f) - 1.0f) * 30.0f, Left, Right);
                        rest = 1.5f + (float)Game2x4.rnd.NextDouble() * 2.5f;
                    }

                    StepToward(wanderTo, WalkSpeed * elapsed);
                    if (Blocked)
                    {
                        wanderTo = Root.X;
                    }
                    break;

                case Mind.Flee:
                    StepToward(fleeTo, FleeSpeed * elapsed);

                    if (Math.Abs(fleeTo - Root.X) < 2.0f || Blocked)
                    {
                        if (HasHole && fleeTo == model.BurrowX && !Blocked)
                        {
                            Go(Mind.Duck);
                        }
                        else
                        {
                            Go(Math.Abs(dx) < Notice ? Mind.Threat : Mind.Idle);
                        }
                    }
                    break;

                case Mind.Duck:
                    if (clock >= 0.2f)
                    {
                        calm = 0.0f;
                        Go(Mind.Hidden);
                    }
                    break;

                case Mind.Hidden:
                    calm = Math.Abs(dx) > Calm ? calm + elapsed : 0.0f;
                    if (calm >= CalmSeconds)
                    {
                        Go(Mind.Peek);
                    }
                    break;

                case Mind.Peek:
                    if (scared || Math.Abs(dx) < Notice)
                    {
                        Go(Mind.Duck);
                    }
                    else if (clock >= 1.4f)
                    {
                        wanderTo = Root.X;
                        Go(Mind.Idle);
                    }
                    break;

                case Mind.Threat:
                    //--- Its back to the end of its run: once he is past it, or the way to its hole is open, it goes.
                    int away = dx > 0 ? -1 : 1;
                    bool roomBehind = away > 0 ? Root.X < Right - 70.0f : Root.X > Left + 70.0f;
                    if (roomBehind || (HasHole && Math.Sign(model.BurrowX - Root.X) == away))
                    {
                        Frighten(him.Center.X, false);
                    }
                    else if (Math.Abs(dx) > Notice && clock > 0.8f)
                    {
                        Go(Mind.Idle);
                    }
                    else if (cooldown <= 0.0f && Reach(dx).Intersects(him))
                    {
                        Go(Mind.Pinch);
                    }
                    break;

                case Mind.Pinch:
                    if (!landed && clock >= 0.1f && Reach(dx).Intersects(him) && !player.IsDead() && !player.IsInvulnerable)
                    {
                        landed = true;
                        Trace("pinches him for " + model.Damage);
                        player.TakeHit(new DamageInfo
                        {
                            Amount = model.Damage,
                            Direction = new Vector2(Math.Sign(dx), -0.3f),
                            Knockback = 240f,
                            KnockUp = 140f,
                            HitStopFrames = 3,
                        });
                    }

                    if (clock >= 0.3f)
                    {
                        cooldown = 0.9f;
                        Go(Mind.Threat);
                    }
                    break;
            }
        }

        /// <summary>The sand under that x, looked for from a little above where it was; unchanged over a gap.</summary>
        private float GroundAt(float x, float near)
        {
            float y = GroundFrom(x, near - 80.0f);
            return y == float.MaxValue ? near : y;
        }

        /// <summary>The mouth of its hole, on the sand there.</summary>
        private float HoleY
        {
            get
            {
                if (float.IsNaN(holeY))
                {
                    holeY = GroundAt(model.BurrowX, model.Position.Y);
                }

                return holeY;
            }
        }

        private float holeY = float.NaN;

        /// <summary>What its claw on his side reaches.</summary>
        private Rectangle Reach(float dx)
        {
            float s = Scale;
            int width = (int)(46 * s);
            return new Rectangle(dx >= 0 ? (int)Root.X : (int)Root.X - width, (int)(Root.Y - (40 * s)), width, (int)(40 * s));
        }

        private void StepToward(float x, float by)
        {
            StrideToward(x, by, Math.Min(Left, x), Math.Max(Right, x));
        }

        //--- The pose each part eases toward, by what the mind is doing.
        private void Pose(float elapsed, float dx)
        {
            float wantLift = mind == Mind.Duck || mind == Mind.Hidden ? DownLift
                : mind == Mind.Peek ? (clock < 1.1f ? PeekLift : Standing)
                : Standing;
            lift = Ease(lift, wantLift, mind == Mind.Duck ? 18.0f : 8.0f, elapsed);

            int toward = dx >= 0 ? 1 : -1;
            lunge = Ease(lunge, mind == Mind.Pinch && clock < 0.2f ? 8.0f : 0.0f, 25.0f, elapsed);

            for (int i = 0; i < 2; i++)
            {
                int side = i == 0 ? 1 : -1;
                float c;

                if (mind == Mind.Threat || mind == Mind.Pinch)
                {
                    //--- Claws up and waving at him; the one on his side snaps out to pinch.
                    c = side == toward && mind == Mind.Pinch && clock < 0.2f ? 5.0f : -55.0f + ((float)Math.Sin((time * 9.0f) + (i * 1.5f)) * 12.0f);
                }
                else if (mind == Mind.Flee || mind == Mind.Duck)
                {
                    c = 50.0f;
                }
                else
                {
                    c = 25.0f + ((float)Math.Sin((time * 2.1f) + (i * 2.0f)) * 6.0f);
                }

                clawAngle[i] = Ease(clawAngle[i], c, 14.0f, elapsed);
            }
        }

        private Vector2 ShellPivot
        {
            get
            {
                float bob = mind == Mind.Threat ? (float)Math.Abs(Math.Sin(time * 9.0f)) * 2.0f : 0.0f;
                float lean = mind == Mind.Pinch ? lunge * Math.Sign(lastHimX - Root.X) : 0.0f;
                return new Vector2(Root.X + lean, Root.Y - (lift * Scale) - bob);
            }
        }

        private Vector2 OnShell(Vector2 rightAt, int side)
        {
            Vector2 at = side > 0 ? rightAt : new Vector2(shell.Width - rightAt.X, rightAt.Y);
            return ShellPivot + ((at - ShellOrigin) * Scale);
        }

        public override void Draw(SpriteBatch batch)
        {
            float s = Scale;
            Color ink = Color.White;

            if (HasHole)
            {
                batch.Draw(hole, new Vector2(model.BurrowX, HoleY), null, ink, 0.0f, HoleOrigin, s, SpriteEffects.None, 0.131f);
            }

            bool walking = mind == Mind.Flee || (mind == Mind.Idle && Math.Abs(wanderTo - Root.X) > 1.0f);
            float footReach = (LegFoot - LegOrigin).Length() * s;
            float footBend = (float)Math.Atan2(LegFoot.Y - LegOrigin.Y, LegFoot.X - LegOrigin.X);

            for (int i = 0; i < 2; i++)
            {
                int side = i == 0 ? 1 : -1;

                //--- Each leg turned so its foot finds the sand, stepping in turn as it scuttles.
                for (int k = 0; k < HipAt.Length; k++)
                {
                    Vector2 hip = OnShell(HipAt[k], side);
                    float drop = MathHelper.Clamp((Root.Y - hip.Y) / footReach, -1.0f, 1.0f);
                    float step = walking ? (float)Math.Sin(gait + (k * 2.1f) + (i * MathHelper.Pi)) * 0.35f : 0.0f;
                    float turn = (float)Math.Asin(drop) - footBend + step;
                    Part(batch, leg, hip, LegOrigin, Outward(turn, side), side, 0.1449f - (k * 0.00002f) - (i * 0.00001f) - Own, ink);
                }

                Vector2 shoulder = OnShell(ShoulderAt, side);
                Part(batch, claw, shoulder, ClawOrigin, Outward(MathHelper.ToRadians(clawAngle[i]), side), side, 0.1446f - (i * 0.00001f) - Own, ink);
            }

            batch.Draw(shell, ShellPivot, null, ink, 0.0f, ShellOrigin, s, SpriteEffects.None, 0.1447f - Own);
        }
    }
}
