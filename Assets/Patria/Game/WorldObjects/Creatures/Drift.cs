using System;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Models;
using PMGuanabo2x4.Sprites;

namespace PMGuanabo2x4.Creatures
{
    /// <summary>
    /// A paper the wind takes: it lies at Position until he passes WakesAtX, then lifts (WakeSignal) and goes fluttering
    /// along an arc to To, never more than a stretch ahead of him, so he sees where it settles. There it is gone and
    /// HideSignal shows what was waiting for it, the pickup caught in the branches.
    /// </summary>
    public sealed class Drift : Creature
    {
        /// <summary>How far ahead of him it may get before it hangs in the air for him.</summary>
        private const float Lead = 520.0f;

        /// <summary>How high over its straight line the arc rises at its middle, and the flutter on top of it.</summary>
        private const float Rise = 170.0f, Flutter = 14.0f;

        private readonly Texture2D picture;
        private readonly Vector2 from;
        private readonly Vector2 to;
        private bool lifted;
        private bool gone;
        private float along;
        private float time;

        public Drift(Level level, CreatureModel model)
            : base(level, model)
        {
            picture = Load(model.TextureName);
            from = Root;
            to = model.To.HasValue ? new Vector2(model.To.Value.X, model.To.Value.Y) : from;
        }

        public override bool Present { get { return !gone; } }

        public override Rectangle Body { get { return Rectangle.Empty; } }

        public override bool Reached(Rectangle reach) { return false; }

        public override KickResult Kicked(int fromSide) { return KickResult.Missed; }

        public override Rectangle Bounds
        {
            get { return new Rectangle((int)Root.X - 80, (int)Root.Y - 80, 160, 160); }
        }

        public override void Update(float elapsed, UserControlledSprite player)
        {
            //--- Already settled on an earlier life: what it was carrying is where it went.
            if (gone || level.Events.HasFired(model.HideSignal))
            {
                gone = true;
                return;
            }

            float him = player.CollisionRectangle.Center.X;

            if (!lifted && him >= model.WakesAtX)
            {
                lifted = true;
                Publish(model.WakeSignal);
                Trace("lifts at " + (int)him);
            }

            if (!lifted)
            {
                return;
            }

            time += elapsed;
            float span = Math.Max(1.0f, Math.Abs(to.X - from.X));
            float pace = model.Pace > 0.0f ? model.Pace : 200.0f;

            //--- Held up ahead of him on the wind until he follows, except over its last stretch; behind him it never waits.
            int way = Math.Sign(to.X - from.X);
            float ahead = (from.X + (way * along) - him) * way;
            if (ahead < Lead || span - along < Lead * 0.5f)
            {
                along = Math.Min(span, along + (pace * elapsed));
            }

            float s = along / span;
            Root = Vector2.Lerp(from, to, s);
            Root.Y -= (float)(Math.Sin(s * Math.PI) * Rise) + ((float)Math.Sin(time * 5.0f) * Flutter * (1.0f - s));

            if (along >= span)
            {
                gone = true;
                Publish(model.HideSignal);
                Trace("settles at " + (int)to.X + "," + (int)to.Y);
            }
        }

        public override void Draw(SpriteBatch batch)
        {
            //--- Turning over in the air: tipped back and forth, its face narrowing as it shows its edge.
            float tip = lifted ? (float)Math.Sin(time * 4.0f) * 0.5f : 0.0f;
            float turn = lifted ? 0.35f + (0.65f * Math.Abs((float)Math.Cos(time * 3.1f))) : 1.0f;
            Vector2 origin = new Vector2(picture.Width * 0.5f, picture.Height * 0.5f);
            batch.Draw(picture, Root, null, Color.White, tip, origin, new Vector2(Scale * turn, Scale), SpriteEffects.None, 0.06f);
        }
    }
}
