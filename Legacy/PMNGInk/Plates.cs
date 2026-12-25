using System;
using System.Collections.Generic;
using SixLabors.ImageSharp;
using SixLabors.ImageSharp.PixelFormats;

namespace PMNGInk
{
    /// <summary>The plate operations: key from a scan, spot from a key, and the press that combines them.</summary>
    public static class Plates
    {
        private static readonly Rgba32 Clear = new Rgba32(0, 0, 0, 0);

        /// <summary>A phone scan becomes a key plate: everything darker than the threshold is ink, the rest is nothing.</summary>
        public static Image<Rgba32> Ink(Image<Rgba32> scan, float threshold, int despeckle)
        {
            int w = scan.Width, h = scan.Height;
            bool[] dark = new bool[w * h];

            scan.ProcessPixelRows(rows =>
            {
                for (int y = 0; y < h; y++)
                {
                    Span<Rgba32> row = rows.GetRowSpan(y);
                    for (int x = 0; x < w; x++)
                    {
                        //--- A transparent scan pixel is paper, not ink.
                        dark[y * w + x] = row[x].A > 8 && Palette.Luminance(row[x]) < threshold;
                    }
                }
            });

            //--- Drop specks with too few dark neighbours; scanner noise reads as stray ink otherwise.
            if (despeckle > 0)
            {
                bool[] cleaned = (bool[])dark.Clone();
                for (int y = 1; y < h - 1; y++)
                {
                    for (int x = 1; x < w - 1; x++)
                    {
                        if (!dark[y * w + x]) continue;

                        int n = 0;
                        for (int dy = -1; dy <= 1; dy++)
                        {
                            for (int dx = -1; dx <= 1; dx++)
                            {
                                if ((dx != 0 || dy != 0) && dark[(y + dy) * w + (x + dx)]) n++;
                            }
                        }

                        if (n < despeckle) cleaned[y * w + x] = false;
                    }
                }
                dark = cleaned;
            }

            Rgba32 negro = Palette.Get("negro");
            Image<Rgba32> key = new Image<Rgba32>(w, h);
            key.ProcessPixelRows(rows =>
            {
                for (int y = 0; y < h; y++)
                {
                    Span<Rgba32> row = rows.GetRowSpan(y);
                    for (int x = 0; x < w; x++)
                    {
                        row[x] = dark[y * w + x] ? negro : Clear;
                    }
                }
            });

            return key;
        }

        /// <summary>Which borders of a plate are outside the picture. A tiling backdrop has no left or right.</summary>
        [Flags]
        public enum Edges
        {
            None = 0,
            Left = 1,
            Right = 2,
            Top = 4,
            Bottom = 8,
            All = Left | Right | Top | Bottom,
        }

        /// <summary>The spot plate: flood from the border, and whatever the flood never reached is inside the drawing.</summary>
        public static Image<Rgba32> Plate(Image<Rgba32> key, Rgba32 fill, Edges from = Edges.All)
        {
            int w = key.Width, h = key.Height;
            bool[] ink = new bool[w * h];

            key.ProcessPixelRows(rows =>
            {
                for (int y = 0; y < h; y++)
                {
                    Span<Rgba32> row = rows.GetRowSpan(y);
                    for (int x = 0; x < w; x++)
                    {
                        ink[y * w + x] = row[x].A > 8;
                    }
                }
            });

            bool[] outside = new bool[w * h];
            Stack<int> pending = new Stack<int>();

            void Seed(int x, int y)
            {
                int i = y * w + x;
                if (!ink[i] && !outside[i])
                {
                    outside[i] = true;
                    pending.Push(i);
                }
            }

            //--- Only the borders that really are outside it. A layer that tiles runs off its own left
            //--- and right, so seeding there floods in under the art and the whole band comes back empty.
            if ((from & Edges.Top) != 0)    { for (int x = 0; x < w; x++) Seed(x, 0); }
            if ((from & Edges.Bottom) != 0) { for (int x = 0; x < w; x++) Seed(x, h - 1); }
            if ((from & Edges.Left) != 0)   { for (int y = 0; y < h; y++) Seed(0, y); }
            if ((from & Edges.Right) != 0)  { for (int y = 0; y < h; y++) Seed(w - 1, y); }

            while (pending.Count > 0)
            {
                int i = pending.Pop();
                int x = i % w, y = i / w;

                if (x > 0)     Seed(x - 1, y);
                if (x < w - 1) Seed(x + 1, y);
                if (y > 0)     Seed(x, y - 1);
                if (y < h - 1) Seed(x, y + 1);
            }

            Image<Rgba32> plate = new Image<Rgba32>(w, h);
            plate.ProcessPixelRows(rows =>
            {
                for (int y = 0; y < h; y++)
                {
                    Span<Rgba32> row = rows.GetRowSpan(y);
                    for (int x = 0; x < w; x++)
                    {
                        int i = y * w + x;
                        //--- Ink counts as inside, so the spot runs under the line rather than stopping at it.
                        row[x] = outside[i] ? Clear : fill;
                    }
                }
            });

            return plate;
        }

        /// <summary>Paper, then the spot plate pushed off register, then the key on top, then grain.</summary>
        public static Image<Rgba32> Press(Image<Rgba32> key, Image<Rgba32> plate, Rgba32? paper, int offsetX, int offsetY, float grain, int seed)
        {
            int w = key.Width, h = key.Height;
            Image<Rgba32> outImg = new Image<Rgba32>(w, h);

            Rgba32[] flat = new Rgba32[w * h];
            if (paper.HasValue)
            {
                for (int i = 0; i < flat.Length; i++) flat[i] = paper.Value;
            }

            //--- Spot plate, deliberately misregistered.
            if (plate != null)
            {
                plate.ProcessPixelRows(rows =>
                {
                    for (int y = 0; y < h; y++)
                    {
                        int ty = y + offsetY;
                        if (ty < 0 || ty >= h) continue;

                        Span<Rgba32> row = rows.GetRowSpan(y);
                        for (int x = 0; x < w; x++)
                        {
                            int tx = x + offsetX;
                            if (tx < 0 || tx >= w || row[x].A <= 8) continue;
                            flat[ty * w + tx] = row[x];
                        }
                    }
                });
            }

            //--- Key plate on top, in register.
            key.ProcessPixelRows(rows =>
            {
                for (int y = 0; y < h; y++)
                {
                    Span<Rgba32> row = rows.GetRowSpan(y);
                    for (int x = 0; x < w; x++)
                    {
                        if (row[x].A > 8) flat[y * w + x] = row[x];
                    }
                }
            });

            //--- Grain belongs to the paper, so it multiplies over everything and never over nothing.
            Random rng = new Random(seed);
            outImg.ProcessPixelRows(rows =>
            {
                for (int y = 0; y < h; y++)
                {
                    Span<Rgba32> row = rows.GetRowSpan(y);
                    for (int x = 0; x < w; x++)
                    {
                        Rgba32 p = flat[y * w + x];
                        if (p.A > 8 && grain > 0.0f)
                        {
                            float k = 1.0f - (float)rng.NextDouble() * grain;
                            p = new Rgba32((byte)(p.R * k), (byte)(p.G * k), (byte)(p.B * k), p.A);
                        }
                        row[x] = p;
                    }
                }
            });

            return outImg;
        }

        /// <summary>Transparent margin on each side, as left, right, top, bottom.</summary>
        public static (int, int, int, int) Padding(Image<Rgba32> img, int alphaThreshold)
        {
            int minX = img.Width, minY = img.Height, maxX = -1, maxY = -1;

            img.ProcessPixelRows(rows =>
            {
                for (int y = 0; y < img.Height; y++)
                {
                    Span<Rgba32> row = rows.GetRowSpan(y);
                    for (int x = 0; x < row.Length; x++)
                    {
                        if (row[x].A <= alphaThreshold) continue;

                        if (x < minX) minX = x;
                        if (x > maxX) maxX = x;
                        if (y < minY) minY = y;
                        if (y > maxY) maxY = y;
                    }
                }
            });

            //--- Fully transparent: report the whole canvas as padding rather than nonsense.
            if (maxX < 0)
            {
                return (img.Width, 0, img.Height, 0);
            }

            return (minX, img.Width - 1 - maxX, minY, img.Height - 1 - maxY);
        }

        /// <summary>Crops the transparent margin away, so a texture's box is its art and placement is predictable.</summary>
        public static Image<Rgba32> Trim(Image<Rgba32> img, int alphaThreshold)
        {
            (int left, int right, int top, int bottom) = Padding(img, alphaThreshold);

            int w = img.Width - left - right;
            int h = img.Height - top - bottom;

            if (w <= 0 || h <= 0)
            {
                throw new InvalidOperationException("Nothing opaque to keep.");
            }

            Image<Rgba32> cut = new Image<Rgba32>(w, h);
            Sheets.Blit(img, cut, -left, -top);
            return cut;
        }

        /// <summary>Recolour one ink to another, so a drawn actor yields a whole family without redrawing.</summary>
        public static void Swap(Image<Rgba32> img, Rgba32 from, Rgba32 to, int tolerance)
        {
            int cut = tolerance * tolerance * 3;

            img.ProcessPixelRows(rows =>
            {
                for (int y = 0; y < img.Height; y++)
                {
                    Span<Rgba32> row = rows.GetRowSpan(y);
                    for (int x = 0; x < row.Length; x++)
                    {
                        if (row[x].A > 8 && Palette.Distance(row[x], from) <= cut)
                        {
                            row[x] = new Rgba32(to.R, to.G, to.B, row[x].A);
                        }
                    }
                }
            });
        }
    }
}
