using System;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;

namespace PMGuanabo2x4
{
    /// <summary>Light through the storm: soft shafts of papel breaking through the cloud, raked like the rain.</summary>
    public class LightPlate : IDisposable
    {
        private struct Shaft
        {
            public float Anchor;
            public float Breadth;
            public float Phase;
            public float Period;
        }

        private readonly Texture2D screen;
        private readonly Shaft[] shafts;

        /// <summary>Raked like the rain, so the light and the weather come off the same sky.</summary>
        private const float Rake = -14.0f * (MathHelper.Pi / 180.0f);

        /// <summary>The shafts sit about as far off as the middle hills, so they slide behind the player at that pace.</summary>
        private const float Parallax = 0.6f;

        /// <summary>A shaft as drawn, before its own breadth.</summary>
        private const int ShaftWidth = 360;
        private const int ShaftHeight = 960;

        /// <summary>The beam texture, stretched to the shaft; smooth enough that filtering hides the scale.</summary>
        private const int BeamWidth = 64;
        private const int BeamHeight = 240;

        /// <summary>How far the gaps in the cloud drift, pixels a second.</summary>
        private const float Drift = 5.0f;

        private float time;
        private float cameraX;
        private readonly float span;

        private static readonly Color Paper = new Color(239, 231, 214);

        /// <summary>Light adds: the beam is summed onto what is under it, so it brightens the papel sky as well as the dark ground.</summary>
        public static readonly BlendState Add = new BlendState
        {
            ColorSourceBlend = Blend.One,
            AlphaSourceBlend = Blend.One,
            ColorDestinationBlend = Blend.One,
            AlphaDestinationBlend = Blend.One,
        };

        public LightPlate(GraphicsDevice device, float strength, Rectangle view)
        {
            strength = MathHelper.Clamp(strength, 0.0f, 1.0f);
            screen = Beam(device, strength);

            span = view.Width * 1.8f;
            shafts = new Shaft[3];

            for (int i = 0; i < shafts.Length; i++)
            {
                shafts[i] = new Shaft
                {
                    Anchor = (span / shafts.Length * i) + Game2x4.rnd.Next(120),
                    Breadth = 0.8f + ((float)Game2x4.rnd.NextDouble() * 0.7f),
                    Phase = (float)Game2x4.rnd.NextDouble() * MathHelper.TwoPi,
                    Period = 11.0f + ((float)Game2x4.rnd.NextDouble() * 9.0f),
                };
            }
        }

        /// <summary>One shaft's beam: brightest along its middle near the top, fading down its length and out to soft sides. Premultiplied, as the batch expects.</summary>
        private static Texture2D Beam(GraphicsDevice device, float strength)
        {
            Color[] pixels = new Color[BeamWidth * BeamHeight];
            float peak = 0.38f * strength;

            for (int py = 0; py < BeamHeight; py++)
            {
                float down = (py + 0.5f) / BeamHeight;
                float along = MathHelper.Clamp(down / 0.08f, 0.0f, 1.0f) * (float)Math.Pow(1.0f - down, 0.7);

                for (int px = 0; px < BeamWidth; px++)
                {
                    float side = Math.Abs(((px + 0.5f) / BeamWidth * 2.0f) - 1.0f);
                    float across = (float)Math.Pow(1.0f - (side * side), 2.5);

                    byte a = (byte)(255.0f * peak * along * across);
                    pixels[(py * BeamWidth) + px] = new Color(a, a, a, a);
                }
            }

            Texture2D sheet = new Texture2D(device, BeamWidth, BeamHeight, false, SurfaceFormat.Color);
            sheet.SetData(pixels);
            return sheet;
        }

        public void Update(float seconds, float cameraX)
        {
            time += seconds;
            this.cameraX = cameraX;
        }

        /// <summary>Where a shaft's top left sits on screen, wrapped so three of them cover any stretch of the chapter.</summary>
        private Vector2 TopOf(Shaft shaft)
        {
            float x = (shaft.Anchor + (Drift * time) - (cameraX * Parallax)) % span;

            if (x < 0.0f)
            {
                x += span;
            }

            return new Vector2(x - (span - Game2x4.DesignWidth) * 0.5f, -60.0f);
        }

        /// <summary>How open the cloud is over a shaft, 0 to 1: each comes and goes on its own slow cycle.</summary>
        private float Open(Shaft shaft)
        {
            float wave = (float)Math.Sin((time / shaft.Period * MathHelper.TwoPi) + shaft.Phase);
            return MathHelper.Clamp((wave * 1.4f) + 0.4f, 0.0f, 1.0f);
        }

        /// <summary>The shafts over the world, in a linearly filtered batch so the beam stays smooth.</summary>
        public void Draw(SpriteBatch spriteBatch, float flash)
        {
            for (int i = 0; i < shafts.Length; i++)
            {
                float open = MathHelper.Clamp(Open(shafts[i]) + flash, 0.0f, 1.0f);

                if (open <= 0.0f)
                {
                    continue;
                }

                spriteBatch.Draw(screen, TopOf(shafts[i]), null, Paper * open, Rake, Vector2.Zero,
                    new Vector2(ShaftWidth * shafts[i].Breadth / BeamWidth, (float)ShaftHeight / BeamHeight), SpriteEffects.None, 0.0f);
            }
        }

        /// <summary>True where a point on screen is inside the bright upper part of an open shaft.</summary>
        public bool Lights(Vector2 point)
        {
            for (int i = 0; i < shafts.Length; i++)
            {
                if (Open(shafts[i]) < 0.35f)
                {
                    continue;
                }

                Vector2 local = point - TopOf(shafts[i]);
                float cos = (float)Math.Cos(-Rake);
                float sin = (float)Math.Sin(-Rake);
                float lx = (local.X * cos) - (local.Y * sin);
                float ly = (local.X * sin) + (local.Y * cos);

                float width = ShaftWidth * shafts[i].Breadth;

                if (lx >= width * 0.15f && lx <= width * 0.85f && ly >= 0.0f && ly <= ShaftHeight * 0.6f)
                {
                    return true;
                }
            }

            return false;
        }

        public void Dispose()
        {
            screen.Dispose();
        }
    }
}
