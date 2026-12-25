using System;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Content;
using Microsoft.Xna.Framework.Graphics;

namespace PMGuanabo2x4.Services.Presentation
{
    /// <summary>The button prompt (Fabio, 2026-12-10, option A3): a dot from a few steps off, in reach his pen's button and the verb, greyed with the missing thing's picture.</summary>
    public static class Prompt
    {
        private static Texture2D key;
        private static Texture2D button;
        private static Texture2D square;
        private static Texture2D dot;
        private static SpriteFont font;

        private static readonly Color Ink = new Color(34, 28, 22);
        private static readonly Color Paper = new Color(242, 238, 228);
        private static readonly Color Grey = new Color(150, 146, 140);

        //--- Sizes in design units: the button, the dot, how far over the thing's top it floats, the missing thing's picture.
        private const float GlyphSize = 44.0f, DotSize = 28.0f, Lift = 16.0f, IconSize = 30.0f;

        public static void Load(ContentManager content)
        {
            key ??= TryLoad<Texture2D>(content, @"Images\BP1773PROMPTKEY");
            button ??= TryLoad<Texture2D>(content, @"Images\BP1774PROMPTBUTTON");
            square ??= TryLoad<Texture2D>(content, @"Images\BP1775PROMPTSQUARE");
            dot ??= TryLoad<Texture2D>(content, @"Images\BP1776PROMPTDOT");
            font ??= TryLoad<SpriteFont>(content, @"fonts\Hint");
        }

        private static T TryLoad<T>(ContentManager content, string name) where T : class
        {
            try
            {
                return content.Load<T>(name);
            }
            catch (ContentLoadException e)
            {
                Game2x4.Trace?.WriteLine("    prompt: no " + name + ": " + e.Message);
                return null;
            }
        }

        /// <summary>The verb a use spot shows when it names none, read from its OnUse signal ("boulder.rolls.east" is pried).</summary>
        public static string VerbFor(string onUse)
        {
            string s = (onUse ?? string.Empty).ToLowerInvariant();
            if (s.EndsWith(".cut")) return "cut";
            if (s.Contains("pried") || s.Contains("rolls")) return "pry";
            if (s.Contains("boarded")) return "board";
            if (s.Contains("sails")) return "sail";
            if (s.Contains("enter") || s.Contains("cleft")) return "enter";
            if (s.Contains("sleeps")) return "sleep";
            if (s.EndsWith(".lit")) return "light";
            if (s.Contains("taken")) return "take";
            if (s.Contains("pulled")) return "pull";
            if (s.Contains("open")) return "open";
            if (s.EndsWith(".run")) return "hoist";
            if (s.Contains("turned")) return "turn";
            return "use";
        }

        private static float BackOut(float t)
        {
            t = MathHelper.Clamp(t, 0.0f, 1.0f) - 1.0f;
            return 1.0f + (t * t * ((2.4f * t) + 1.4f));
        }

        private static void Centred(SpriteBatch batch, Texture2D texture, Vector2 at, float size, Color color)
        {
            float scale = size / Math.Max(texture.Width, texture.Height);
            batch.Draw(texture, at, null, color, 0.0f, new Vector2(texture.Width / 2.0f, texture.Height / 2.0f), scale, SpriteEffects.None, 0.0f);
        }

        /// <summary>Words in paper ringed in ink, so they read over sky, earth or night alike.</summary>
        private static void Inked(SpriteBatch batch, string text, Vector2 at, float scale, float alpha)
        {
            for (int i = 0; i < 8; i++)
            {
                double a = i * Math.PI / 4.0;
                batch.DrawString(font, text, at + new Vector2((float)Math.Cos(a) * 1.7f, (float)Math.Sin(a) * 1.7f), Ink * alpha, 0.0f, Vector2.Zero, scale, SpriteEffects.None, 0.0f);
            }

            batch.DrawString(font, text, at, Paper * alpha, 0.0f, Vector2.Zero, scale, SpriteEffects.None, 0.0f);
        }

        /// <summary>Into an untransformed batch over `top`, the thing's top middle in design units; `missing` greys the button and shows that picture for the verb.</summary>
        public static void Draw(SpriteBatch batch, Rectangle view, Vector2 top, float dotAmount, float whole, Glyph glyph, string verb, Texture2D missing, float clock)
        {
            if (font == null || key == null || button == null || dot == null)
            {
                return;
            }

            float margin = GlyphSize;
            var at = new Vector2(MathHelper.Clamp(top.X, view.Left + margin, view.Right - margin), MathHelper.Clamp(top.Y - Lift - (GlyphSize / 2.0f), view.Top + margin, view.Bottom - margin));

            if (dotAmount > 0.01f)
            {
                float breathe = 1.0f + (0.08f * (float)Math.Sin(clock * 3.2f));
                Centred(batch, dot, at, DotSize * breathe * (0.6f + (0.4f * dotAmount)), Color.White * dotAmount);
            }

            if (whole <= 0.01f)
            {
                return;
            }

            bool greyed = missing != null;
            float alpha = MathHelper.Clamp(whole * 1.4f, 0.0f, 1.0f);
            Color tint = (greyed ? Grey : Color.White) * alpha;
            float size = GlyphSize * BackOut(whole);
            Texture2D face = glyph.Pad ? button : key;

            //--- A key whose name is long (Shift, Espacio) is a wider cap.
            float labelScale = 0.0f;
            float faceWide = size;
            if (glyph.Mark == null && !string.IsNullOrEmpty(glyph.Label))
            {
                labelScale = size * 0.52f / font.LineSpacing;
                float wide = font.MeasureString(glyph.Label).X * labelScale;
                if (!glyph.Pad && wide > size * 0.55f)
                {
                    faceWide = wide + (size * 0.5f);
                }
                else if (glyph.Pad && wide > size * 0.6f)
                {
                    labelScale *= size * 0.6f / wide;
                }
            }

            float scaleX = faceWide / face.Width, scaleY = size / face.Height;
            batch.Draw(face, at, null, tint, 0.0f, new Vector2(face.Width / 2.0f, face.Height / 2.0f), new Vector2(scaleX, scaleY), SpriteEffects.None, 0.0f);

            //--- The face's middle: a keycap's top sits high on it, a button's dish a little up and left.
            Vector2 middle = at + (glyph.Pad ? new Vector2(-0.02f, -0.03f) * size : new Vector2(0.0f, -0.07f) * size);
            if (glyph.Mark == "square" && square != null)
            {
                Centred(batch, square, middle, size * 0.4f, Ink * alpha);
            }
            else if (labelScale > 0.0f)
            {
                Vector2 measured = font.MeasureString(glyph.Label) * labelScale;
                batch.DrawString(font, glyph.Label, middle - (measured / 2.0f) + new Vector2(0.0f, size * 0.02f), Ink * alpha, 0.0f, Vector2.Zero, labelScale, SpriteEffects.None, 0.0f);
            }

            //--- Beside it, toward the middle of the view: the verb, or the picture of what is missing.
            float side = at.X > view.Center.X + (view.Width * 0.3f) ? -1.0f : 1.0f;
            float edge = at.X + (side * ((faceWide / 2.0f) + 8.0f));
            if (greyed)
            {
                float fit = IconSize / Math.Max(missing.Width, missing.Height);
                float w = missing.Width * fit;
                batch.Draw(missing, new Vector2(side > 0 ? edge : edge - w, at.Y - (missing.Height * fit / 2.0f)), null, Color.White * alpha * 0.85f, 0.0f, Vector2.Zero, fit, SpriteEffects.None, 0.0f);
            }
            else if (!string.IsNullOrEmpty(verb))
            {
                const float VerbScale = 0.95f;
                Vector2 measured = font.MeasureString(verb) * VerbScale;
                var where = new Vector2(side > 0 ? edge : edge - measured.X, at.Y - (measured.Y / 2.0f));
                Inked(batch, verb, new Vector2((int)where.X, (int)where.Y), VerbScale, alpha);
            }
        }
    }
}
