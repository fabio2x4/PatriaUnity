using System;
using System.Collections.Generic;
using System.Runtime.CompilerServices;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;

namespace PMGuanabo2x4.Particles
{
    /// <summary>What a plant's leaves look like coming off it: a thorn bush's fine sprigs, or single broad leaves.</summary>
    public enum LeafShape { Oval, Sprig }

    /// <summary>A plant being cut: its leaves, twigs and pods come off where they grew on it, in the colours they are drawn in there; the leaves flutter down, the rest drops.</summary>
    public class ParticleEngine_Foliage : ParticleEngineBase
    {
        private enum Kind { Leaf, Twig, Pod }

        private struct Sample
        {
            public Vector2 At;
            public Color Ink;
            public Kind Kind;
        }

        private struct Bit
        {
            public Texture2D Picture;
            public Vector2 At, Velocity, Size;
            public Color Ink;
            public Kind Kind;
            public float Turn, Spin, Phase, Rate, Age, Rest, Lie;
            public bool Landed;
        }

        private readonly List<Bit> bits = new List<Bit>();
        private readonly Func<float, float, float> groundBelow;

        private const float Gravity = 1300.0f, Bounce = 0.25f, FadeSeconds = 0.7f, LongestFall = 6.0f;

        /// <summary>A leaf's own fall: how fast it sinks, how far a second it slides side to side, how soon the air takes the blow's speed off it.</summary>
        private const float Sink = 95.0f, Slide = 85.0f, Air = 3.4f;

        /// <summary>Darker than this a pixel is a pen line, and no leaf is ever given its colour.</summary>
        private const int PenBelow = 40;

        /// <summary>Each picture's leaf, twig and pod pixels, read off it once.</summary>
        private static readonly ConditionalWeakTable<Texture2D, List<Sample>> palettes = new ConditionalWeakTable<Texture2D, List<Sample>>();
        private static Texture2D[] ovals, sprigs, twigs, pods;

        /// <param name="groundBelow">World Y of the ground under an x, looking down from a y; float.MaxValue where there is none.</param>
        public ParticleEngine_Foliage(Func<float, float, float> groundBelow)
            : base(new List<Texture2D>() { CommonTextures.EmptyTexture4Line })
        {
            this.groundBelow = groundBelow;
            EngineType = ParticleEngineType.ObjectExplosion;
        }

        /// <summary>Takes leaves and twigs off one limb as it is drawn now (its picture, pivot, place, turn, size and flip), flung toward `side`.</summary>
        public void Shed(Texture2D picture, Vector2 origin, Vector2 at, float turn, Vector2 size, bool flip, LeafShape shape, int leaves, int twigCount, int side)
        {
            MakeShapes(picture.GraphicsDevice);
            List<Sample> all = palettes.GetValue(picture, Read);
            List<Sample> leafy = all.FindAll(s => s.Kind != Kind.Twig), woody = all.FindAll(s => s.Kind == Kind.Twig);
            Random rnd = Game2x4.rnd;

            for (int i = 0; i < leaves + twigCount; i++)
            {
                bool twig = i >= leaves;

                //--- A plant with green stems has no bark to read: its twigs are its own green.
                List<Sample> from = twig && woody.Count > 0 ? woody : leafy;
                if (from.Count == 0)
                {
                    continue;
                }

                Sample s = from[rnd.Next(from.Count)];
                Vector2 off = (s.At - origin) * size;
                off.X = flip ? -off.X : off.X;
                float c = (float)Math.Cos(turn), n = (float)Math.Sin(turn);
                Kind kind = twig ? Kind.Twig : s.Kind;
                Texture2D[] shapes = kind == Kind.Twig ? twigs : kind == Kind.Pod ? pods : shape == LeafShape.Sprig ? sprigs : ovals;
                Texture2D drawn = shapes[rnd.Next(shapes.Length)];
                float length = kind == Kind.Twig ? Range(rnd, 26, 58) : kind == Kind.Pod ? Range(rnd, 9, 13) : shape == LeafShape.Sprig ? Range(rnd, 20, 36) : Range(rnd, 17, 31);

                bits.Add(new Bit
                {
                    Picture = drawn,
                    At = at + new Vector2((off.X * c) - (off.Y * n), (off.X * n) + (off.Y * c)),
                    Velocity = new Vector2((side * Range(rnd, 60, 380)) + Range(rnd, -110, 110), -Range(rnd, 60, kind == Kind.Leaf ? 420 : 330)),
                    Size = new Vector2(length / drawn.Width),
                    Ink = Color.Lerp(s.Ink, Color.White, Range(rnd, 0.0f, 0.14f)),
                    Kind = kind,
                    Turn = Range(rnd, 0, MathHelper.TwoPi),
                    Spin = Range(rnd, -7, 7),
                    Phase = Range(rnd, 0, MathHelper.TwoPi),
                    Rate = Range(rnd, 3.2f, 5.6f),
                    Lie = Range(rnd, 1.2f, 3.2f),
                });
            }
        }

        public override bool IsDead { get { return bits.Count == 0; } }

        public override void Update(GameTime gameTime)
        {
            float elapsed = (float)gameTime.ElapsedGameTime.TotalSeconds;

            for (int i = bits.Count - 1; i >= 0; i--)
            {
                Bit b = bits[i];
                b.Age += elapsed;

                if (b.Landed)
                {
                    b.Rest += elapsed;
                }
                else
                {
                    Fall(ref b, elapsed);
                }

                if (b.Rest > b.Lie + FadeSeconds || b.Age > LongestFall + b.Lie)
                {
                    bits.RemoveAt(i);
                    continue;
                }

                bits[i] = b;
            }
        }

        private void Fall(ref Bit b, float elapsed)
        {
            if (b.Kind == Kind.Leaf)
            {
                //--- The air takes the blow's speed off it, then it slides from side to side as it sinks, slowest at each turn.
                float sway = (b.Age * b.Rate) + b.Phase;
                Vector2 drift = new Vector2((float)Math.Sin(sway) * Slide, Sink * (0.55f + (0.45f * Math.Abs((float)Math.Sin(sway)))));
                b.Velocity = Vector2.Lerp(b.Velocity, drift, 1.0f - (float)Math.Exp(-Air * elapsed));
                b.Turn += ((b.Spin * (float)Math.Exp(-1.5f * b.Age)) + ((float)Math.Cos(sway) * 1.4f)) * elapsed;
            }
            else
            {
                b.Velocity.Y += Gravity * elapsed;
                b.Turn += b.Spin * elapsed;
            }

            float before = b.At.Y;
            b.At += b.Velocity * elapsed;
            float ground = groundBelow(b.At.X, before - 40.0f) - 2.0f;

            if (b.At.Y < ground || b.Velocity.Y <= 0.0f)
            {
                return;
            }

            b.At.Y = ground;

            if (b.Kind != Kind.Leaf && b.Velocity.Y > 160.0f)
            {
                b.Velocity = new Vector2(b.Velocity.X * 0.5f, -b.Velocity.Y * Bounce);
                b.Spin *= 0.5f;
                return;
            }

            //--- Down flat, whichever way round it came.
            b.Landed = true;
            b.Turn = (float)Math.Round(b.Turn / MathHelper.Pi) * MathHelper.Pi + ((float)Math.Sin(b.Phase) * 0.16f);
        }

        public override void Draw(SpriteBatch spriteBatch)
        {
            foreach (Bit b in bits)
            {
                float a = MathHelper.Clamp(1.0f - ((b.Rest - b.Lie) / FadeSeconds), 0.0f, 1.0f);

                //--- A leaf in the air turns over and shows its edge; on the ground it lies foreshortened.
                float open = b.Kind == Kind.Pod ? 1.0f : b.Landed ? 0.6f : b.Kind == Kind.Twig ? 1.0f : 0.3f + (0.7f * Math.Abs((float)Math.Cos((b.Age * b.Rate * 0.8f) + b.Phase)));
                spriteBatch.Draw(b.Picture, b.At, null, b.Ink * a, b.Turn, new Vector2(b.Picture.Width / 2.0f, b.Picture.Height / 2.0f), new Vector2(b.Size.X, b.Size.Y * open), SpriteEffects.None, Depths.Loose());
            }
        }

        private static float Range(Random rnd, float min, float max) { return min + ((float)rnd.NextDouble() * (max - min)); }

        /// <summary>Reads a limb's picture: its pen lines left out, brown and grey are wood, bright ochre a pod, the rest leaf.</summary>
        private static List<Sample> Read(Texture2D picture)
        {
            Color[] all = new Color[picture.Width * picture.Height];
            picture.GetData(all);
            List<Sample> found = new List<Sample>();

            for (int i = 0; i < all.Length; i += 3)
            {
                Color p = all[i];
                int most = Math.Max(p.R, Math.Max(p.G, p.B)), least = Math.Min(p.R, Math.Min(p.G, p.B));

                if (p.A < 230 || most < PenBelow)
                {
                    continue;
                }

                float full = (most - least) / (float)most;
                Kind kind = p.R > 130 && full > 0.6f && p.G > p.R * 0.52f && p.G < p.R ? Kind.Pod : p.R >= p.G && full < 0.36f ? Kind.Twig : Kind.Leaf;
                found.Add(new Sample { At = new Vector2(i % picture.Width, i / picture.Width), Ink = p, Kind = kind });
            }

            return found;
        }

        private static void MakeShapes(GraphicsDevice device)
        {
            if (ovals != null && !ovals[0].IsDisposed)
            {
                return;
            }

            Random rnd = new Random(1895);
            ovals = Make(4, () => Print(device, 48, 24, Oval(rnd)));
            sprigs = Make(4, () => Print(device, 60, 34, Sprig(rnd)));
            twigs = Make(5, () => Print(device, 84, 30, Twig(rnd)));
            pods = Make(2, () => Print(device, 24, 14, (x, y) => (Ellipse(x, y, 12, 7, 10.5f, 5.5f), y > 8.0f ? 0.62f : 1.0f)));
        }

        private static Texture2D[] Make(int count, Func<Texture2D> one)
        {
            Texture2D[] made = new Texture2D[count];
            for (int i = 0; i < count; i++)
            {
                made[i] = one();
            }

            return made;
        }

        private static float Ellipse(float x, float y, float cx, float cy, float rx, float ry)
        {
            float dx = (x - cx) / rx, dy = (y - cy) / ry;
            return (1.0f - (float)Math.Sqrt((dx * dx) + (dy * dy))) * Math.Min(rx, ry);
        }

        /// <summary>One leaf: widest near its foot, a little bent, a dark midrib, veins off it and hatching on its lower half.</summary>
        private static Func<float, float, (float, float)> Oval(Random rnd)
        {
            float bend = Range(rnd, -4, 4), wide = Range(rnd, 7.5f, 9.5f);
            return (x, y) =>
            {
                float t = (x - 2) / 43.0f;
                if (t <= 0 || t >= 1)
                {
                    return (-1, 1);
                }

                float mid = 12 + (bend * (float)Math.Sin(t * Math.PI)), off = y - mid;
                float half = wide * (float)Math.Pow(Math.Sin(Math.Pow(t, 0.75) * Math.PI), 0.8) * (1.0f + (0.06f * (float)Math.Sin(t * 40)));
                bool vein = Math.Abs(((x - (Math.Abs(off) * 0.9f)) % 6.0f) - 3.0f) < 0.45f;
                return (half - Math.Abs(off), Math.Abs(off) < 0.7f ? 0.3f : vein ? (off > 0 ? 0.45f : 0.65f) : off > 0 ? 0.82f : 1.0f);
            };
        }

        /// <summary>A sprig: a thin stalk with small leaflets in pairs down it and one at its tip.</summary>
        private static Func<float, float, (float, float)> Sprig(Random rnd)
        {
            float bend = Range(rnd, -5, 5);
            int pairs = 5 + rnd.Next(3);
            return (x, y) =>
            {
                float Mid(float at) { return 17 + (bend * (float)Math.Sin(at / 60.0f * Math.PI)); }
                float best = x > 2 && x < 52 ? 1.1f - Math.Abs(y - Mid(x)) : -1;
                float shade = 0.3f;

                for (int k = 0; k <= pairs; k++)
                {
                    float foot = k == pairs ? 50 : 10 + (k * (40.0f / pairs)), reach = k == pairs ? 4.5f : 7.0f - Math.Abs(k - (pairs * 0.4f)) * 0.5f;

                    for (int s = -1; s <= (k == pairs ? -1 : 1); s += 2)
                    {
                        float a = k == pairs ? 0 : s * 1.05f, c = (float)Math.Cos(a), n = (float)Math.Sin(a);
                        float dx = x - foot, dy = y - Mid(foot), along = (dx * c) + (dy * n), across = (dy * c) - (dx * n);
                        float inside = Ellipse(along, across, reach, 0, reach, 2.6f);
                        if (inside > best)
                        {
                            best = inside;
                            shade = Math.Abs(across) < 0.35f ? 0.55f : across > 0 ? 0.82f : 1.0f;
                        }
                    }
                }

                return (best, shade);
            };
        }

        /// <summary>A twig: tapering, crooked, torn at its thick end, one or two stubs off it, its under side hatched.</summary>
        private static Func<float, float, (float, float)> Twig(Random rnd)
        {
            float a = Range(rnd, -4, 4), b = Range(rnd, -2, 2), phase = Range(rnd, 0, 6);
            int stubs = 1 + rnd.Next(2);
            float[] foot = { Range(rnd, 22, 36), Range(rnd, 44, 58) }, way = { rnd.Next(2) == 0 ? -1 : 1, rnd.Next(2) == 0 ? -1 : 1 }, reach = { Range(rnd, 13, 20), Range(rnd, 9, 14) };
            return (x, y) =>
            {
                float Mid(float at) { return 15 + (a * (float)Math.Sin(at / 84.0f * Math.PI)) + (b * (float)Math.Sin((at * 0.17f) + phase)); }
                float t = (x - 3 - (Math.Abs((y * 1.7f) % 4 - 2) * 1.2f)) / 78.0f, off = y - Mid(x);
                float best = t > 0 && t < 1 ? 3.4f - (t * 2.3f) - Math.Abs(off) : -1;
                float under = off;

                for (int k = 0; k < stubs; k++)
                {
                    float dx = x - foot[k], dy = (y - Mid(foot[k])) * way[k], along = (dx * 0.75f) + (dy * 0.66f), across = (dy * 0.75f) - (dx * 0.66f);
                    float inside = along > 0 && along < reach[k] ? 1.9f - (along / reach[k]) - Math.Abs(across) : -1;
                    if (inside > best)
                    {
                        best = inside;
                        under = across * way[k];
                    }
                }

                return (best, under > 0.5f ? (((int)(x + y) % 4) == 0 ? 0.5f : 0.75f) : 1.0f);
            };
        }

        /// <summary>A shape printed white to be inked: how far inside its edge a point is and its shade, a dark pen line round it.</summary>
        private static Texture2D Print(GraphicsDevice device, int w, int h, Func<float, float, (float inside, float shade)> shape)
        {
            const float Pen = 1.15f;
            const int Fine = 2;
            Color[] pixels = new Color[w * h * Fine * Fine];

            for (int y = 0; y < h * Fine; y++)
            {
                for (int x = 0; x < w * Fine; x++)
                {
                    (float inside, float shade) = shape((x + 0.5f) / Fine, (y + 0.5f) / Fine);
                    float cover = MathHelper.Clamp((inside * Fine) + 0.5f, 0.0f, 1.0f);
                    float line = MathHelper.Clamp((inside - Pen) * Fine + 0.5f, 0.0f, 1.0f);
                    float v = MathHelper.Lerp(0.14f, shade, line);
                    pixels[(y * w * Fine) + x] = new Color(v, v, v) * cover;
                }
            }

            Texture2D texture = new Texture2D(device, w * Fine, h * Fine);
            texture.SetData(pixels);
            return texture;
        }
    }
}
