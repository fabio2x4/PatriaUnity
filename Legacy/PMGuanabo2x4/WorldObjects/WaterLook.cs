using System;
using System.Collections.Generic;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Services.Presentation;

namespace PMGuanabo2x4
{
    /// <summary>
    /// The pass that draws clear water: the world under the water copied out, then each volume drawn
    /// over it through Water.fx, then its spray. Once per frame, after the world and before anything nearer.
    /// </summary>
    public sealed class WaterLook
    {
        private readonly Effect effect;
        private readonly Texture2D noise;
        private RenderTarget2D copy;
        //--- The frame as it was before the water at the frame's own size, for Restore; copy is at design size, for the water's own sums.
        private RenderTarget2D full;

        /// <summary>A soft round dot, for droplets, white water and mist.</summary>
        public Texture2D Dot { get; private set; }

        /// <summary>White streaks running down, wrapping both ways: a waterfall's sheet.</summary>
        public Texture2D Streaks { get; private set; }

        /// <summary>White across, falling away softly to both sides: a sheet of water with no hard edge.</summary>
        public Texture2D Bar { get; private set; }

        public WaterLook(GraphicsDevice device, Effect effect)
        {
            this.effect = effect;
            this.noise = MakeNoise(device);
            this.Dot = MakeDot(device);
            this.Streaks = MakeStreaks(device);
            this.Bar = MakeBar(device);
            Set("NoiseTexture", noise);
        }

        /// <summary>
        /// Draws every clear volume in the list that is on screen. A world point lands on the frame at
        /// itself times zoom plus offset, shake included; zoom is 1 but where the camera has drawn back.
        /// </summary>
        public void Draw(GraphicsDevice device, SpriteBatch spriteBatch, IList<WaterObject> waters, Vector2 offset, float light, float zoom = 1.0f)
        {
            RenderTargetBinding[] previous = device.GetRenderTargets();
            Texture2D frame = previous.Length > 0 ? previous[0].RenderTarget as Texture2D : null;

            //--- Drawn straight to the back buffer there is nothing to copy; the print look stands in.
            if (frame == null)
            {
                Drew = false;
                return;
            }

            Rectangle screen = Game2x4.ClientBounds;
            bool any = false;

            for (int i = 0; i < waters.Count && !any; i++)
            {
                any = waters[i].Clear && waters[i].OnFrame(offset, screen, zoom);
            }

            Drew = any;
            if (!any)
            {
                return;
            }

            if (copy == null || copy.Width != screen.Width || copy.Height != screen.Height)
            {
                copy?.Dispose();
                copy = new RenderTarget2D(device, screen.Width, screen.Height);
            }

            if (full == null || full.Width != frame.Width || full.Height != frame.Height)
            {
                full?.Dispose();
                full = new RenderTarget2D(device, frame.Width, frame.Height);
            }

            //--- The frame cannot be read while it is being drawn into, so what is behind the water is copied out first: whole, and at design size.
            device.SetRenderTarget(full);
            spriteBatch.Begin(SpriteSortMode.Deferred, BlendState.Opaque, SamplerState.PointClamp);
            spriteBatch.Draw(frame, Vector2.Zero, Color.White);
            spriteBatch.End();
            device.SetRenderTarget(copy);
            spriteBatch.Begin(SpriteSortMode.Deferred, BlendState.Opaque, SamplerState.LinearClamp);
            spriteBatch.Draw(frame, screen, Color.White);
            spriteBatch.End();
            device.SetRenderTargets(previous);

            Matrix transform = zoom < 1.0f ? Matrix.CreateScale(zoom, zoom, 1.0f) * Matrix.CreateTranslation(offset.X, offset.Y, 0.0f) : Matrix.CreateTranslation(offset.X, offset.Y, 0.0f);
            transform *= VirtualScreen.Frame;
            Set("ScreenSize", new Vector2(copy.Width, copy.Height));
            Set("Camera", zoom < 1.0f ? -offset / zoom : -offset);
            Set("Zoom", zoom < 1.0f ? zoom : 1.0f);
            Set("Light", light);

            for (int i = 0; i < waters.Count; i++)
            {
                WaterObject water = waters[i];

                if (!water.Clear || !water.OnFrame(offset, screen, zoom))
                {
                    continue;
                }

                water.SetParameters(this);
                device.SamplerStates[1] = SamplerState.LinearWrap;
                spriteBatch.Begin(SpriteSortMode.Deferred, BlendState.Opaque, SamplerState.LinearClamp, null, null, effect, transform);
                water.DrawColumns(spriteBatch, copy, offset, screen, zoom);
                spriteBatch.End();
            }

            spriteBatch.Begin(SpriteSortMode.Deferred, BlendState.AlphaBlend, SamplerState.LinearClamp, null, null, null, transform);

            for (int i = 0; i < waters.Count; i++)
            {
                if (waters[i].Clear && !waters[i].Hidden)
                {
                    waters[i].DrawSpray(spriteBatch, Dot);
                }
            }

            spriteBatch.End();
        }

        /// <summary>True when the last Draw laid clear water on the frame, so Restore has a copy to put back.</summary>
        public bool Drew { get; private set; }

        private RenderTarget2D restore;

        //--- Restore's two writes: the copy's colour with no coverage, then the terrain's coverage alone, added up.
        private static readonly BlendState ColourOnly = new BlendState { ColorWriteChannels = ColorWriteChannels.Red | ColorWriteChannels.Green | ColorWriteChannels.Blue,
            ColorSourceBlend = Blend.One, ColorDestinationBlend = Blend.Zero, AlphaSourceBlend = Blend.One, AlphaDestinationBlend = Blend.Zero };
        private static readonly BlendState CoverageOnly = new BlendState { ColorWriteChannels = ColorWriteChannels.Alpha,
            ColorSourceBlend = Blend.One, ColorDestinationBlend = Blend.Zero, AlphaSourceBlend = Blend.One, AlphaDestinationBlend = Blend.InverseSourceAlpha };

        /// <summary>
        /// Water behind the terrain (Fabio, 2026-11-25: the ends were square over the banks): the frame as it was before the water is put
        /// back wherever terrain is drawn, so a bank, a rock or a lip stands in front of the water, and whatever stood in front of them too.
        /// </summary>
        public void Restore(GraphicsDevice device, SpriteBatch spriteBatch, Matrix transform, Action<SpriteBatch> terrain)
        {
            if (!Drew || full == null)
            {
                return;
            }

            RenderTargetBinding[] previous = device.GetRenderTargets();
            if (restore == null || restore.Width != full.Width || restore.Height != full.Height)
            {
                restore?.Dispose();
                restore = new RenderTarget2D(device, full.Width, full.Height);
            }

            device.SetRenderTarget(restore);
            device.Clear(Color.Transparent);
            spriteBatch.Begin(SpriteSortMode.Deferred, ColourOnly, SamplerState.PointClamp);
            spriteBatch.Draw(full, Vector2.Zero, Color.White);
            spriteBatch.End();
            spriteBatch.Begin(SpriteSortMode.Deferred, CoverageOnly, null, null, null, null, transform * VirtualScreen.Frame);
            terrain(spriteBatch);
            spriteBatch.End();
            device.SetRenderTargets(previous);

            spriteBatch.Begin(SpriteSortMode.Deferred, BlendState.NonPremultiplied, SamplerState.PointClamp);
            spriteBatch.Draw(restore, Vector2.Zero, Color.White);
            spriteBatch.End();
        }

        /// <summary>Sets a parameter if the compiled effect kept it, so a changed shader cannot crash a frame.</summary>
        public void Set(string name, float value) { effect.Parameters[name]?.SetValue(value); }

        public void Set(string name, Vector2 value) { effect.Parameters[name]?.SetValue(value); }

        public void Set(string name, Vector3 value) { effect.Parameters[name]?.SetValue(value); }

        public void Set(string name, Texture2D value) { effect.Parameters[name]?.SetValue(value); }

        /// <summary>
        /// One tile, wrapping on both axes: two smooth ripple fields in red and green, the lace of foam
        /// cells in blue, and the brighter web of caustics in alpha. Made once, never drawn art.
        /// </summary>
        private static Texture2D MakeNoise(GraphicsDevice device)
        {
            const int size = 256;
            Random random = new Random(1895);
            float[] ripplesA = Smooth(random, size, new[] { 4, 8, 16 }, new[] { 0.5f, 0.32f, 0.18f });
            float[] ripplesB = Smooth(random, size, new[] { 4, 8, 16 }, new[] { 0.5f, 0.32f, 0.18f });
            float[] patches = Smooth(random, size, new[] { 4, 8 }, new[] { 0.6f, 0.4f });
            float[] lace = Cells(random, size, 14, 9.0f);
            float[] web = Cells(random, size, 7, 6.0f);
            Color[] pixels = new Color[size * size];

            for (int i = 0; i < pixels.Length; i++)
            {
                float foam = MathHelper.Clamp((lace[i] * 0.65f) + (patches[i] * 0.45f) - 0.05f, 0.0f, 1.0f);
                pixels[i] = new Color(ripplesA[i], ripplesB[i], foam, web[i]);
            }

            Texture2D texture = new Texture2D(device, size, size, false, SurfaceFormat.Color);
            texture.SetData(pixels);
            return texture;
        }

        /// <summary>Value noise summed over a few lattices, each a whole number of cells across, so the tile wraps.</summary>
        private static float[] Smooth(Random random, int size, int[] cells, float[] weights)
        {
            float[] sum = new float[size * size];

            for (int o = 0; o < cells.Length; o++)
            {
                int n = cells[o];
                float[] lattice = new float[n * n];

                for (int i = 0; i < lattice.Length; i++)
                {
                    lattice[i] = (float)random.NextDouble();
                }

                for (int y = 0; y < size; y++)
                {
                    for (int x = 0; x < size; x++)
                    {
                        float fx = x * n / (float)size;
                        float fy = y * n / (float)size;
                        int x0 = (int)fx;
                        int y0 = (int)fy;
                        float tx = Ease(fx - x0);
                        float ty = Ease(fy - y0);
                        int x1 = (x0 + 1) % n;
                        int y1 = (y0 + 1) % n;

                        float top = MathHelper.Lerp(lattice[(y0 * n) + x0], lattice[(y0 * n) + x1], tx);
                        float bottom = MathHelper.Lerp(lattice[(y1 * n) + x0], lattice[(y1 * n) + x1], tx);
                        sum[(y * size) + x] += MathHelper.Lerp(top, bottom, ty) * weights[o];
                    }
                }
            }

            return sum;
        }

        /// <summary>Bright along the borders between cells, one point a cell, wrapping: lace for foam, a web for caustics.</summary>
        private static float[] Cells(Random random, int size, int n, float sharpness)
        {
            Vector2[] points = new Vector2[n * n];

            for (int i = 0; i < points.Length; i++)
            {
                points[i] = new Vector2((float)random.NextDouble(), (float)random.NextDouble());
            }

            float[] result = new float[size * size];
            float cell = size / (float)n;

            for (int y = 0; y < size; y++)
            {
                for (int x = 0; x < size; x++)
                {
                    float fx = x / cell;
                    float fy = y / cell;
                    int cx = (int)fx;
                    int cy = (int)fy;
                    float first = float.MaxValue;
                    float second = float.MaxValue;

                    for (int dy = -1; dy <= 1; dy++)
                    {
                        for (int dx = -1; dx <= 1; dx++)
                        {
                            int px = cx + dx;
                            int py = cy + dy;
                            Vector2 p = points[(((py % n) + n) % n * n) + (((px % n) + n) % n)];
                            float d = Vector2.Distance(new Vector2(fx, fy), new Vector2(px + p.X, py + p.Y));

                            if (d < first)
                            {
                                second = first;
                                first = d;
                            }
                            else if (d < second)
                            {
                                second = d;
                            }
                        }
                    }

                    result[(y * size) + x] = MathHelper.Clamp(1.0f - ((second - first) * sharpness * 0.5f), 0.0f, 1.0f);
                }
            }

            return result;
        }

        /// <summary>Value noise on a lattice far finer across than down, so it comes out as streaks; brightened toward its peaks.</summary>
        private static Texture2D MakeStreaks(GraphicsDevice device)
        {
            const int wide = 128;
            const int tall = 256;
            Random random = new Random(411);
            float[] sum = new float[wide * tall];
            int[,] lattices = { { 32, 3 }, { 16, 2 }, { 64, 6 } };
            float[] weights = { 0.5f, 0.3f, 0.2f };

            for (int o = 0; o < weights.Length; o++)
            {
                int nx = lattices[o, 0];
                int ny = lattices[o, 1];
                float[] lattice = new float[nx * ny];

                for (int i = 0; i < lattice.Length; i++)
                {
                    lattice[i] = (float)random.NextDouble();
                }

                for (int y = 0; y < tall; y++)
                {
                    for (int x = 0; x < wide; x++)
                    {
                        float fx = x * nx / (float)wide;
                        float fy = y * ny / (float)tall;
                        int x0 = (int)fx;
                        int y0 = (int)fy;
                        float tx = Ease(fx - x0);
                        float ty = Ease(fy - y0);
                        int x1 = (x0 + 1) % nx;
                        int y1 = (y0 + 1) % ny;
                        float top = MathHelper.Lerp(lattice[(y0 * nx) + x0], lattice[(y0 * nx) + x1], tx);
                        float bottom = MathHelper.Lerp(lattice[(y1 * nx) + x0], lattice[(y1 * nx) + x1], tx);
                        sum[(y * wide) + x] += MathHelper.Lerp(top, bottom, ty) * weights[o];
                    }
                }
            }

            Color[] pixels = new Color[wide * tall];

            for (int i = 0; i < pixels.Length; i++)
            {
                float v = MathHelper.Clamp((sum[i] - 0.38f) / 0.4f, 0.0f, 1.0f);
                pixels[i] = Color.White * (v * v);
            }

            Texture2D texture = new Texture2D(device, wide, tall);
            texture.SetData(pixels);
            return texture;
        }

        private static float Ease(float t)
        {
            return t * t * (3.0f - (2.0f * t));
        }

        private static Texture2D MakeBar(GraphicsDevice device)
        {
            const int wide = 64;
            Color[] pixels = new Color[wide];

            for (int x = 0; x < wide; x++)
            {
                float off = Math.Abs(((x + 0.5f) / wide * 2.0f) - 1.0f);
                float t = 1.0f - (off * off * off);
                pixels[x] = Color.White * t;
            }

            Texture2D texture = new Texture2D(device, wide, 1);
            texture.SetData(pixels);
            return texture;
        }

        private static Texture2D MakeDot(GraphicsDevice device)
        {
            const int size = 32;
            Color[] pixels = new Color[size * size];

            for (int y = 0; y < size; y++)
            {
                for (int x = 0; x < size; x++)
                {
                    float d = Vector2.Distance(new Vector2(x + 0.5f, y + 0.5f), new Vector2(size / 2.0f)) / (size / 2.0f);
                    float t = MathHelper.Clamp(1.0f - d, 0.0f, 1.0f);
                    pixels[(y * size) + x] = Color.White * (t * t * (3.0f - (2.0f * t)));
                }
            }

            Texture2D texture = new Texture2D(device, size, size);
            texture.SetData(pixels);
            return texture;
        }
    }
}
