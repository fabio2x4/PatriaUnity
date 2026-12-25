using System;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Models;
using PMGuanabo2x4.Particles;
using PMGuanabo2x4.Services;
using PMGuanabo2x4.Services.Combat;
using PMGuanabo2x4.Sprites;

namespace PMGuanabo2x4.Creatures
{
    /// <summary>
    /// A giant crab guarding its burrow, seen from the front, so it never turns: the claw on his side
    /// strikes. It wakes as he comes, keeps itself between him and the burrow, raises a claw and slams
    /// it into the sand, and is only hurt while that claw is stuck. Each hurt makes it quicker; after
    /// the last it runs for the burrow and digs in. Drawn as a cut-out of SVG parts posed here, a
    /// stand-in until Fabio draws it.
    /// </summary>
    public sealed class GiantCrab : Walker
    {
        private enum Mind { Buried, Rising, Guard, WindUp, Slam, Stuck, Recover, SweepWindUp, Sweep, Hurt, Flee, Dig, Hidden }

        private Mind mind = Mind.Buried;
        private float clock;
        private int hits;
        private int strikeSide = 1;
        private float cooldown;
        private float feint;
        private bool landed;

        //--- Where the parts join, in each picture's own pixels, read off art/props.
        private static readonly Vector2 ShellOrigin = new Vector2(140, 126);
        private static readonly Vector2 EyeAt = new Vector2(162, 10);
        private static readonly Vector2 EyeOrigin = new Vector2(12, 58);
        private static readonly Vector2 ShoulderAt = new Vector2(196, 104);
        private static readonly Vector2 ArmOrigin = new Vector2(6, 23);
        private static readonly Vector2 WristAt = new Vector2(114, 23);
        private static readonly Vector2 ClawOrigin = new Vector2(6, 44);
        private static readonly Vector2 HingeAt = new Vector2(104, 20);
        private static readonly Vector2 ClawTipAt = new Vector2(146, 46);
        private static readonly Vector2 PincerOrigin = new Vector2(6, 15);
        private static readonly Vector2 ThighOrigin = new Vector2(6, 12);
        private static readonly Vector2 ShinOrigin = new Vector2(5, 10);
        private const float Thigh = 85.0f;
        private const float Shin = 93.0f;

        /// <summary>Hips along the shell's right side, front to back, and how far out each foot stands.</summary>
        private static readonly Vector2[] HipAt = { new Vector2(252, 86), new Vector2(236, 100), new Vector2(220, 110), new Vector2(200, 118) };
        private static readonly float[] FootOut = { 236, 200, 162, 124 };

        /// <summary>Body height over the sand: standing, buried with its eyes out, and gone.</summary>
        private const float Standing = 64.0f;
        private const float BuriedLift = -112.0f;
        private const float GoneLift = -300.0f;

        private const float WalkSpeed = 120.0f;
        private const float FleeSpeed = 300.0f;

        /// <summary>Centre to him that it wants: a slam's length, so the strike is always the thing to watch.</summary>
        private const float Keep = 230.0f;

        /// <summary>Under this it sweeps him off instead of slamming.</summary>
        private const float TooClose = 130.0f;

        /// <summary>Over this it slams nothing and only closes in.</summary>
        private const float SlamReach = 330.0f;

        private Texture2D shell, eye, arm, claw, pincer, thighTex, shinTex, sand;

        //--- The pose now, eased toward what the mind wants. Degrees, clockwise on screen, 0 pointing out.
        private float lift = BuriedLift;
        private float tilt;
        private readonly float[] armAngle = { 30, 30 };
        private readonly float[] clawAngle = { -60, -60 };
        private readonly float[] pinch = { 0.25f, 0.25f };
        private float gait;
        private float flash;
        private float time;

        //--- A blow's answer: the shell thrown aside and easing back, and a beat where it freezes.
        private float recoil;
        private float hitStop;
        private float eyeFold;

        public GiantCrab(Level level, CreatureModel model)
            : base(level, model)
        {
            shell = Load("PR027CRABSHELL");
            eye = Load("PR028CRABEYE");
            arm = Load("PR029CRABARM");
            claw = Load("PR030CRABCLAW");
            pincer = Load("PR031CRABPINCER");
            thighTex = Load("PR032CRABLEGA");
            shinTex = Load("PR033CRABLEGB");
            sand = Load("PR034SANDA");

            if (model.WakesAtX <= 0.0f)
            {
                mind = Mind.Guard;
                lift = Standing;
            }
        }

        public override bool Present { get { return mind != Mind.Hidden; } }

        /// <summary>Its shell's top standing: a rock lower than that it is stopped by, a step it walks up.</summary>
        protected override float Height { get { return (Standing + 120.0f) * Scale; } }

        public override Rectangle Body
        {
            get
            {
                float s = Scale;
                return new Rectangle((int)(Root.X - (128 * s)), (int)(Root.Y - lift - (120 * s)), (int)(256 * s), (int)(120 * s));
            }
        }

        public override Rectangle Bounds
        {
            get
            {
                float s = Scale;
                return new Rectangle((int)(Root.X - (420 * s)), (int)(Root.Y - lift - (460 * s)), (int)(840 * s), (int)(520 * s));
            }
        }

        /// <summary>True while its claw is in the sand: the one moment a kick hurts it.</summary>
        private bool Open { get { return mind == Mind.Stuck; } }

        /// <summary>The shell, and while it is stuck the claw in the sand beside him, which is what he will kick.</summary>
        public override bool Reached(Rectangle reach)
        {
            return Body.Intersects(reach) || (Open && ClawSpan(strikeSide, 150).Intersects(reach));
        }

        /// <summary>A stone only rings on its shell.</summary>
        public override bool Struck(Vector2 at) { return Present; }

        public override KickResult Kicked(int fromSide)
        {
            if (mind == Mind.Hurt || mind == Mind.Flee || mind == Mind.Dig || mind == Mind.Buried || mind == Mind.Rising || !Present)
            {
                return KickResult.Missed;
            }

            if (!Open)
            {
                Trace("shrugs off a kick on its shell");
                AudioManager.PlayCue("smw_thud");
                recoil = fromSide * 6.0f;
                tilt += fromSide * 3.0f;
                return KickResult.Glanced;
            }

            hits++;
            Publish(model.HurtSignal);
            AudioManager.PlayCue("Growl09");
            level.ShakeCamera(4.0f);
            flash = 0.5f;
            hitStop = 0.12f;
            recoil = fromSide * 34.0f;
            tilt += fromSide * 14.0f;
            Spray(shell, Around(WristOf(strikeSide), 70, 60), 0.12f);
            Trace("is hurt, " + hits + " of " + model.Hits);
            Go(hits >= model.Hits ? Mind.Flee : Mind.Hurt);

            if (mind == Mind.Flee)
            {
                Publish(model.FleeSignal);
            }

            return KickResult.Hurt;
        }

        public override void Update(float elapsed, UserControlledSprite player)
        {
            if (elapsed <= 0.0f || !Present)
            {
                return;
            }

            flash = Math.Max(0.0f, flash - elapsed);

            if (hitStop > 0.0f)
            {
                hitStop -= elapsed;
                return;
            }

            time += elapsed;
            clock += elapsed;
            cooldown = Math.Max(0.0f, cooldown - elapsed);
            recoil = Ease(recoil, 0.0f, 7.0f, elapsed);

            Rectangle him = player.CollisionRectangle;
            float dx = him.Center.X - Root.X;
            float before = Root.X;

            Think(elapsed, player, him, dx);
            Settle(elapsed);
            Strike(player, him);

            gait += (Root.X - before) / 22.0f;
            Pose(elapsed);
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

        //--- What it wants to do now. Every timed step shortens as it is hurt, so the fight speeds up.
        private void Think(float elapsed, UserControlledSprite player, Rectangle him, float dx)
        {
            float urgency = 1.0f - (0.16f * hits);

            switch (mind)
            {
                case Mind.Buried:
                    if (him.Center.X >= model.WakesAtX)
                    {
                        Publish(model.WakeSignal);
                        AudioManager.PlayCue("Growl09");
                        level.ShakeCamera(6.0f);
                        Go(Mind.Rising);
                    }
                    break;

                case Mind.Rising:
                    if (clock >= 1.4f)
                    {
                        cooldown = 0.8f;
                        Go(Mind.Guard);
                    }
                    break;

                case Mind.Guard:
                    Guard(elapsed, him, dx);
                    break;

                case Mind.WindUp:
                    //--- The raised claw is the whole warning; once hurt it sometimes holds it a beat longer.
                    if (clock >= (0.75f * urgency) + feint)
                    {
                        Go(Mind.Slam);
                    }
                    break;

                case Mind.Slam:
                    if (clock >= 0.16f)
                    {
                        AudioManager.PlayCue("smw_thud");
                        level.ShakeCamera(5.0f);
                        Vector2 wrist, tip;
                        ClawJoints(strikeSide, out wrist, out tip);
                        Spray(sand, new Rectangle((int)tip.X - 50, (int)Root.Y - 24, 100, 24), 0.1f);
                        Go(Mind.Stuck);
                    }
                    break;

                case Mind.Stuck:
                    if (clock >= 1.3f * Math.Max(0.75f, urgency))
                    {
                        Go(Mind.Recover);
                    }
                    break;

                case Mind.Recover:
                    if (clock >= 0.35f)
                    {
                        cooldown = 0.6f + ((float)Game2x4.rnd.NextDouble() * 0.5f * urgency);
                        Go(Mind.Guard);
                    }
                    break;

                case Mind.SweepWindUp:
                    if (clock >= 0.3f * urgency)
                    {
                        Go(Mind.Sweep);
                    }
                    break;

                case Mind.Sweep:
                    if (clock >= 0.22f)
                    {
                        cooldown = 0.5f;
                        Go(Mind.Recover);
                    }
                    break;

                case Mind.Hurt:
                    //--- Backs off toward its burrow, then comes again sooner.
                    Step(Math.Sign(model.BurrowX - Root.X) * 70.0f * elapsed);
                    if (clock >= 0.6f)
                    {
                        cooldown = 0.3f;
                        Go(Mind.Guard);
                    }
                    break;

                case Mind.Flee:
                    float way = model.BurrowX - Root.X;
                    Stride(Math.Sign(way) * Math.Min(Math.Abs(way), FleeSpeed * elapsed));
                    if (Math.Abs(model.BurrowX - Root.X) < 2.0f || Blocked)
                    {
                        level.ShakeCamera(3.0f);
                        Go(Mind.Dig);
                    }
                    break;

                case Mind.Dig:
                    if (clock >= 1.3f)
                    {
                        Publish(model.HideSignal);
                        Go(Mind.Hidden);
                    }
                    break;
            }
        }

        /// <summary>Holds itself a slam's length from him on the burrow's side of him, and strikes when he is in reach.</summary>
        private void Guard(float elapsed, Rectangle him, float dx)
        {
            //--- Between him and the burrow: whichever side of him that is.
            int burrowSide = model.BurrowX >= him.Center.X ? 1 : -1;
            float wanted = MathHelper.Clamp(him.Center.X + (burrowSide * Keep), model.MinX, model.MaxX);

            //--- Far off, it goes back to its post over the burrow and waits.
            if (Math.Abs(dx) > 700.0f)
            {
                wanted = MathHelper.Clamp(model.BurrowX - 120.0f, model.MinX, model.MaxX);
            }

            float gap = wanted - Root.X;
            Step(Math.Sign(gap) * Math.Min(Math.Abs(gap), WalkSpeed * elapsed));

            if (cooldown > 0.0f)
            {
                return;
            }

            float reach = Math.Abs(dx);
            strikeSide = dx >= 0 ? 1 : -1;

            if (reach < TooClose)
            {
                Go(Mind.SweepWindUp);
            }
            else if (reach <= SlamReach)
            {
                feint = hits > 0 && Game2x4.rnd.NextDouble() < 0.4 ? 0.3f : 0.0f;
                Go(Mind.WindUp);
            }
        }

        private void Step(float by)
        {
            float to = MathHelper.Clamp(Root.X + by, Math.Min(model.MinX, model.BurrowX), Math.Max(model.MaxX, model.BurrowX));
            Stride(to - Root.X);
        }

        //--- What reaches him: the slam where the claw comes down, the sweep along the sand, and its legs if he walks into them.
        private void Strike(UserControlledSprite player, Rectangle him)
        {
            if (player.IsDead() || player.IsInvulnerable)
            {
                return;
            }

            if (mind == Mind.Slam && clock >= 0.08f && !landed)
            {
                Rectangle blow = ClawSpan(strikeSide, 90);
                if (blow.Intersects(him))
                {
                    landed = true;
                    Hurt(player, model.Damage, strikeSide);
                }
            }
            else if (mind == Mind.Sweep && !landed)
            {
                float s = Scale;
                Rectangle sweep = new Rectangle((int)(strikeSide > 0 ? Root.X : Root.X - (240 * s)), (int)(Root.Y - (80 * s)), (int)(240 * s), (int)(80 * s));
                if (sweep.Intersects(him))
                {
                    landed = true;
                    Hurt(player, model.Damage / 2, strikeSide);
                }
            }
            else if (mind == Mind.Guard || mind == Mind.WindUp || mind == Mind.SweepWindUp || mind == Mind.Recover)
            {
                //--- Walking into its legs or shell throws him back, lightly: it is a body, not a gap.
                float s = Scale;
                Rectangle legs = new Rectangle((int)(Root.X - (190 * s)), (int)(Root.Y - (70 * s)), (int)(380 * s), (int)(70 * s));
                if (legs.Intersects(him) || Body.Intersects(him))
                {
                    Hurt(player, Math.Max(1, model.Damage / 4), him.Center.X >= Root.X ? 1 : -1);
                }
            }
        }

        /// <summary>Bits of a picture flung from a spot and settling on the sand: sand where the claw lands, shell where it is hurt.</summary>
        private void Spray(Texture2D from, Rectangle where, float density)
        {
            where.Height = Math.Max(where.Height, (int)Root.Y - where.Top);
            level.ParticleEngines.Add(new ParticleEngine_Splinters(from, where, density));
        }

        private Rectangle Around(Vector2 at, int width, int height)
        {
            return new Rectangle((int)at.X - (width / 2), (int)at.Y - (height / 2), width, height);
        }

        private Vector2 WristOf(int side)
        {
            Vector2 wrist, tip;
            ClawJoints(side, out wrist, out tip);
            return wrist;
        }

        private void Hurt(UserControlledSprite player, int amount, int side)
        {
            Trace("hits him for " + amount);
            player.TakeHit(new DamageInfo
            {
                Amount = amount,
                Direction = new Vector2(side, -0.4f),
                Knockback = 420f,
                KnockUp = 240f,
                HitStopFrames = 5,
            });
        }

        /// <summary>The ground the claw on that side covers when it comes down, from the wrist to its point.</summary>
        private Rectangle ClawSpan(int side, int height)
        {
            Vector2 wrist, tip;
            ClawJoints(side, out wrist, out tip);
            float left = Math.Min(wrist.X, tip.X) - 20.0f;
            float right = Math.Max(wrist.X, tip.X) + 20.0f;
            return new Rectangle((int)left, (int)(Root.Y - height), (int)(right - left), height);
        }

        //--- The pose each part eases toward, by what the mind is doing.
        private void Pose(float elapsed)
        {
            float wantLift = mind == Mind.Buried ? BuriedLift
                : mind == Mind.Rising ? MathHelper.Lerp(BuriedLift, Standing, Smooth(Math.Min(1.0f, clock / 1.4f)))
                : mind == Mind.Dig ? MathHelper.Lerp(Standing, GoneLift, Smooth(Math.Min(1.0f, clock / 1.3f)))
                : mind == Mind.Slam || mind == Mind.Stuck ? Standing - 10.0f
                : Standing;
            lift = mind == Mind.Rising || mind == Mind.Dig ? wantLift : Ease(lift, wantLift, 8.0f, elapsed);

            float wantTilt = mind == Mind.WindUp ? -6.0f * strikeSide
                : mind == Mind.Slam || mind == Mind.Stuck ? 5.0f * strikeSide
                : mind == Mind.Hurt ? (float)Math.Sin(time * 40.0f) * 4.0f
                : mind == Mind.Dig ? (float)Math.Sin(time * 30.0f) * 3.0f
                : 0.0f;
            tilt = Ease(tilt, wantTilt, 10.0f, elapsed);
            eyeFold = Ease(eyeFold, mind == Mind.Hurt || mind == Mind.Flee ? 1.0f : 0.0f, 10.0f, elapsed);

            for (int i = 0; i < 2; i++)
            {
                int side = i == 0 ? 1 : -1;
                bool striking = side == strikeSide;
                float a, c, p;

                if (striking && mind == Mind.WindUp)
                {
                    a = -45; c = -115; p = 1.0f;
                }
                else if (striking && (mind == Mind.Slam || mind == Mind.Stuck))
                {
                    //--- Stuck, it wrenches at the claw: the shake says now.
                    float wrench = mind == Mind.Stuck ? (float)Math.Sin(time * 26.0f) * 5.0f : 0.0f;
                    a = 52 + wrench; c = 22 + wrench; p = 0.0f;
                }
                else if (striking && mind == Mind.SweepWindUp)
                {
                    a = 75; c = 70; p = 0.8f;
                }
                else if (striking && mind == Mind.Sweep)
                {
                    a = 12; c = 4; p = 0.1f;
                }
                else if (mind == Mind.Hurt)
                {
                    a = -15; c = -85; p = 0.7f;
                }
                else if (mind == Mind.Flee || mind == Mind.Dig || mind == Mind.Buried)
                {
                    a = 62; c = -25; p = 0.0f;
                }
                else
                {
                    //--- At rest it snaps now and then, which is most of what makes it look alive.
                    a = 30 + ((float)Math.Sin(time * 1.3f + i) * 4.0f);
                    c = -60 + ((float)Math.Sin(time * 1.7f + (i * 2)) * 5.0f);
                    p = Math.Sin(time * 2.3f + (i * 3)) > 0.85 ? 0.9f : 0.25f;
                }

                float rate = mind == Mind.Slam || mind == Mind.Sweep ? 30.0f : 9.0f;
                armAngle[i] = Ease(armAngle[i], a, rate, elapsed);
                clawAngle[i] = Ease(clawAngle[i], c, rate, elapsed);
                pinch[i] = Ease(pinch[i], p, 14.0f, elapsed);
            }
        }

        //--- The rig. Each side hangs off its own point of the shell; the left's limbs are the right's mirrored.

        private Vector2 ShellPivot
        {
            get { return new Vector2(Root.X + recoil, Root.Y - lift + ((float)Math.Sin(time * 3.0f) * 2.0f) + (Math.Abs(recoil) * 0.3f)); }
        }

        /// <summary>A point of the shell picture, on that side, where it is in the world with the shell's tilt.</summary>
        private Vector2 OnShell(Vector2 rightAt, int side)
        {
            Vector2 at = side > 0 ? rightAt : new Vector2(shell.Width - rightAt.X, rightAt.Y);
            return ShellPivot + Turn((at - ShellOrigin) * Scale, MathHelper.ToRadians(tilt));
        }

        private static int Index(int side) { return side > 0 ? 0 : 1; }

        /// <summary>Where the arm and claw on that side are: shoulder, wrist, hinge and the claw's point.</summary>
        private void Chain(int side, out Vector2 shoulder, out Vector2 wrist, out Vector2 hinge, out Vector2 tip)
        {
            int i = Index(side);
            float s = Scale;
            float armTurn = MathHelper.ToRadians(armAngle[i]);
            float clawTurn = MathHelper.ToRadians(clawAngle[i]);
            shoulder = OnShell(ShoulderAt, side);
            wrist = shoulder + Mirror(Turn((WristAt - ArmOrigin) * s, armTurn), side);
            hinge = wrist + Mirror(Turn((HingeAt - ClawOrigin) * s, clawTurn), side);
            tip = wrist + Mirror(Turn((ClawTipAt - ClawOrigin) * s, clawTurn), side);
        }

        private void ClawJoints(int side, out Vector2 wrist, out Vector2 tip)
        {
            Vector2 shoulder, hinge;
            Chain(side, out shoulder, out wrist, out hinge, out tip);
        }

        public override void Draw(SpriteBatch batch)
        {
            if (!Present)
            {
                return;
            }

            float s = Scale;
            float shellTurn = MathHelper.ToRadians(tilt);
            //--- Hurt, it blinks dark: red on a red shell would not show.
            Color ink = flash > 0.0f && ((int)(flash * 16.0f) % 2 == 0) ? new Color(90, 70, 60) : Color.White;
            bool walking = mind == Mind.Guard || mind == Mind.Flee || mind == Mind.Hurt;
            bool underSand = mind == Mind.Buried || (mind == Mind.Rising && lift < 30.0f);

            for (int i = 0; i < 2; i++)
            {
                int side = i == 0 ? 1 : -1;

                //--- Legs, behind the shell. Feet stride with the ground it covers and lift as they come forward.
                //--- Under the sand they stay folded away: the burrow's cut-away would show them reaching up.
                for (int k = 0; k < HipAt.Length && !underSand; k++)
                {
                    float phase = gait + (k * MathHelper.PiOver2) + (i * MathHelper.Pi);
                    Vector2 hip = OnShell(HipAt[k], side);
                    float reach = (FootOut[k] + (walking ? (float)Math.Sin(phase) * 16.0f : 0.0f)) * s;
                    float footX = Root.X + (side * reach);
                    Vector2 foot = new Vector2(footX, FootY(footX, Height * 0.5f) - (walking ? Math.Max(0.0f, (float)Math.Cos(phase)) * 14.0f * s : 0.0f));
                    Vector2 knee = Knee(hip, foot, Thigh * s, Shin * s, side);

                    Part(batch, thighTex, hip, ThighOrigin, Angle(hip, knee), side, 0.1475f - (k * 0.0001f), ink);
                    Part(batch, shinTex, knee, ShinOrigin, Angle(knee, foot), side, 0.1470f - (k * 0.0001f), ink);
                }

                //--- Eyes on their stalks, behind the shell's top edge, each looking about on its own.
                //--- Hurt, the eyes fold down flat to the shell.
                float look = eyeFold + ((float)Math.Sin((time * 0.9f) + (i * 1.7f)) * 0.12f * (1.0f - eyeFold));
                Vector2 socket = OnShell(EyeAt, side);
                if (side > 0)
                {
                    batch.Draw(eye, socket, null, ink, shellTurn + look, EyeOrigin, s, SpriteEffects.None, 0.1466f);
                }
                else
                {
                    batch.Draw(eye, socket, null, ink, shellTurn - look, new Vector2(eye.Width - EyeOrigin.X, EyeOrigin.Y), s, SpriteEffects.FlipHorizontally, 0.1466f);
                }
            }

            batch.Draw(shell, ShellPivot, null, ink, shellTurn, ShellOrigin, s, SpriteEffects.None, 0.1460f);

            //--- Arms and claws in front of the shell; the pincer hinges on the claw and opens upward.
            for (int i = 0; i < 2 && !underSand; i++)
            {
                int side = i == 0 ? 1 : -1;
                Vector2 shoulder, wrist, hinge, tip;
                Chain(side, out shoulder, out wrist, out hinge, out tip);

                float armTurn = MathHelper.ToRadians(armAngle[i]);
                float clawTurn = MathHelper.ToRadians(clawAngle[i]);
                float pincerTurn = clawTurn - MathHelper.ToRadians(38.0f * pinch[i]);

                Part(batch, arm, shoulder, ArmOrigin, Outward(armTurn, side), side, 0.1455f, ink);
                Part(batch, pincer, hinge, PincerOrigin, Outward(pincerTurn, side), side, 0.1453f, ink);
                Part(batch, claw, wrist, ClawOrigin, Outward(clawTurn, side), side, 0.1451f, ink);
            }
        }

        /// <summary>Two-bone reach from hip to foot, the knee bent up and outward, the way a crab's is.</summary>
        private static Vector2 Knee(Vector2 hip, Vector2 foot, float a, float b, int side)
        {
            Vector2 span = foot - hip;
            float d = MathHelper.Clamp(span.Length(), Math.Abs(a - b) + 1.0f, a + b - 1.0f);
            float bend = (float)Math.Acos(MathHelper.Clamp(((a * a) + (d * d) - (b * b)) / (2.0f * a * d), -1.0f, 1.0f));
            float toward = (float)Math.Atan2(span.Y, span.X) - (side * bend);
            return hip + (new Vector2((float)Math.Cos(toward), (float)Math.Sin(toward)) * a);
        }
    }
}
