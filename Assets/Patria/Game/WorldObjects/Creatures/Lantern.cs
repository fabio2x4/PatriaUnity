using System;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Models;
using PMGuanabo2x4.Sprites;

namespace PMGuanabo2x4.Creatures
{
    /// <summary>
    /// A sentry's linterna sorda hung in a fort's atalaya (L12, la Trocha): the man is never seen, only his lamp, its warm beam swept over
    /// the cleared strip between MinX and MaxX. Lit out of cover he is seen (WakeSignal) and the beam holds on him a moment; with no
    /// WakeSignal it only sweeps, softer (decorative, as L12 has it since 2026-12-09). A stone knocked down near the strip draws the beam
    /// to it, where it stays a while before the sweep takes it back. Each time the sweep turns, with him near, it publishes CallSignal:
    /// the sentry's call passed down the line.
    /// </summary>
    public sealed class Lantern : Creature, IPrerendered, IDisposable
    {
        /// <summary>The beam's width where it meets the ground, and from the ring it hangs by to the lens.</summary>
        private const float PoolWidth = 150.0f;
        private const float LensAt = 40.0f;

        /// <summary>How long his body must stand in the light before he is seen.</summary>
        private const float Notice = 0.08f;

        /// <summary>Once he is seen the beam stays on him this long, then sweeps on blind for Rest seconds while he is put back.</summary>
        private const float HoldSeconds = 1.4f, Rest = 3.0f;

        /// <summary>A stone heard: how far from the strip it may land and still be heard, how fast the beam goes to it, how long it stays.</summary>
        private const float HearsPast = 520.0f, DrawnPast = 320.0f, DrawSpeed = 420.0f, Linger = 4.5f;

        /// <summary>How near he must be for the sentry's call to show.</summary>
        private const float CallReach = 1500.0f;

        private static readonly Color Ink = new Color(255, 214, 150);

        private readonly Texture2D head;

        /// <summary>The lamp itself, a small model in hatched tin turned and tilted toward its pool; drawn in place of the flat head.</summary>
        private readonly LampModel lamp;
        private readonly Vector2 ring;
        private float clock;
        private float sweepX, poolX;
        private float exposed;
        private float holding, resting;
        private float drawnX, drawn, lingering;
        private int passes;

        public Lantern(Level level, CreatureModel model)
            : base(level, model)
        {
            head = string.IsNullOrWhiteSpace(model.TextureName) ? null : Load(model.TextureName);
            lamp = LampModel.Lantern(Load("BP1751TINSKIN"), Ink, LensAt);
            ring = model.Marks != null && model.Marks.Length >= 2 ? new Vector2(model.Marks[0], model.Marks[1]) : new Vector2(head != null ? head.Width / 2.0f : 0.0f, 4.0f);
            clock = MathHelper.Clamp(model.Phase, 0.0f, 2.0f);
            passes = (int)clock;
            sweepX = poolX = Sweep(clock);
        }

        public override bool Present { get { return true; } }

        public override Rectangle Body { get { return Rectangle.Empty; } }

        public override Rectangle Bounds
        {
            get
            {
                int left = (int)Math.Min(Root.X, model.MinX - DrawnPast) - 160;
                int right = (int)Math.Max(Root.X, model.MaxX + DrawnPast) + 160;
                return new Rectangle(left, (int)Root.Y - 120, right - left, (int)(Floor() - Root.Y) + 200);
            }
        }

        public override bool Reached(Rectangle reach) { return false; }

        public override KickResult Kicked(int fromSide) { return KickResult.Missed; }

        private float Pass { get { return Math.Max(0.5f, (model.MaxX - model.MinX) / Math.Max(1.0f, model.Pace > 0.0f ? model.Pace : 200.0f)); } }

        /// <summary>The pool's x at that point of the sweep, in passes: slow at each end where the sentry turns, quickest between.</summary>
        private float Sweep(float at)
        {
            float u = at % 2.0f;
            float there = u < 1.0f ? u : 2.0f - u;
            return model.MinX + ((model.MaxX - model.MinX) * (0.5f - (0.5f * (float)Math.Cos(Math.PI * there))));
        }

        private float Floor()
        {
            float g = level.GroundBelow(poolX, Root.Y + 10.0f);
            return g == float.MaxValue ? model.Position.Y + 520.0f : g;
        }

        private Vector2 Pool { get { return new Vector2(poolX, Floor()); } }

        private Vector2 Lens
        {
            get
            {
                Vector2 along = Pool - Root;
                along.Normalize();
                return Root + (along * LensAt);
            }
        }

        /// <summary>True when the beam crosses his body at his head, middle or knees: its width at that height, a little in from its soft edge, and his own.</summary>
        private bool Lit(Rectangle him)
        {
            Vector2 from = Lens;
            Vector2 pool = Pool;
            Vector2 axis = pool - from;

            if (axis.Y < 1.0f)
            {
                return false;
            }

            float sine = axis.Y / axis.Length();

            for (int i = 0; i < 3; i++)
            {
                float y = him.Top + (him.Height * (0.15f + (0.35f * i)));
                float t = (y - from.Y) / axis.Y;

                if (t < 0.05f || t > 1.05f)
                {
                    continue;
                }

                float half = MathHelper.Lerp(PoolWidth * Level.BeamNear, PoolWidth, MathHelper.Clamp(t, 0.0f, 1.0f)) * 0.5f * 0.8f / Math.Max(0.2f, sine);

                if (Math.Abs(him.Center.X - (from.X + (axis.X * t))) <= half + (him.Width * 0.5f))
                {
                    return true;
                }
            }

            return false;
        }

        public override void Hear(Vector2 at)
        {
            if (at.X < model.MinX - HearsPast || at.X > model.MaxX + HearsPast || holding > 0.0f)
            {
                return;
            }

            drawnX = MathHelper.Clamp(at.X, model.MinX - DrawnPast, model.MaxX + DrawnPast);
            lingering = Linger;
            Trace("hears a stone at " + (int)at.X + ", its beam goes to " + (int)drawnX);
        }

        public override void Update(float elapsed, UserControlledSprite player)
        {
            if (elapsed <= 0.0f)
            {
                return;
            }

            Rectangle him = player.CollisionRectangle;
            clock += elapsed / Pass;
            sweepX = Sweep(clock);

            if ((int)clock != passes)
            {
                passes = (int)clock;

                if (Math.Abs(him.Center.X - Root.X) < CallReach)
                {
                    Publish(model.CallSignal);
                }
            }

            if (holding > 0.0f)
            {
                holding -= elapsed;
                float to = MathHelper.Clamp(him.Center.X, model.MinX - DrawnPast, model.MaxX + DrawnPast);
                poolX += Math.Sign(to - poolX) * Math.Min(Math.Abs(to - poolX), 700.0f * elapsed);

                if (holding <= 0.0f)
                {
                    resting = Rest;
                    drawn = 0.0f;
                    lingering = 0.0f;
                }

                return;
            }

            //--- Drawn to a stone: the beam goes there, stays, then eases back into its sweep.
            if (lingering > 0.0f)
            {
                lingering -= elapsed;
                drawn = Math.Min(1.0f, drawn + (elapsed * 3.0f));
            }
            else
            {
                drawn = Math.Max(0.0f, drawn - (elapsed * 0.8f));
            }

            float target = MathHelper.Lerp(sweepX, drawnX, Smooth(drawn));
            poolX += Math.Sign(target - poolX) * Math.Min(Math.Abs(target - poolX), Math.Max(DrawSpeed, Math.Abs(target - poolX) * 6.0f) * elapsed);

            if (resting > 0.0f || string.IsNullOrWhiteSpace(model.WakeSignal))
            {
                resting -= elapsed;
                exposed = 0.0f;
                return;
            }

            bool lit = Lit(him) && !level.PlayerHidden() && !player.IsDead();
            exposed = lit ? exposed + elapsed : 0.0f;

            if (exposed >= Notice)
            {
                exposed = 0.0f;
                holding = HoldSeconds;
                Trace("sees him at " + him.Center.X + "," + him.Center.Y + ", its pool at " + (int)poolX);
                Publish(model.WakeSignal);
            }
        }

        /// <summary>How far toward the eye its pool lies, so the lamp turns about the upright and its lens shows as an ellipse.</summary>
        private float PoolDepth { get { return 0.3f * (model.MaxX - model.MinX); } }

        public void Dispose()
        {
            lamp.Dispose();
        }

        /// <summary>Lays its model lit toward the pool while it is near the view; before the frame's sprite batch begins.</summary>
        public bool Prerender(GraphicsDevice device)
        {
            if (Math.Abs(Root.X - (level.CameraX + (level.ViewWidth * 0.5f))) > level.ViewWidth + 400.0f)
            {
                return false;
            }

            return lamp.Render(device, LampModel.Aim(Pool - Root, PoolDepth));
        }

        public override void Draw(SpriteBatch batch)
        {
            Vector2 pool = Pool;
            Vector2 along = pool - Root;
            float turn = (float)Math.Atan2(-along.X, along.Y);
            float strength = holding > 0.0f ? 1.0f : string.IsNullOrWhiteSpace(model.WakeSignal) ? 0.5f : 0.8f;

            //--- The model hangs by its bail at Root; its beam leaves its lens where the model shows it (the light's reach is still Lens).
            if (lamp.Ready)
            {
                lamp.Draw(batch, Root, 0.131f);
                level.AddBeam(lamp.LensFrom(Root), pool, PoolWidth, Ink, strength);
                return;
            }

            if (head != null)
            {
                batch.Draw(head, Root, null, Color.White, turn, ring, 1.0f, SpriteEffects.None, 0.131f);
            }

            level.AddBeam(Lens, pool, PoolWidth, Ink, strength);
        }
    }
}
