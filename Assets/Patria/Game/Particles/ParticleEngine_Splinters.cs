using System;
using System.Collections.Generic;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;

namespace PMGuanabo2x4.Particles
{
    /// <summary>Wood going to splinters: jagged shards and chips flung from the whole body, spinning, falling and settling at its foot.</summary>
    public class ParticleEngine_Splinters : ParticleEngineBase
    {
        private const int SplinterCount = 160;
        private const int ChipCount = 55;

        /// <summary>Pixels per frame per frame, in the per-frame units every particle velocity uses.</summary>
        private const float Gravity = 0.42f;

        private const float DragPerFrame = 0.985f;

        /// <summary>Fraction of the fall a shard keeps when it strikes the ground, upward.</summary>
        private const float Bounce = 0.3f;

        private readonly List<float> lifespans = new List<float>();
        private readonly List<Color> inks = new List<Color>();
        private readonly float groundY;
        private bool emitted;

        private static readonly Color Negro = new Color(20, 17, 14);
        private static readonly Color Papel = new Color(239, 231, 214);

        /// <summary>Shard and chip silhouettes, made once: long splinters torn to a point or split at an end, and broken chips; white inside, a darker rim, grain along their length.</summary>
        private static Texture2D[] shards;
        private static Texture2D[] chips;

        /// <summary>Splinters off a whole body of wood, in the colours it is printed in.</summary>
        public ParticleEngine_Splinters(Texture2D wood, Rectangle body, float density = 1.0f)
            : base(new List<Texture2D>() { CommonTextures.EmptyTexture4Line })
        {
            Area = body;
            groundY = body.Bottom - 6;
            EngineType = ParticleEngineType.ObjectExplosion;
            MakeShapes(wood.GraphicsDevice);

            Color[] bark = Opaque(wood);
            Random rnd = Game2x4.rnd;
            int splinters = (int)(SplinterCount * density);

            for (int i = 0; i < splinters + (int)(ChipCount * density); i++)
            {
                Vector2 from = new Vector2(body.Left + (float)rnd.NextDouble() * body.Width, body.Top + (float)rnd.NextDouble() * body.Height);

                //--- Bark outside, pale fresh wood inside where it tore, and a few in the key ink.
                double pick = rnd.NextDouble();
                Color ink = pick < 0.15 ? Negro : pick < 0.5 ? Color.Lerp(Papel, bark[rnd.Next(bark.Length)], 0.25f) : bark[rnd.Next(bark.Length)];
                Emit(rnd, from, body.Center.ToVector2(), body.Width, body.Height, 0.0f, i < splinters, ink);
            }

            emitted = true;
        }

        /// <summary>Splinters off one piece that came away: from the very pixels it was drawn in (world points) and in their colours, flung toward `toward` (-1 west, 1 east, 0 either way).</summary>
        public ParticleEngine_Splinters(GraphicsDevice device, List<Vector2> points, List<Color> colours, float ground, float toward, int count)
            : base(new List<Texture2D>() { CommonTextures.EmptyTexture4Line })
        {
            groundY = ground;
            EngineType = ParticleEngineType.ObjectExplosion;
            MakeShapes(device);

            if (points.Count == 0)
            {
                emitted = true;
                return;
            }

            Vector2 min = points[0], max = points[0];

            for (int i = 1; i < points.Count; i++)
            {
                min = Vector2.Min(min, points[i]);
                max = Vector2.Max(max, points[i]);
            }

            Area = new Rectangle((int)min.X, (int)min.Y, (int)(max.X - min.X) + 1, (int)(max.Y - min.Y) + 1);
            Random rnd = Game2x4.rnd;
            int splinters = (int)(count * 0.72f);

            for (int i = 0; i < count; i++)
            {
                int k = rnd.Next(points.Count);

                //--- Its own wood, now and then the pale wood inside where it tore, and a few of its ink lines.
                double pick = rnd.NextDouble();
                Color ink = pick < 0.1 ? Negro : pick < 0.3 ? Color.Lerp(colours[k], Papel, 0.45f) : colours[k];
                Emit(rnd, points[k], Area.Center.ToVector2(), Area.Width, Area.Height, toward, i < splinters, ink);
            }

            emitted = true;
        }

        /// <summary>One shard from `from`, outward from the middle of what broke and the higher part further.</summary>
        private void Emit(Random rnd, Vector2 from, Vector2 middle, float width, float height, float toward, bool splinter, Color ink)
        {
            float side = (from.X - middle.X) / Math.Max(1.0f, width * 0.5f);
            float high = 1.0f - (from.Y - (middle.Y - (height * 0.5f))) / Math.Max(1.0f, height);
            float push = toward == 0.0f ? 0.0f : toward * Range(rnd, 1.5f, 5.0f);
            Vector2 velocity = new Vector2((side * Range(rnd, 2.0f, 6.5f)) + push + Range(rnd, -1.5f, 1.5f), -Range(rnd, 2.0f, 6.0f) - (high * Range(rnd, 1.0f, 4.0f)));

            Texture2D shape = splinter ? shards[rnd.Next(shards.Length)] : chips[rnd.Next(chips.Length)];
            Particle shard = new Particle(shape, from, velocity,
                (float)Math.Atan2(velocity.Y, velocity.X) + Range(rnd, -0.4f, 0.4f),
                splinter ? Range(rnd, -0.35f, 0.35f) : Range(rnd, -0.2f, 0.2f), 255);

            Vector2 size = splinter ? new Vector2(Range(rnd, 16.0f, 54.0f), Range(rnd, 4.0f, 9.0f)) : new Vector2(Range(rnd, 6.0f, 13.0f), Range(rnd, 5.0f, 10.0f));
            shard.Stretch = new Vector2(size.X / shape.Width, size.Y / shape.Height);

            inks.Add(ink);
            lifespans.Add(Range(rnd, 1100.0f, 1900.0f));
            Particles.Add(shard);
        }

        public override bool IsDead { get { return emitted && Particles.Count == 0; } }

        public override void Update(GameTime gameTime)
        {
            float frames = gameTime.ElapsedGameTime.Milliseconds / 16.6667f;

            for (int i = Particles.Count - 1; i >= 0; i--)
            {
                Particle shard = Particles[i];
                Vector2 velocity = (shard.Velocity + new Vector2(0.0f, Gravity * frames)) * (float)Math.Pow(DragPerFrame, frames);

                //--- Lands at the foot of what broke and lies there, rather than falling through the world.
                if (shard.Position.Y >= groundY && velocity.Y > 0.0f)
                {
                    velocity = new Vector2(velocity.X * 0.5f, -velocity.Y * Bounce);
                    shard.AngularVelocity *= 0.5f;
                    shard.Position = new Vector2(shard.Position.X, groundY);
                }

                shard.Velocity = velocity;
                shard.Update(gameTime);

                float age = shard.CurrentLifeTime / lifespans[i];

                if (age >= 1.0f)
                {
                    Particles.RemoveAt(i);
                    lifespans.RemoveAt(i);
                    inks.RemoveAt(i);
                    continue;
                }

                //--- Holds, then fades over the last two fifths of its life.
                float a = MathHelper.Clamp((1.0f - age) / 0.4f, 0.0f, 1.0f);
                Color ink = inks[i];
                shard.Color = new Color((byte)(ink.R * a), (byte)(ink.G * a), (byte)(ink.B * a), (byte)(255 * a));
            }
        }

        public override void Draw(SpriteBatch spriteBatch)
        {
            for (int i = 0; i < Particles.Count; i++)
            {
                Particles[i].Draw(spriteBatch);
            }
        }

        private static float Range(Random rnd, float min, float max)
        {
            return min + (float)rnd.NextDouble() * (max - min);
        }

        /// <summary>The colours the wood is actually printed in, its transparent margin left out.</summary>
        private static Color[] Opaque(Texture2D wood)
        {
            Color[] all = new Color[wood.Width * wood.Height];
            wood.GetData(all);

            List<Color> solid = new List<Color>();

            //--- Every seventh pixel is plenty to know a texture's palette, and a big one is read once.
            for (int i = 0; i < all.Length; i += 7)
            {
                if (all[i].A > 200)
                {
                    solid.Add(all[i]);
                }
            }

            return solid.Count > 0 ? solid.ToArray() : new[] { new Color(184, 129, 28) };
        }

        private static void MakeShapes(GraphicsDevice device)
        {
            if (shards != null)
            {
                return;
            }

            Random rnd = new Random(1895);
            shards = new Texture2D[10];
            chips = new Texture2D[8];

            for (int i = 0; i < shards.Length; i++)
            {
                shards[i] = Shape(device, 64, 14, Splinter(rnd, i), true, rnd);
            }

            for (int i = 0; i < chips.Length; i++)
            {
                chips[i] = Shape(device, 20, 18, Chip(rnd), false, rnd);
            }
        }

        /// <summary>A splinter's outline in a 0..1 box along x: thick at one end, torn to a point, a split end or a ragged break, its sides never straight.</summary>
        private static Vector2[] Splinter(Random rnd, int kind)
        {
            List<Vector2> top = new List<Vector2>();
            List<Vector2> bottom = new List<Vector2>();
            int n = 7;

            for (int k = 0; k <= n; k++)
            {
                float t = k / (float)n;
                float half = 0.5f * (1.0f - (float)Math.Pow(t, 1.4f + (kind % 3) * 0.5f)) + 0.04f;
                top.Add(new Vector2(t, 0.5f - half + Range(rnd, -0.08f, 0.08f)));
                bottom.Add(new Vector2(t, 0.5f + half + Range(rnd, -0.08f, 0.08f)));
            }

            List<Vector2> outline = new List<Vector2>(top);

            //--- The far end: a point, or split in two prongs.
            if (kind % 4 == 1)
            {
                outline[outline.Count - 1] = new Vector2(1.0f, 0.3f);
                outline.Add(new Vector2(0.82f, 0.5f));
                outline.Add(new Vector2(0.96f, 0.72f));
            }

            bottom.Reverse();
            outline.AddRange(bottom);

            //--- The near end broken across, ragged.
            outline.Add(new Vector2(Range(rnd, 0.0f, 0.06f), Range(rnd, 0.55f, 0.7f)));
            outline.Add(new Vector2(Range(rnd, 0.04f, 0.1f), 0.45f));
            outline.Add(new Vector2(Range(rnd, 0.0f, 0.05f), Range(rnd, 0.25f, 0.4f)));
            return outline.ToArray();
        }

        /// <summary>A broken chip: five to seven corners at odd distances round its middle.</summary>
        private static Vector2[] Chip(Random rnd)
        {
            int n = 5 + rnd.Next(3);
            Vector2[] pts = new Vector2[n];
            float start = Range(rnd, 0.0f, 1.0f);

            for (int k = 0; k < n; k++)
            {
                float a = (start + k + Range(rnd, -0.3f, 0.3f)) / n * MathHelper.TwoPi;
                float r = Range(rnd, 0.28f, 0.5f);
                pts[k] = new Vector2(0.5f + (float)Math.Cos(a) * r, 0.5f + (float)Math.Sin(a) * r);
            }

            return pts;
        }

        /// <summary>The outline printed: white inside, a darker rim one pixel in, a line or two of grain along a splinter, soft at its edge.</summary>
        private static Texture2D Shape(GraphicsDevice device, int w, int h, Vector2[] outline, bool grain, Random rnd)
        {
            const int Sub = 3;
            float[] cover = new float[w * h];

            for (int y = 0; y < h; y++)
            {
                for (int x = 0; x < w; x++)
                {
                    int inside = 0;

                    for (int sy = 0; sy < Sub; sy++)
                    {
                        for (int sx = 0; sx < Sub; sx++)
                        {
                            if (Inside(outline, (x + ((sx + 0.5f) / Sub)) / w, (y + ((sy + 0.5f) / Sub)) / h))
                            {
                                inside++;
                            }
                        }
                    }

                    cover[(y * w) + x] = inside / (float)(Sub * Sub);
                }
            }

            float g0 = Range(rnd, 0.3f, 0.45f), g1 = Range(rnd, 0.55f, 0.7f);
            Color[] pixels = new Color[w * h];

            for (int y = 0; y < h; y++)
            {
                for (int x = 0; x < w; x++)
                {
                    float c = cover[(y * w) + x];

                    if (c <= 0.0f)
                    {
                        continue;
                    }

                    bool rim = x == 0 || y == 0 || x == w - 1 || y == h - 1 || cover[(y * w) + x - 1] < 0.5f || cover[(y * w) + x + 1] < 0.5f || cover[((y - 1) * w) + x] < 0.5f || cover[((y + 1) * w) + x] < 0.5f;
                    float v = (y + 0.5f) / h;
                    bool line = grain && (Math.Abs(v - g0) < 0.5f / h || Math.Abs(v - g1) < 0.5f / h) && ((x / 7) % 3 != 0);
                    float shade = rim ? 0.42f : line ? 0.72f : 1.0f;
                    pixels[(y * w) + x] = new Color(shade, shade, shade) * c;
                }
            }

            Texture2D texture = new Texture2D(device, w, h);
            texture.SetData(pixels);
            return texture;
        }

        private static bool Inside(Vector2[] poly, float x, float y)
        {
            bool inside = false;

            for (int i = 0, j = poly.Length - 1; i < poly.Length; j = i++)
            {
                if (((poly[i].Y > y) != (poly[j].Y > y)) && (x < ((poly[j].X - poly[i].X) * (y - poly[i].Y) / (poly[j].Y - poly[i].Y)) + poly[i].X))
                {
                    inside = true ^ inside;
                }
            }

            return inside;
        }
    }
}
