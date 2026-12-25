using System;
using System.Collections.Generic;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Models;
using PMGuanabo2x4.Services.Combat;
using PMGuanabo2x4.Sprites;

namespace PMGuanabo2x4.Creatures
{
    /// <summary>
    /// An avispero hanging under a limb (BP1896NEST by tools/ballpen/wasps.py, hung at Position by its stalk), a few wasps about it. A blow,
    /// a stone, the machete or WakesOn brings it down; it breaks where it lands (BP1897NESTDOWN) and the wasps go for whatever is nearest:
    /// him, or a wild dog or boar, which runs from the chapter. On him they sting now and then for FollowSeconds, then rise and are gone;
    /// a run outpaces them, and a wild animal they pass on the way is stung too.
    /// </summary>
    public sealed class Nest : Creature
    {
        private enum Mind { Hanging, Falling, Down, Gone }

        private const string WaspSheet = "BP1898WASPS";
        private const string Fallen = "BP1897NESTDOWN";

        /// <summary>The stalk on the limb in the nest's picture (wasps.py NEST_HANG, with the Pad build.py grew).</summary>
        private static readonly Vector2 Hang = new Vector2(48, 18);

        /// <summary>The comb in the nest's picture, where a blow lands.</summary>
        private static readonly Rectangle Comb = new Rectangle(24, 46, 60, 46);

        private const int Wasps = 11;
        private const int Idle = 3;
        private const float Gravity = 1500.0f;
        private const float Speed = 230.0f;
        private const float Reach = 70.0f;
        private const float StingEvery = 1.3f;
        private const float LeaveSeconds = 3.0f;

        /// <summary>How far the swarm looks for another wild thing once it has stung one.</summary>
        private const float NextReach = 600.0f;

        private readonly Texture2D nest, fallen, sheet;
        private readonly int frames;
        private readonly float[] phase = new float[Wasps];
        private readonly float[] radius = new float[Wasps];
        private readonly Vector2 hangAt;

        private Mind mind = Mind.Hanging;
        private Vector2 at;
        private float fall;
        private float spin;
        private float time;
        private float sway;

        /// <summary>The swarm: its middle, what it goes for (null for him), how long it has left, and whether it is leaving.</summary>
        private bool loose;
        private Vector2 swarm;
        private Creature quarry;
        private float chase;
        private float sting;
        private bool leaving;
        private float left;
        private bool landPending;

        public Nest(Level level, CreatureModel model)
            : base(level, model)
        {
            nest = Load(string.IsNullOrWhiteSpace(model.TextureName) ? "BP1896NEST" : model.TextureName);
            fallen = Load(Fallen);
            sheet = Load(WaspSheet);
            frames = Math.Max(1, sheet.Width / 50);
            hangAt = new Vector2(model.Position.X, model.Position.Y);
            at = hangAt;
            swarm = hangAt + new Vector2(0.0f, 60.0f);

            for (int i = 0; i < Wasps; i++)
            {
                phase[i] = (float)Game2x4.rnd.NextDouble() * MathHelper.TwoPi;
                radius[i] = 8.0f + ((float)Game2x4.rnd.NextDouble() * 30.0f);
            }

            //--- Brought down before the last checkpoint: lying broken, the wasps long gone.
            if (!string.IsNullOrWhiteSpace(model.BreakSignal) && level.Events.HasFired(model.BreakSignal))
            {
                mind = Mind.Down;
                landPending = true;
                leaving = true;
                left = LeaveSeconds;
            }
        }

        public override bool Present { get { return mind != Mind.Gone; } }

        private Rectangle CombBox
        {
            get
            {
                float s = Scale;
                return new Rectangle((int)(at.X + ((Comb.X - Hang.X) * s)), (int)(at.Y + ((Comb.Y - Hang.Y) * s)), (int)(Comb.Width * s), (int)(Comb.Height * s));
            }
        }

        public override Rectangle Body { get { return mind == Mind.Hanging ? CombBox : Rectangle.Empty; } }

        public override Rectangle Bounds
        {
            get
            {
                Rectangle a = new Rectangle((int)at.X - 120, (int)at.Y - 60, 240, 200);
                Rectangle b = new Rectangle((int)swarm.X - 90, (int)swarm.Y - 90, 180, 180);
                return Rectangle.Union(a, b);
            }
        }

        public override KickResult Kicked(int fromSide)
        {
            Drop("knocked down");
            return KickResult.Hurt;
        }

        public override bool WantsMachete(Rectangle reach) { return mind == Mind.Hanging && CombBox.Intersects(reach); }

        public override void Chopped(int fromSide) { Drop("cut down"); }

        public override bool Struck(Vector2 point)
        {
            if (mind != Mind.Hanging)
            {
                return false;
            }

            Drop("struck down by a stone");
            return true;
        }

        private void Drop(string how)
        {
            if (mind != Mind.Hanging)
            {
                return;
            }

            mind = Mind.Falling;
            fall = 0.0f;
            spin = 0.0f;
            Trace(how + " at " + (int)at.X);
            Game2x4.PlayCue("HT004SWRD");
        }

        private void Land(float ground)
        {
            at.Y = ground == float.MaxValue ? at.Y + 200.0f : ground;
        }

        public override void Update(float elapsed, UserControlledSprite player)
        {
            if (elapsed <= 0.0f || mind == Mind.Gone)
            {
                return;
            }

            if (landPending)
            {
                landPending = false;
                Land(level.TerrainBelow(at.X, hangAt.Y + 40.0f));
            }

            time += elapsed;
            sway = 0.05f * (float)Math.Sin(time * 1.3f);
            Rectangle him = player.CollisionRectangle;
            Vector2 head = new Vector2(him.Center.X, him.Top + 16.0f);

            if (mind == Mind.Hanging && !string.IsNullOrWhiteSpace(model.WakesOn) && level.Events.HasFired(model.WakesOn))
            {
                Drop("shaken down");
            }

            if (mind == Mind.Falling)
            {
                fall += Gravity * elapsed;
                spin += elapsed * 4.0f;
                float ground = level.TerrainBelow(at.X, hangAt.Y + 40.0f);
                at.Y += fall * elapsed;
                if (ground != float.MaxValue && at.Y + (40.0f * Scale) >= ground)
                {
                    Land(ground);
                    mind = Mind.Down;
                    Loose(head, player);
                }
                else if (ground == float.MaxValue && at.Y > hangAt.Y + 1500.0f)
                {
                    mind = Mind.Gone;
                }
            }

            if (!loose && !leaving)
            {
                //--- The few about the hanging comb, drifting with it.
                swarm = Vector2.Lerp(swarm, at + new Vector2(0.0f, 70.0f * Scale), Math.Min(1.0f, elapsed * 4.0f));
                return;
            }

            if (leaving)
            {
                left += elapsed;
                swarm += new Vector2(40.0f, -140.0f) * elapsed;
                if (left >= LeaveSeconds && mind == Mind.Down)
                {
                    //--- The comb stays where it fell; only the swarm is over.
                    loose = false;
                }
                return;
            }

            chase -= elapsed;
            Vector2 goal = quarry != null ? new Vector2(quarry.Root.X, quarry.Root.Y - 50.0f) : head;
            Vector2 to = goal - swarm;
            float d = to.Length();
            if (d > 1.0f)
            {
                swarm += to / d * Math.Min(d, Speed * elapsed);
            }

            //--- Any wild thing the swarm passes is stung and runs.
            level.StingNear(swarm, Reach, this);

            if (quarry != null)
            {
                if (d < Reach || !quarry.Present)
                {
                    //--- On to the next wild thing near, until none is left.
                    Creature next = level.NearestStingable(swarm, NextReach);
                    Trace("the wasps leave " + quarry.Id + (next != null ? " for " + next.Id : ""));
                    quarry = next;
                    chase = next != null ? chase : 0.0f;
                }
            }
            else if (d < Reach)
            {
                sting -= elapsed;
                if (sting <= 0.0f && !player.IsDead() && !player.IsInvulnerable)
                {
                    sting = StingEvery;
                    Trace("the wasps sting him at " + him.Center.X);
                    level.FlinchPlayer();
                    player.TakeHit(new DamageInfo
                    {
                        Amount = Math.Max(0, Math.Min(model.Damage, UserControlledSprite.CurrentLife - 1)),
                        Direction = new Vector2(Math.Sign(him.Center.X - swarm.X + 0.5f), 0.0f),
                        Knockback = 0.0f,
                        KnockUp = 0.0f,
                        HitStopFrames = 2,
                    });
                }
            }

            if (chase <= 0.0f && quarry == null)
            {
                leaving = true;
                left = 0.0f;
                Trace("the wasps rise and go at " + (int)swarm.X);
                Publish(model.HideSignal);
            }
        }

        /// <summary>The comb breaks: the swarm goes for the nearest of him and the wild things that wasps send running.</summary>
        private void Loose(Vector2 head, UserControlledSprite player)
        {
            loose = true;
            Publish(model.BreakSignal);
            Publish(model.WakeSignal);
            quarry = level.NearestStingable(at, Vector2.Distance(at, head));
            chase = model.FollowSeconds > 0.0f ? model.FollowSeconds : 6.0f;
            sting = 0.4f;
            Trace("breaks at " + (int)at.X + "," + (int)at.Y + "; the wasps go for " + (quarry != null ? quarry.Id : "him"));
        }

        public override void Draw(SpriteBatch batch)
        {
            const float layer = 0.1445f;
            float s = Scale;

            if (mind == Mind.Hanging || mind == Mind.Falling)
            {
                float turn = mind == Mind.Falling ? spin : sway;
                batch.Draw(nest, at, null, Ink, turn, Hang, s, SpriteEffects.None, layer);
            }
            else if (mind == Mind.Down)
            {
                batch.Draw(fallen, at + new Vector2(0.0f, 4.0f), null, Ink, 0.0f, new Vector2(fallen.Width / 2.0f, fallen.Height), s, SpriteEffects.None, layer);
            }

            int count = loose ? Wasps : leaving ? (left < LeaveSeconds ? Wasps : 0) : Idle;
            int w = sheet.Width / frames;
            for (int i = 0; i < count; i++)
            {
                float a = phase[i] + (time * (2.2f + ((i % 4) * 0.4f)));
                float r = loose ? 10.0f + radius[i] : 18.0f + (radius[i] * 0.6f);
                Vector2 p = swarm + new Vector2((float)Math.Cos(a) * r, (float)Math.Sin(a * 1.3f) * r * 0.6f);
                bool west = Math.Sin(a) > 0.0;
                int frame = (int)((time * 20.0f) + i) % frames;
                batch.Draw(sheet, p, new Rectangle(frame * w, 0, w, sheet.Height), Color.White, 0.0f, new Vector2(w / 2.0f, sheet.Height / 2.0f),
                           0.55f, west ? SpriteEffects.FlipHorizontally : SpriteEffects.None, Depths.Link(0.01f - (Serial % 16 * 0.00001f), i));
            }
        }
    }
}
