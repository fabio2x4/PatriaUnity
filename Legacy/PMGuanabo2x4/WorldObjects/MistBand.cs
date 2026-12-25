using System;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Models;

namespace PMGuanabo2x4
{
    /// <summary>A soft band of mist at a depth of its own, low over the ground: wisps drifting along it, thinning out at both ends.</summary>
    public class MistBand
    {
        private readonly Vector2 position;
        private readonly Point size;
        private readonly float drift;
        private readonly float opacity;
        private float time;

        /// <summary>The wisps, made once in code: white, premultiplied, repeating every Period pixels across.</summary>
        private static Texture2D wisps;
        private const int Period = 512;
        private const int Rows = 64;

        /// <summary>Drawn in upright strips this wide, each with its own share of the fade at the ends.</summary>
        private const int Strip = 32;
        private const float EndFade = 260.0f;

        public float Depth { get; private set; }

        public MistBand(MistObjectModel model)
        {
            position = new Vector2(model.Position.X, model.Position.Y);
            size = model.Size;
            drift = model.Drift;
            opacity = MathHelper.Clamp(model.Opacity, 0.0f, 1.0f);
            Depth = model.Depth > 0.0f ? model.Depth : 0.5f;
        }

        public void Update(float elapsed)
        {
            time += elapsed;
        }

        /// <summary>Placed as a depth prop is: where authored while the view is centred on it, sliding by the difference in depth.</summary>
        public Rectangle Apparent(Vector2 camera)
        {
            Vector2 centred = new Vector2(position.X + (size.X * 0.5f) - (DepthProp.ViewWidth * 0.5f), 0.0f);
            Vector2 at = position + ((camera - centred) * (1.0f - Depth));
            return new Rectangle((int)Math.Round(at.X), (int)Math.Round(at.Y), size.X, size.Y);
        }

        public void Draw(SpriteBatch spriteBatch, Vector2 camera, Rectangle view, float drawDepth, Color ink)
        {
            Texture2D cloth = Wisps(spriteBatch.GraphicsDevice);
            Rectangle at = Apparent(camera);

            if (!at.Intersects(view))
            {
                return;
            }

            //--- Two layers of the same wisps at their own pace, the slower one upside down, so the drift never reads as one strip sliding.
            Layer(spriteBatch, cloth, at, view, time * drift, false, ink * opacity, drawDepth);
            Layer(spriteBatch, cloth, at, view, (time * drift * 0.55f) + 190.0f, true, ink * (opacity * 0.6f), drawDepth - 0.000005f);
        }

        private void Layer(SpriteBatch spriteBatch, Texture2D cloth, Rectangle at, Rectangle view, float offset, bool flip, Color ink, float drawDepth)
        {
            int x = Math.Max(0, view.Left - at.X);
            int end = Math.Min(at.Width, view.Right - at.X);

            while (x < end)
            {
                int u = (int)(((x - offset) % Period) + Period) % Period;
                int w = Math.Min(Math.Min(Strip, Period - u), end - x);
                float t = MathHelper.Clamp(Math.Min(x + (w * 0.5f), at.Width - x - (w * 0.5f)) / EndFade, 0.0f, 1.0f);

                spriteBatch.Draw(cloth, new Rectangle(at.X + x, at.Y, w, at.Height), new Rectangle(u, 0, w, Rows), ink * (t * t * (3.0f - (2.0f * t))),
                    0.0f, Vector2.Zero, flip ? SpriteEffects.FlipVertically : SpriteEffects.None, drawDepth);
                x += w;
            }
        }

        private static Texture2D Wisps(GraphicsDevice device)
        {
            if (wisps != null && !wisps.IsDisposed)
            {
                return wisps;
            }

            Color[] pixels = new Color[Period * Rows];
            Random rnd = new Random(1895);
            float[] phase = new float[6];

            for (int i = 0; i < phase.Length; i++)
            {
                phase[i] = (float)rnd.NextDouble() * MathHelper.TwoPi;
            }

            for (int x = 0; x < Period; x++)
            {
                //--- Whole numbers of waves across, so the strip repeats without a seam.
                float a = x * MathHelper.TwoPi / Period;
                float thick = 0.62f + (0.22f * (float)Math.Sin((2 * a) + phase[0])) + (0.12f * (float)Math.Sin((5 * a) + phase[1])) + (0.06f * (float)Math.Sin((11 * a) + phase[2]));
                float rise = (0.12f * (float)Math.Sin((3 * a) + phase[3])) + (0.06f * (float)Math.Sin((7 * a) + phase[4]));

                for (int y = 0; y < Rows; y++)
                {
                    //--- Thickest a little below the middle, gone at the top and bottom.
                    float v = ((float)y / (Rows - 1)) - (0.55f + rise);
                    float body = (float)Math.Exp(-(v * v) / 0.045f);
                    byte c = (byte)(255 * MathHelper.Clamp(body * thick, 0.0f, 1.0f));
                    pixels[(y * Period) + x] = new Color(c, c, c, c);
                }
            }

            wisps = new Texture2D(device, Period, Rows);
            wisps.SetData(pixels);
            return wisps;
        }
    }
}
