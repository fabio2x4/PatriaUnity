using System;
using System.Collections.Generic;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Models;
using PMGuanabo2x4.Particles;
using PMGuanabo2x4.Services.Combat;
using PMGuanabo2x4.Sprites;

namespace PMGuanabo2x4.Creatures
{
    /// <summary>A plant across the path that comes up out of the ground at him (Fabio, 2026-12-10: the marabú and the guao): low and
    /// tucked in the ground with some leaves showing until he is near, then its limbs come up and spread, sway and lean at him; it stands in his way until the machete has cut it, a limb
    /// or a few leaves taken by each blow, all of it by the last. Parts and layout are tools/ballpen/plants.py's &lt;Rig&gt;.rig.json.</summary>
    public sealed class Thicket : Creature, ISeated
    {
        private enum Phase { Waiting, Rising, Up, Cut }

        private sealed class Limb
        {
            public Texture2D Picture;
            public Vector2 Origin, Tip;
            public Vector2 Offset;
            public float Angle, Scale;

            //--- Tucked low in the ground before he comes near: its turn and its size then.
            public float TuckAngle, TuckScale;
            public bool Flip;
            public int Parent;
            public float SwayPhase;
            public Spring Kick;

            //--- Where it is this frame, in the world: its pivot, its turn and its scale across and along.
            public Vector2 At;
            public float Turn;
            public Vector2 Size;

            //--- Cut off: falling free, then lying where it fell, then gone.
            public bool Severed;
            public Vector2 Velocity;
            public float Spin, Lying, Fade = 1.0f;
            public bool Landed;
        }

        private readonly List<Limb> limbs = new List<Limb>();
        private readonly Texture2D mound, root;
        private readonly Vector2 moundOrigin, rootOrigin;
        private readonly int hits;
        private readonly int wallWidth, wallHeight;
        private readonly float wake;
        private readonly ThicketWall wall;

        private Phase phase = Phase.Waiting;
        private Spring grow = new Spring(0.0f);
        private float clock, rising;
        private int taken;
        private bool against;

        //--- Seconds to come all the way up, how its growth springs (overshooting a little) unless its rig says, how a blow throws its limbs.
        private readonly float riseSeconds, growHz, growDamping;
        private readonly bool puffs;
        private readonly LeafShape leaf;

        //--- Leaves a limb loses to a blow that spares it, and the leaves and twigs of one cut off.
        private const int ShakenLeaves = 3, CutLeaves = 12, CutTwigs = 3;
        private const float KickHz = 2.6f, KickDamping = 0.22f, KickSpeed = 3.2f, BrushSpeed = 1.5f;

        //--- Up, its limbs sway this many radians, the leaves more, and lean this far at him from as far as LeanReach.
        private const float Sway = 0.035f, LeafSway = 0.07f, Lean = 0.09f, LeanReach = 320.0f;

        private const float Gravity = 1100.0f, LieSeconds = 1.6f, FadeSeconds = 1.0f;

        /// <summary>How tall the root clump stands, tucked, against up.</summary>
        private const float RootTuck = 0.6f;

        private readonly Random random;

        public Thicket(Level level, CreatureModel model)
            : base(level, model)
        {
            string prefix = string.IsNullOrWhiteSpace(model.Rig) ? "BP1763MARABU" : model.Rig;
            RigFile file = new RigFile(prefix);
            random = new Random(model.Position.X);

            string moundName = file.Name("Mound");
            string rootName = file.Name("Root");
            mound = moundName != null ? Load(moundName) : null;
            moundOrigin = moundName != null ? file[moundName, "Origin"] : Vector2.Zero;
            root = rootName != null ? Load(rootName) : null;
            rootOrigin = rootName != null ? file[rootName, "Origin"] : Vector2.Zero;
            hits = Math.Max(1, model.Hits > 0 && model.Hits != 3 ? model.Hits : (int)file.Number("Hits", model.Hits));
            wallWidth = (int)file.Number("Wall.W", 120);
            wallHeight = (int)file.Number("Wall.H", 330);
            riseSeconds = file.Number("RiseSeconds", 0.75f);
            growHz = file.Number("GrowHz", 1.3f);
            growDamping = file.Number("GrowDamping", 0.42f);
            puffs = file.Number("Puff", 1.0f) > 0.5f;
            leaf = file.Name("Leaf") == "Sprig" ? LeafShape.Sprig : LeafShape.Oval;
            wake = model.WakesAtX > 0.0f ? model.WakesAtX : file.Number("Wake", 520.0f);

            int count = (int)file.Number("Limbs", 0);
            for (int i = 0; i < count; i++)
            {
                string name = file.Name("Limb" + i);
                string at = "At" + i + ".";
                bool rooted = file.Number(at + "Parent", -1.0f) < 0.0f;

                //--- Each plant a little its own: its limbs off the root turned and sized a touch differently, by where it stands.
                float turn = rooted ? (float)((random.NextDouble() - 0.5) * 0.16) : 0.0f;
                float size = rooted ? 0.92f + (float)(random.NextDouble() * 0.16) : 1.0f;
                float angle = file.Number(at + "Angle", 0.0f) + turn;
                limbs.Add(new Limb
                {
                    Picture = Load(name),
                    Origin = file[name, "Origin"],
                    Tip = file.Has(name) && HasPoint(file, name, "Tip") ? file[name, "Tip"] : file[name, "Origin"],
                    Offset = new Vector2(file.Number(at + "X", 0.0f), file.Number(at + "Y", 0.0f)),
                    Angle = angle,
                    Scale = file.Number(at + "Scale", 1.0f) * size,
                    TuckAngle = file.Number(at + "TuckAngle", angle) + turn,
                    TuckScale = file.Number(at + "TuckScale", 0.45f),
                    Flip = file.Number(at + "Flip", 0.0f) > 0.5f,
                    Parent = (int)file.Number(at + "Parent", -1.0f),
                    SwayPhase = (float)(random.NextDouble() * MathHelper.TwoPi),
                    Kick = new Spring(0.0f),
                });
            }

            //--- What stops him: a solid of its own, as tall as the plant, gone with it. One that stings stands none: he pushes through.
            if (model.Stings <= 0)
            {
                wall = new ThicketWall(this, mound ?? limbs[0].Picture, new Vector2(Root.X - (wallWidth / 2), Root.Y - wallHeight), null);
                wall.FitBox(new[] { 0, 0, wallWidth, wallHeight });
                wall.Id = Id + " wall";
                level.StillObjects.Add(wall);
            }

            //--- Before he is near it shows tucked low, so it starts sprung there.
            grow = new Spring(0.0f);

            //--- Already cut, coming back to a checkpoint past it.
            if (!string.IsNullOrWhiteSpace(model.CutSignal) && level.Events.HasFired(model.CutSignal))
            {
                phase = Phase.Cut;
                taken = hits;
                limbs.Clear();
            }
        }

        private static bool HasPoint(RigFile file, string part, string point)
        {
            try
            {
                _ = file[part, point];
                return true;
            }
            catch (KeyNotFoundException)
            {
                return false;
            }
        }

        /// <summary>True while it stands in his way.</summary>
        public bool Blocking { get { return phase != Phase.Cut; } }

        public override bool Present { get { return true; } }

        /// <summary>How far up it has come, 0 in the ground to 1 (a little past while it springs up).</summary>
        private float Grown { get { return phase == Phase.Waiting ? 0.0f : Math.Max(0.0f, grow.Value); } }

        public override Rectangle Body
        {
            get
            {
                int tall = (int)(wallHeight * MathHelper.Clamp(Grown, 0.0f, 1.0f));
                return new Rectangle((int)Root.X - (wallWidth / 2) - 20, (int)Root.Y - tall, wallWidth + 40, tall);
            }
        }

        public override Rectangle Bounds
        {
            get { return new Rectangle((int)Root.X - 700, (int)Root.Y - 520, 1400, 640); }
        }

        public override bool Reached(Rectangle reach) { return phase != Phase.Waiting && phase != Phase.Cut && Body.Intersects(reach); }

        /// <summary>Thorns: a kick throws him back off it, and does nothing to it.</summary>
        public override KickResult Kicked(int fromSide) { return phase == Phase.Up || phase == Phase.Rising ? KickResult.Glanced : KickResult.Missed; }

        public override bool WantsMachete(Rectangle reach) { return OffersMachete && Body.Intersects(reach); }

        public override bool OffersMachete { get { return phase == Phase.Up || (phase == Phase.Rising && Grown > 0.6f); } }

        public override bool Struck(Vector2 at) { return Blocking && phase != Phase.Waiting && Body.Contains(at); }

        public override void Chopped(int fromSide)
        {
            if (!Blocking || phase == Phase.Waiting)
            {
                return;
            }

            taken++;
            Publish(model.HurtSignal);
            Trace("takes a blow, " + taken + " of " + hits);

            //--- Its own leaves and twigs off every limb the blade shakes, and every limb thrown away from the blow.
            ParticleEngine_Foliage bits = level.Leaves();
            foreach (Limb l in limbs)
            {
                if (!l.Severed)
                {
                    Shed(bits, l, ShakenLeaves, 0, fromSide);
                }
            }

            foreach (Limb l in limbs)
            {
                l.Kick.Speed += fromSide * KickSpeed * (l.Parent >= 0 ? 1.4f : 1.0f) * (0.7f + (float)random.NextDouble() * 0.6f);
            }

            if (taken >= hits)
            {
                phase = Phase.Cut;
                foreach (Limb l in limbs)
                {
                    Sever(l, fromSide, bits);
                }

                level.Puff(new Rectangle((int)Root.X - 60, (int)Root.Y - 40, 120, 40));
                Publish(model.CutSignal);
                Trace("is cut down");
                return;
            }

            //--- Not the last: the nearest of what is left to him goes, the leaves of a crown before its stem.
            int alive = limbs.FindAll(l => !l.Severed).Count;
            int take = Math.Max(1, alive / (hits - taken + 1));
            for (int n = 0; n < take; n++)
            {
                Limb best = null;
                foreach (Limb l in limbs)
                {
                    if (l.Severed || (HasChildren(l) && limbs.Exists(c => !c.Severed && c != l && c.Parent == limbs.IndexOf(l))))
                    {
                        continue;
                    }

                    if (best == null || (l.At.X - best.At.X) * fromSide < 0.0f)
                    {
                        best = l;
                    }
                }

                if (best != null)
                {
                    Sever(best, fromSide, bits);
                }
            }
        }

        private bool HasChildren(Limb l)
        {
            int i = limbs.IndexOf(l);
            return limbs.Exists(c => c.Parent == i);
        }

        /// <summary>Leaves and twigs off one limb where it is this frame, in its own colours.</summary>
        private void Shed(ParticleEngine_Foliage bits, Limb l, int leaves, int twigs, int side)
        {
            bits.Shed(l.Picture, l.Origin, l.At, l.Turn, l.Size, l.Flip, leaf, leaves, twigs, side);
        }

        private void Sever(Limb l, int side, ParticleEngine_Foliage bits)
        {
            if (l.Severed)
            {
                return;
            }

            l.Severed = true;
            Shed(bits, l, CutLeaves, CutTwigs, side);
            l.Velocity = new Vector2(side * (60.0f + (float)random.NextDouble() * 160.0f), -(120.0f + (float)random.NextDouble() * 180.0f));
            l.Spin = side * (1.2f + (float)random.NextDouble() * 2.5f);
        }

        public override void Update(float elapsed, UserControlledSprite player)
        {
            if (elapsed <= 0.0f)
            {
                return;
            }

            clock += elapsed;
            float him = player.CollisionRectangle.Center.X;

            if (phase == Phase.Waiting && Math.Abs(him - Root.X) < wake)
            {
                phase = Phase.Rising;
                if (puffs)
                {
                    level.Puff(new Rectangle((int)Root.X - 60, (int)Root.Y - 30, 120, 30));
                }

                Publish(model.WakeSignal);
                Trace("comes up out of the ground");
            }

            if (phase == Phase.Rising || phase == Phase.Up)
            {
                rising += elapsed;
                grow.Step(1.0f, growHz, growDamping, elapsed);

                if (phase == Phase.Rising && rising >= riseSeconds)
                {
                    phase = Phase.Up;
                }
            }

            float g = Grown;
            float up = MathHelper.Clamp(g, 0.0f, 1.0f);

            //--- Pushing through one that stings: its leaves burn him (his blink between hits spaces them) and his body shoves its limbs aside.
            if (model.Stings > 0 && phase != Phase.Waiting && phase != Phase.Cut && up > 0.5f && !player.IsDead())
            {
                Rectangle body = player.CollisionRectangle;
                if (body.Intersects(Body))
                {
                    int side = him < Root.X ? 1 : -1;
                    if (!player.IsInvulnerable)
                    {
                        player.TakeHit(DamageTable.Hazard(DamageInfo.DirectionBetween(Root, player.Position), model.Stings));
                        Publish(model.HurtSignal);
                        ParticleEngine_Foliage bits = level.Leaves();
                        limbs.ForEach(l => Shed(bits, l, 1, 0, -side));
                        Trace("stings the player for " + model.Stings);
                    }

                    foreach (Limb l in limbs)
                    {
                        l.Kick.Speed += side * elapsed * 6.0f * (l.Parent >= 0 ? 1.5f : 1.0f);
                    }
                }
            }
            Brushed(player, up);
            float lean = MathHelper.Clamp((him - Root.X) / LeanReach, -1.0f, 1.0f) * Lean * up;
            float spread = Smooth(up);

            for (int i = 0; i < limbs.Count; i++)
            {
                Limb l = limbs[i];
                l.Kick.Step(0.0f, KickHz, KickDamping, elapsed);

                if (l.Severed)
                {
                    Fall(l, elapsed);
                    continue;
                }

                //--- From tucked (g 0) to up (g 1): its turn and size between the two, its length springing a little past.
                float sway = (float)Math.Sin((clock * (l.Parent >= 0 ? 1.7f : 1.1f)) + l.SwayPhase) * (l.Parent >= 0 ? LeafSway : Sway) * (0.5f + (0.5f * spread));
                float turn = MathHelper.Lerp(l.TuckAngle, l.Angle, spread) + sway + lean + l.Kick.Value;
                l.Size = new Vector2(MathHelper.Lerp(l.TuckScale, 1.0f, up), MathHelper.Lerp(l.TuckScale, 1.0f, g)) * l.Scale * Scale;

                if (l.Parent < 0)
                {
                    l.At = Root + new Vector2(l.Offset.X * MathHelper.Lerp(0.7f, 1.0f, spread), l.Offset.Y * MathHelper.Lerp(RootTuck, 1.0f, up)) * Scale;
                    l.Turn = turn;
                }
                else
                {
                    Limb p = limbs[l.Parent];
                    Vector2 reach = (p.Tip - p.Origin) * p.Size;
                    l.At = p.At + Turn(new Vector2(p.Flip ? -reach.X : reach.X, reach.Y), p.Turn) + (l.Offset * Scale);
                    l.Turn = p.Turn + turn;
                }
            }
        }

        /// <summary>He has walked into one that stops him: its limbs give away from him and a leaf or two comes off, once each time he comes up against it.</summary>
        private void Brushed(UserControlledSprite player, float up)
        {
            Rectangle body = player.CollisionRectangle;
            body.Inflate(6, 0);
            bool now = wall != null && Blocking && up > 0.5f && body.Intersects(wall.CollisionRectangle);

            if (now && !against)
            {
                int side = body.Center.X < Root.X ? 1 : -1;
                ParticleEngine_Foliage bits = level.Leaves();
                foreach (Limb l in limbs)
                {
                    l.Kick.Speed += side * BrushSpeed * (l.Parent >= 0 ? 1.4f : 1.0f) * (0.7f + (float)random.NextDouble() * 0.6f);
                }

                Shed(bits, limbs[random.Next(limbs.Count)], 2, 0, side);
                Trace("is walked into");
            }

            against = now;
        }

        /// <summary>A cut-off limb falls turning, lands where the ground is, lies there a moment and fades.</summary>
        private void Fall(Limb l, float elapsed)
        {
            if (!l.Landed)
            {
                l.Velocity.Y += Gravity * elapsed;
                l.At += l.Velocity * elapsed;
                l.Turn += l.Spin * elapsed;

                if (l.At.Y >= Root.Y - 6.0f && l.Velocity.Y > 0.0f)
                {
                    l.At.Y = Root.Y - 6.0f;
                    l.Landed = true;
                }

                return;
            }

            //--- Down on its side along the ground, then gone.
            float flat = l.Turn >= 0.0f ? MathHelper.PiOver2 : -MathHelper.PiOver2;
            l.Turn = Ease(l.Turn, flat, 6.0f, elapsed);
            l.Lying += elapsed;

            if (l.Lying > LieSeconds)
            {
                l.Fade = Math.Max(0.0f, l.Fade - (elapsed / FadeSeconds));
            }
        }

        /// <summary>The front of its own band of depth this frame, so no two plants of a patch share one.</summary>
        public float Layer { get; set; }

        //--- Between two of its limbs, and room for the mound and the root clump besides.
        private const float LimbStep = Depths.Tie;
        private float Reach { get { return (limbs.Count + 2) * LimbStep; } }

        public override void Seat(FrameLedger world, FrameLedger front)
        {
            world.Ask(0.0f, (long)Root.X, this, (Reach / FrameLedger.Band) + 0.25f);
        }

        public override void Draw(SpriteBatch batch)
        {
            //--- The mound behind it all, the limbs back to front, the clump in front of their feet.
            const float Step = LimbStep;
            float depth = Layer + Reach;

            if (mound != null && root == null)
            {
                batch.Draw(mound, Root, null, Color.White, 0.0f, moundOrigin, Scale, SpriteEffects.None, depth);
            }

            depth -= Step;

            for (int i = 0; i < limbs.Count; i++)
            {
                Limb l = limbs[i];

                if (l.Fade <= 0.0f || (l.Size.Y <= 0.01f && !l.Severed))
                {
                    continue;
                }

                Vector2 origin = l.Flip ? new Vector2(l.Picture.Width - l.Origin.X, l.Origin.Y) : l.Origin;
                batch.Draw(l.Picture, l.At, null, Color.White * l.Fade, l.Turn, origin, l.Size, l.Flip ? SpriteEffects.FlipHorizontally : SpriteEffects.None, depth);
                depth -= Step;
            }

            if (root != null)
            {
                float up = MathHelper.Clamp(Grown, 0.0f, 1.0f);
                batch.Draw(root, Root, null, Color.White, 0.0f, rootOrigin, new Vector2(Scale, Scale * MathHelper.Lerp(RootTuck, 1.0f, up)), SpriteEffects.None, depth);
            }
        }

        /// <summary>The solid it stands in his way with: never drawn, solid until the plant is cut.</summary>
        private sealed class ThicketWall : StillObject
        {
            private readonly Thicket owner;

            public ThicketWall(Thicket owner, Texture2D picture, Vector2 at, UserControlledSprite player)
                : base(picture, at, 1.0f, player)
            {
                this.owner = owner;
            }

            public override bool IsSolid { get { return owner.Blocking && base.IsSolid; } }

            public override bool HandsTake { get { return false; } }

            public override void Draw(GameTime gameTime, SpriteBatch spriteBatch)
            {
            }
        }
    }
}
