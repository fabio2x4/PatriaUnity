using System;
using System.Collections.Generic;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;

namespace PMGuanabo2x4.Particles
{
    /// <summary>A stone body breaking: its own picture split into jagged pieces along its shape, turned as it was, flung out, landing and fading; grit with them.</summary>
    public class ParticleEngine_Shards : ParticleEngineBase
    {
        private sealed class Piece
        {
            public Texture2D Picture;
            public Vector2 Origin;
            public Vector2 Centre;
            public Vector2 Velocity;
            public float Rotation;
            public float Spin;
            public float Rest;
            public float Life;
            public float Age;
            public bool Landed;
            public float Depth;
        }

        private struct Grit
        {
            public Vector2 At;
            public Vector2 Velocity;
            public float Radius;
            public float Life;
            public float Age;
            public Color Ink;
        }

        private readonly List<Piece> pieces = new List<Piece>();
        private readonly List<Grit> grit = new List<Grit>();
        private readonly Func<float, float, float> groundBelow;
        private readonly float scale;
        private readonly float gritDepth;

        private const float Gravity = 1700.0f;

        /// <summary>Fraction of its fall a piece keeps on striking the ground, upward, once.</summary>
        private const float Bounce = 0.3f;

        private const float FadeSeconds = 0.6f;

        /// <summary>Picture pixels the cut between two pieces wanders either side of a straight line.</summary>
        private const float Jag = 5.0f;

        /// <summary>The broken face of a cut, in the pen the drawings are inked with.</summary>
        private static readonly Color Pen = new Color(44, 25, 21);

        /// <param name="groundBelow">World Y of the ground under an x, looking down from a y; float.MaxValue where there is none.</param>
        public ParticleEngine_Shards(Texture2D picture, Vector2 centre, float rotation, float scale, float depth, Func<float, float, float> groundBelow)
            : base(new List<Texture2D>() { CommonTextures.EmptyTexture4Line })
        {
            this.groundBelow = groundBelow;
            this.scale = scale;
            this.gritDepth = Math.Max(0.0f, depth - 0.0004f);
            EngineType = ParticleEngineType.ObjectExplosion;

            int w = picture.Width, h = picture.Height;
            Area = new Rectangle((int)(centre.X - (w * scale * 0.5f)), (int)(centre.Y - (h * scale * 0.5f)), (int)(w * scale), (int)(h * scale));

            Color[] pixels = new Color[w * h];
            picture.GetData(pixels);

            Random rnd = Game2x4.rnd;
            Vector2 middle = new Vector2(w * 0.5f, h * 0.5f);
            float radius = Math.Min(w, h) * 0.5f;

            //--- A core a little off the middle in three small pieces, where it gave, and a ring of wedges round it.
            List<Vector2> seeds = new List<Vector2>();
            float core = Range(rnd, 0.0f, MathHelper.TwoPi);

            for (int k = 0; k < 3; k++)
            {
                seeds.Add(middle + (Direction(core + (k * MathHelper.TwoPi / 3.0f)) * radius * Range(rnd, 0.15f, 0.3f)));
            }

            int ring = 6 + rnd.Next(3);
            float start = Range(rnd, 0.0f, MathHelper.TwoPi);

            for (int k = 0; k < ring; k++)
            {
                float a = start + ((k + Range(rnd, -0.3f, 0.3f)) / ring * MathHelper.TwoPi);
                seeds.Add(middle + (Direction(a) * radius * Range(rnd, 0.55f, 0.8f)));
            }

            int[] owner = Cut(pixels, w, h, seeds, rnd);

            for (int k = 0; k < seeds.Count; k++)
            {
                AddPiece(rnd, picture.GraphicsDevice, pixels, owner, w, h, k, middle, radius, centre, rotation, depth - 0.0002f - (k * 0.00002f));
            }

            AddGrit(rnd, pixels, w, h, middle, centre, rotation);
        }

        /// <summary>Which piece each opaque pixel goes with: the nearest seed, the distance wobbled so no cut runs straight.</summary>
        private static int[] Cut(Color[] pixels, int w, int h, List<Vector2> seeds, Random rnd)
        {
            const int Cell = 6;
            int gw = (w / Cell) + 2, gh = (h / Cell) + 2;
            float[][] noise = new float[seeds.Count][];

            for (int k = 0; k < seeds.Count; k++)
            {
                noise[k] = new float[gw * gh];

                for (int i = 0; i < noise[k].Length; i++)
                {
                    noise[k][i] = Range(rnd, -Jag, Jag);
                }
            }

            int[] owner = new int[w * h];

            for (int y = 0; y < h; y++)
            {
                for (int x = 0; x < w; x++)
                {
                    int i = (y * w) + x;

                    if (pixels[i].A == 0)
                    {
                        owner[i] = -1;
                        continue;
                    }

                    float best = float.MaxValue;

                    for (int k = 0; k < seeds.Count; k++)
                    {
                        float d = Vector2.Distance(new Vector2(x + 0.5f, y + 0.5f), seeds[k]) + Smooth(noise[k], gw, x / (float)Cell, y / (float)Cell);

                        if (d < best)
                        {
                            best = d;
                            owner[i] = k;
                        }
                    }
                }
            }

            return owner;
        }

        /// <summary>One piece: its pixels lifted out into a picture of its own, the faces where it tore from its neighbours inked dark.</summary>
        private void AddPiece(Random rnd, GraphicsDevice device, Color[] pixels, int[] owner, int w, int h, int k, Vector2 middle, float radius, Vector2 centre, float rotation, float depth)
        {
            int x0 = w, y0 = h, x1 = -1, y1 = -1;
            Vector2 sum = Vector2.Zero;
            int count = 0;

            for (int y = 0; y < h; y++)
            {
                for (int x = 0; x < w; x++)
                {
                    if (owner[(y * w) + x] != k)
                    {
                        continue;
                    }

                    x0 = Math.Min(x0, x);
                    y0 = Math.Min(y0, y);
                    x1 = Math.Max(x1, x);
                    y1 = Math.Max(y1, y);
                    sum += new Vector2(x + 0.5f, y + 0.5f);
                    count++;
                }
            }

            //--- A seed the wobble starved of pixels, or a crumb too small to read as a piece.
            if (count < 12)
            {
                return;
            }

            int pw = x1 - x0 + 1, ph = y1 - y0 + 1;
            Color[] own = new Color[pw * ph];

            for (int y = y0; y <= y1; y++)
            {
                for (int x = x0; x <= x1; x++)
                {
                    int i = (y * w) + x;

                    if (owner[i] != k)
                    {
                        continue;
                    }

                    Color c = pixels[i];
                    bool face = c.A > 200 && (Other(owner, w, h, x - 1, y, k) || Other(owner, w, h, x + 1, y, k) || Other(owner, w, h, x, y - 1, k) || Other(owner, w, h, x, y + 1, k));
                    own[((y - y0) * pw) + (x - x0)] = face ? Color.Lerp(c, Pen, 0.65f) : c;
                }
            }

            Texture2D texture = new Texture2D(device, pw, ph);
            texture.SetData(own);

            Vector2 mass = sum / count;
            Vector2 offset = mass - middle;
            float reach = offset.Length() / Math.Max(1.0f, radius);
            Vector2 away = offset.LengthSquared() > 1.0f ? Vector2.Normalize(offset) : Direction(Range(rnd, 0.0f, MathHelper.TwoPi));
            Matrix turn = Matrix.CreateRotationZ(rotation);
            Vector2 worldAway = Vector2.TransformNormal(away, turn);

            pieces.Add(new Piece
            {
                Picture = texture,
                Origin = mass - new Vector2(x0, y0),
                Centre = centre + Vector2.TransformNormal(offset * scale, turn),
                Velocity = (worldAway * Range(rnd, 110.0f, 220.0f) * (0.5f + reach)) + new Vector2(Range(rnd, -30.0f, 30.0f), -Range(rnd, 170.0f, 300.0f)),
                Rotation = rotation,
                Spin = Range(rnd, 2.5f, 7.0f) * (worldAway.X < 0.0f ? -1.0f : 1.0f),
                Rest = (float)Math.Sqrt(count / MathHelper.Pi) * scale * 0.7f,
                Life = Range(rnd, 2.2f, 3.0f),
                Depth = Math.Max(0.0f, depth),
            });
        }

        /// <summary>Grit off the breaking faces, in the stone's own colours.</summary>
        private void AddGrit(Random rnd, Color[] pixels, int w, int h, Vector2 middle, Vector2 centre, float rotation)
        {
            Matrix turn = Matrix.CreateRotationZ(rotation);

            for (int n = 0, tries = 0; n < 45 && tries < 2000; tries++)
            {
                int x = rnd.Next(w), y = rnd.Next(h);
                Color c = pixels[(y * w) + x];

                if (c.A < 220)
                {
                    continue;
                }

                Vector2 offset = new Vector2(x + 0.5f, y + 0.5f) - middle;
                Vector2 away = offset.LengthSquared() > 1.0f ? Vector2.Normalize(offset) : Vector2.UnitY * -1.0f;
                Vector2 worldAway = Vector2.TransformNormal(away, turn);

                grit.Add(new Grit
                {
                    At = centre + Vector2.TransformNormal(offset * scale, turn),
                    Velocity = (worldAway * Range(rnd, 120.0f, 380.0f)) + new Vector2(0.0f, -Range(rnd, 120.0f, 320.0f)),
                    Radius = Range(rnd, 1.2f, 2.8f),
                    Life = Range(rnd, 0.6f, 1.2f),
                    Ink = (n % 6 == 0) ? Color.Lerp(c, Pen, 0.6f) : c,
                });
                n++;
            }
        }

        private static bool Other(int[] owner, int w, int h, int x, int y, int k)
        {
            if (x < 0 || y < 0 || x >= w || y >= h)
            {
                return false;
            }

            int o = owner[(y * w) + x];
            return o >= 0 && o != k;
        }

        /// <summary>The lattice of noise read between its points.</summary>
        private static float Smooth(float[] lattice, int gw, float gx, float gy)
        {
            int ix = (int)gx, iy = (int)gy;
            float fx = gx - ix, fy = gy - iy;
            float a = lattice[(iy * gw) + ix], b = lattice[(iy * gw) + ix + 1];
            float c = lattice[((iy + 1) * gw) + ix], d = lattice[((iy + 1) * gw) + ix + 1];
            return MathHelper.Lerp(MathHelper.Lerp(a, b, fx), MathHelper.Lerp(c, d, fx), fy);
        }

        public override bool IsDead { get { return pieces.Count == 0 && grit.Count == 0; } }

        public override void Update(GameTime gameTime)
        {
            float elapsed = (float)gameTime.ElapsedGameTime.TotalSeconds;

            for (int i = pieces.Count - 1; i >= 0; i--)
            {
                Piece piece = pieces[i];
                piece.Age += elapsed;

                if (piece.Age >= piece.Life)
                {
                    piece.Picture.Dispose();
                    pieces.RemoveAt(i);
                    continue;
                }

                if (piece.Landed)
                {
                    //--- Skids a little and comes to rest.
                    piece.Velocity.X *= (float)Math.Exp(-9.0f * elapsed);
                    piece.Centre.X += piece.Velocity.X * elapsed;
                    piece.Rotation += piece.Spin * elapsed;
                    piece.Spin *= (float)Math.Exp(-9.0f * elapsed);
                    continue;
                }

                piece.Velocity.Y += Gravity * elapsed;
                piece.Centre += piece.Velocity * elapsed;
                piece.Rotation += piece.Spin * elapsed;

                float ground = groundBelow(piece.Centre.X, piece.Centre.Y - piece.Rest);

                if (piece.Velocity.Y > 0.0f && piece.Centre.Y + piece.Rest >= ground)
                {
                    piece.Centre.Y = ground - piece.Rest;

                    if (piece.Velocity.Y > 240.0f)
                    {
                        piece.Velocity = new Vector2(piece.Velocity.X * 0.5f, -piece.Velocity.Y * Bounce);
                        piece.Spin *= 0.5f;
                    }
                    else
                    {
                        piece.Landed = true;
                        piece.Velocity.Y = 0.0f;
                    }
                }
            }

            for (int i = grit.Count - 1; i >= 0; i--)
            {
                Grit g = grit[i];
                g.Age += elapsed;

                if (g.Age >= g.Life)
                {
                    grit.RemoveAt(i);
                    continue;
                }

                g.Velocity.Y += Gravity * elapsed;
                g.At += g.Velocity * elapsed;

                //--- Grit lies where it falls.
                float ground = groundBelow(g.At.X, g.At.Y - 8.0f);
                if (g.At.Y >= ground)
                {
                    g.At.Y = ground;
                    g.Velocity = Vector2.Zero;
                }

                grit[i] = g;
            }
        }

        public override void Draw(SpriteBatch spriteBatch)
        {
            for (int i = 0; i < pieces.Count; i++)
            {
                Piece piece = pieces[i];
                float alpha = MathHelper.Clamp((piece.Life - piece.Age) / FadeSeconds, 0.0f, 1.0f);
                spriteBatch.Draw(piece.Picture, piece.Centre, null, Color.White * alpha, piece.Rotation, piece.Origin, scale, SpriteEffects.None, piece.Depth);
            }

            Texture2D dot = Game2x4.Water?.Dot ?? CommonTextures.EmptyTexture4Line;

            for (int i = 0; i < grit.Count; i++)
            {
                Grit g = grit[i];
                float alpha = MathHelper.Clamp((g.Life - g.Age) / 0.3f, 0.0f, 1.0f);
                int r = (int)Math.Ceiling(g.Radius);
                spriteBatch.Draw(dot, new Rectangle((int)Math.Round(g.At.X) - r, (int)Math.Round(g.At.Y) - r, r * 2, r * 2), null, g.Ink * alpha, 0.0f, Vector2.Zero, SpriteEffects.None, Math.Max(0.0f, Depths.Link(gritDepth, i)));
            }
        }

        private static Vector2 Direction(float angle)
        {
            return new Vector2((float)Math.Cos(angle), (float)Math.Sin(angle));
        }

        private static float Range(Random rnd, float min, float max)
        {
            return min + ((float)rnd.NextDouble() * (max - min));
        }
    }
}
