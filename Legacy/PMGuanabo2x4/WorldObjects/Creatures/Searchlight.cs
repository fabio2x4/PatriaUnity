using System;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Models;
using PMGuanabo2x4.Sprites;

namespace PMGuanabo2x4.Creatures
{
    /// <summary>An arc lamp at Position (its trunnion) sweeping its beam over the floor between MinX and MaxX; lit out of cover, he is seen and the beam stays on him.</summary>
    public sealed class Searchlight : Creature, IPrerendered, IDisposable
    {
        /// <summary>The beam's width where it meets the floor, and from the trunnion to the lens along it.</summary>
        private const float PoolWidth = 190.0f;
        private const float LensAt = 52.0f;

        /// <summary>The trunnion in the lamp's picture, down from its top; the picture is drawn at its own size.</summary>
        private const float TrunnionAt = 24.0f;

        /// <summary>How long his body must stand in the light before he is seen, so the beam's soft edge brushing him is not it.</summary>
        private const float Notice = 0.12f;

        /// <summary>Once he is seen the beam follows him at this speed, this far past its sweep and no further.</summary>
        private const float FollowSpeed = 700.0f;
        private const float FollowPast = 300.0f;

        private static readonly Color Ink = new Color(236, 240, 255);

        private readonly Texture2D head;

        /// <summary>The lamp itself, a small model in hatched tin turned and tilted toward its pool; drawn in place of the flat head.</summary>
        private readonly LampModel lamp;
        private float clock;
        private float poolX;
        private float exposed;
        private bool locked;

        public Searchlight(Level level, CreatureModel model)
            : base(level, model)
        {
            head = string.IsNullOrWhiteSpace(model.TextureName) ? null : Load(model.TextureName);
            lamp = LampModel.ArcLamp(Load("BP1751TINSKIN"), Ink, LensAt);
            clock = MathHelper.Clamp(model.Phase, 0.0f, 2.0f);
            poolX = Sweep(clock);
        }

        public override bool Present { get { return true; } }

        public override Rectangle Body { get { return Rectangle.Empty; } }

        public override Rectangle Bounds
        {
            get
            {
                int left = (int)Math.Min(Root.X, model.MinX - FollowPast) - 120;
                int right = (int)Math.Max(Root.X, model.MaxX + FollowPast) + 120;
                return new Rectangle(left, (int)Root.Y - 120, right - left, (int)(Floor() - Root.Y) + 160);
            }
        }

        public override bool Reached(Rectangle reach) { return false; }

        public override KickResult Kicked(int fromSide) { return KickResult.Missed; }

        private float Pass { get { return Math.Max(0.5f, (model.MaxX - model.MinX) / Math.Max(1.0f, model.Pace > 0.0f ? model.Pace : 200.0f)); } }

        /// <summary>The pool's x at that point of the sweep, in passes: slow at each end where the lamp is turned back, quickest between.</summary>
        private float Sweep(float passes)
        {
            float u = passes % 2.0f;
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

        /// <summary>True when that point is inside the beam, a little in from its soft edge.</summary>
        private bool Lit(Vector2 point)
        {
            Vector2 from = Lens;
            Vector2 axis = Pool - from;
            float length = axis.Length();
            axis /= length;
            Vector2 to = point - from;
            float along = Vector2.Dot(to, axis);

            if (along < 20.0f || along > length + 30.0f)
            {
                return false;
            }

            float half = MathHelper.Lerp(PoolWidth * Level.BeamNear, PoolWidth, MathHelper.Clamp(along / length, 0.0f, 1.0f)) * 0.5f * 0.85f;
            return Math.Abs((to.X * axis.Y) - (to.Y * axis.X)) <= half;
        }

        public override void Update(float elapsed, UserControlledSprite player)
        {
            if (elapsed <= 0.0f)
            {
                return;
            }

            Rectangle him = player.CollisionRectangle;

            if (locked)
            {
                float to = MathHelper.Clamp(him.Center.X, model.MinX - FollowPast, model.MaxX + FollowPast);
                poolX += Math.Sign(to - poolX) * Math.Min(Math.Abs(to - poolX), FollowSpeed * elapsed);
                return;
            }

            clock += elapsed / Pass;
            poolX = Sweep(clock);

            bool lit = (Lit(new Vector2(him.Center.X, him.Top + 20)) || Lit(new Vector2(him.Center.X, him.Center.Y))) && !level.PlayerHidden() && !player.IsDead();
            exposed = lit ? exposed + elapsed : 0.0f;

            if (exposed >= Notice)
            {
                locked = true;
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

            //--- The model turns on its trunnion at Root; its beam leaves its lens where the model shows it (the light's reach is still Lens).
            if (lamp.Ready)
            {
                lamp.Draw(batch, Root, 0.131f);
                level.AddBeam(lamp.LensFrom(Root), pool, PoolWidth, Ink, locked ? 1.0f : 0.85f);
                return;
            }

            if (head != null)
            {
                batch.Draw(head, Root, null, Color.White, turn, new Vector2(head.Width / 2.0f, TrunnionAt), 1.0f, SpriteEffects.None, 0.131f);
            }

            level.AddBeam(Lens, pool, PoolWidth, Ink, locked ? 1.0f : 0.85f);
        }
    }
}
