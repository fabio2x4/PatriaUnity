using System;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Models;
using PMGuanabo2x4.Sprites;

namespace PMGuanabo2x4
{
    /// <summary>
    /// A platform or weight swinging on a pivot. A moving object whose path is an arc rather than a
    /// line, so everything else about it — carrying riders, giving way to a load, starting and
    /// stopping on a signal — is inherited rather than written again.
    /// </summary>
    public class PendulumObject : MovingObject
    {
        private readonly Vector2 pivot;
        private readonly float length;
        private readonly float swing;
        private readonly float rate;
        private readonly Vector2 middle;

        private float phase;

        /// <summary>A full swing there and back, when the level does not say.</summary>
        private const float DefaultPeriod = 4.0f;

        /// <summary>How far it swings either side of hanging straight down, when the level does not say.</summary>
        private const float DefaultSwing = 40.0f;

        public PendulumObject(Texture2D textureImage, PendulumObjectModel model, UserControlledSprite player, Level level)
            : base(textureImage, Vector2.Zero, Vector2.Zero, Point.Zero, model.Scale, player, model.ActiveForMotion, level)
        {
            this.pivot = new Vector2(model.Pivot.X, model.Pivot.Y);
            this.length = model.Length;
            this.swing = MathHelper.ToRadians(model.Swing > 0.0f ? model.Swing : DefaultSwing);

            //--- Angular speed for one there-and-back in the period asked for.
            float period = model.Period > 0.0f ? model.Period : DefaultPeriod;
            this.rate = MathHelper.TwoPi / period;

            //--- The bob hangs by its middle, not by its corner.
            this.middle = new Vector2(textureImage.Width * model.Scale, textureImage.Height * model.Scale) * 0.5f;

            //--- Placed before its first update, or it spends a frame at the origin.
            this.position = Hanging(0.0f);
        }

        public override void Update(GameTime gameTime)
        {
            Displacement = Vector2.Zero;

            if (!ActiveForMotion)
            {
                return;
            }

            float elapsed = (float)gameTime.ElapsedGameTime.TotalSeconds;
            Vector2 before = position;

            phase += rate * elapsed;
            position = Hanging(phase);

            Displacement = position - before;

            //--- What it is doing right now, so the carry a rider gets is the arc's own speed. The
            //--- base class multiplies this by the frame it is resolving, exactly as for a line.
            Speed = elapsed > 0.0f ? Displacement / elapsed : Vector2.Zero;
        }

        /// <summary>Where the bob sits at this point in the swing, as a top-left corner.</summary>
        private Vector2 Hanging(float at)
        {
            float angle = swing * (float)Math.Sin(at);

            Vector2 bob = pivot + new Vector2(
                length * (float)Math.Sin(angle),
                length * (float)Math.Cos(angle));

            return new Vector2((float)Math.Round(bob.X - middle.X), (float)Math.Round(bob.Y - middle.Y));
        }

        /// <summary>
        /// Turned back by a load that has run into something. A swing has no direction to reverse, so
        /// it is walked back to where it was a moment ago and left to come at it again.
        /// </summary>
        public new void TurnBackVertically()
        {
            phase -= rate * (1.0f / 30.0f);
            position = Hanging(phase);
        }

        /// <summary>Drawn turning with the swing, since a weight on a rope hangs along the rope.</summary>
        public override void Draw(GameTime gameTime, SpriteBatch spriteBatch)
        {
            float angle = swing * (float)Math.Sin(phase);

            spriteBatch.Draw(Texture, position + middle, null, Color.White, angle, new Vector2(Texture.Width / 2.0f, Texture.Height / 2.0f), scale, SpriteEffects.None, DrawDepth);
        }
    }
}
