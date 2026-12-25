using System;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Sprites;

namespace PMGuanabo2x4.Services.Physics
{
    /// <summary>
    /// Collider and velocity overlay, drawn inside the camera transform when the console is on.
    /// </summary>
    public static class DebugDraw
    {
        private static readonly Color SolidColour = new Color(90, 190, 255);
        private static readonly Color MoverColour = new Color(255, 200, 60);
        private static readonly Color BodyColour = new Color(120, 255, 140);
        private static readonly Color ContactColour = new Color(255, 70, 70);
        private static readonly Color VelocityColour = new Color(255, 255, 255);

        /// <summary>
        /// Velocity is drawn at this many pixels per unit so a 550 fall reads as a visible arrow.
        /// </summary>
        private const float VelocityScale = 0.12f;

        /// <summary>
        /// Draws a one-pixel outline around <paramref name="rect"/>.
        /// </summary>
        public static void Outline(SpriteBatch spriteBatch, Rectangle rect, Color colour, int thickness = 1)
        {
            Texture2D pixel = CommonTextures.EmptyTexture4Line;
            if (pixel == null)
            {
                return;
            }

            spriteBatch.Draw(pixel, new Rectangle(rect.Left, rect.Top, rect.Width, thickness), colour);
            spriteBatch.Draw(pixel, new Rectangle(rect.Left, rect.Bottom - thickness, rect.Width, thickness), colour);
            spriteBatch.Draw(pixel, new Rectangle(rect.Left, rect.Top, thickness, rect.Height), colour);
            spriteBatch.Draw(pixel, new Rectangle(rect.Right - thickness, rect.Top, thickness, rect.Height), colour);
        }

        /// <summary>
        /// Draws a line from <paramref name="from"/> to <paramref name="to"/>.
        /// </summary>
        public static void Line(SpriteBatch spriteBatch, Vector2 from, Vector2 to, Color colour)
        {
            Texture2D pixel = CommonTextures.EmptyTexture4Line;
            if (pixel == null)
            {
                return;
            }

            Vector2 delta = to - from;
            float length = delta.Length();
            if (length < 0.5f)
            {
                return;
            }

            float angle = (float)Math.Atan2(delta.Y, delta.X);
            spriteBatch.Draw(pixel, from, null, colour, angle, Vector2.Zero, new Vector2(length, 1f), SpriteEffects.None, 0);
        }

        /// <summary>
        /// Draws a solid's collider, tinted by whether it moves.
        /// </summary>
        public static void Solid(SpriteBatch spriteBatch, StillObject solid)
        {
            bool moves = solid.Intent == Intent.Moving || solid.Intent == Intent.SlopedMoving;
            Outline(spriteBatch, solid.CollisionRectangle, moves ? MoverColour : SolidColour);
        }

        /// <summary>
        /// Draws a body's collider, its velocity vector, and a marker on each reported contact edge.
        /// </summary>
        public static void Body(SpriteBatch spriteBatch, Sprite sprite, Vector2 velocity)
        {
            Rectangle box = sprite.CollisionRectangle;
            Outline(spriteBatch, box, BodyColour);

            Vector2 centre = new Vector2(box.Center.X, box.Center.Y);
            Line(spriteBatch, centre, centre + (velocity * VelocityScale), VelocityColour);

            const int mark = 4;
            if (sprite.ContactBelow)
            {
                Outline(spriteBatch, new Rectangle(box.Center.X - mark, box.Bottom - mark, mark * 2, mark * 2), ContactColour, 2);
            }

            if (sprite.ContactAbove)
            {
                Outline(spriteBatch, new Rectangle(box.Center.X - mark, box.Top - mark, mark * 2, mark * 2), ContactColour, 2);
            }

            if (sprite.ContactLeft)
            {
                Outline(spriteBatch, new Rectangle(box.Left - mark, box.Center.Y - mark, mark * 2, mark * 2), ContactColour, 2);
            }

            if (sprite.ContactRight)
            {
                Outline(spriteBatch, new Rectangle(box.Right - mark, box.Center.Y - mark, mark * 2, mark * 2), ContactColour, 2);
            }
        }
    }
}
