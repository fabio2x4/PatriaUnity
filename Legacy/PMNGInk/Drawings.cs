using System;
using System.Collections.Generic;
using System.IO;
using System.Text.Json;
using SixLabors.ImageSharp;
using SixLabors.ImageSharp.PixelFormats;
using SixLabors.ImageSharp.Processing;

namespace PMNGInk
{
    /// <summary>The drawing sheet: every scanned drawing in the game and how it is cut out of its paper.</summary>
    public sealed class DrawingSheet
    {
        /// <summary>Where the cut-outs are written, relative to the sheet file.</summary>
        public string Output { get; set; } = "../PMGuanabo2x4/Content/images";

        /// <summary>Where the scans live, relative to the sheet file.</summary>
        public string Source { get; set; } = "drawings";

        public List<DrawingModel> Drawings { get; set; } = new List<DrawingModel>();

        private static readonly JsonSerializerOptions Options = new JsonSerializerOptions
        {
            PropertyNameCaseInsensitive = true,
            ReadCommentHandling = JsonCommentHandling.Skip,
            AllowTrailingCommas = true,
        };

        public static DrawingSheet Load(string path)
        {
            return JsonSerializer.Deserialize<DrawingSheet>(File.ReadAllText(path), Options)
                ?? throw new ArgumentException($"{path} is empty.");
        }

        /// <summary>Cuts out every drawing, or the one named.</summary>
        public int Cut(string sheetPath, string only, Action<string> report)
        {
            string root = Path.GetDirectoryName(Path.GetFullPath(sheetPath)) ?? ".";
            string outputDir = Path.Combine(root, Output);
            Directory.CreateDirectory(outputDir);

            int done = 0;

            foreach (DrawingModel drawing in Drawings)
            {
                if (!string.IsNullOrWhiteSpace(only) && !string.Equals(only, drawing.Name, StringComparison.OrdinalIgnoreCase))
                {
                    continue;
                }

                string scan = Path.Combine(root, Source, drawing.Scan ?? drawing.Name + ".jpg");

                if (!File.Exists(scan))
                {
                    throw new FileNotFoundException($"{drawing.Name}: no {scan}.");
                }

                using Image<Rgba32> source = Image.Load<Rgba32>(scan);
                using Image<Rgba32> cut = Cutout.Cut(source, drawing, out string note);

                string outPath = Path.Combine(outputDir, drawing.Name + ".png");
                cut.SaveAsPng(outPath);

                report($"{drawing.Name,-12} {cut.Width}x{cut.Height}  {note}  {outPath}");
                done++;
            }

            if (done == 0 && !string.IsNullOrWhiteSpace(only))
            {
                throw new ArgumentException($"No drawing named '{only}' in the sheet.");
            }

            return done;
        }
    }

    /// <summary>One drawing: its scan, how its pen is told from its paper, and what inside it is solid.</summary>
    public sealed class DrawingModel
    {
        /// <summary>Base name of the PNG, and the TextureName a level file uses.</summary>
        public string Name { get; set; }

        /// <summary>What it is, for whoever reads the sheet. Never used by the pipeline.</summary>
        public string Note { get; set; }

        /// <summary>The scan's file name in the source folder. Defaults to Name.jpg.</summary>
        public string Scan { get; set; }

        /// <summary>Darkness below which a pixel is paper: stains, grain and faint guide lines drop out here.</summary>
        public float Floor { get; set; } = 0.10f;

        /// <summary>Darkness at which the pen is fully opaque.</summary>
        public float Full { get; set; } = 0.62f;

        /// <summary>Curve between the two; under 1 keeps faint strokes stronger.</summary>
        public float Gamma { get; set; } = 0.9f;

        /// <summary>Ink every stroke is printed in, whatever pen drew it.</summary>
        public string Ink { get; set; } = "negro";

        /// <summary>Ink under the pen inside a body, where the drawing's paper should stay paper.</summary>
        public string Fill { get; set; } = "papel";

        /// <summary>Strokes this close count as one drawing; everything outside the largest is dropped.</summary>
        public int Link { get; set; } = 14;

        /// <summary>Keep every mark instead of only the largest drawing.</summary>
        public bool KeepAll { get; set; }

        /// <summary>Clear pixels left round the cut-out.</summary>
        public int Margin { get; set; } = 6;

        /// <summary>Output size against the scan. A scan is far finer than the game needs.</summary>
        public float Scale { get; set; } = 0.5f;

        /// <summary>Solid parts to fill, in scan pixels. Without any, nothing is filled and the paper shows through.</summary>
        public List<BodyModel> Bodies { get; set; } = new List<BodyModel>();
    }

    /// <summary>A solid part found row by row between its outermost strokes, inside a window that follows it down.</summary>
    public sealed class BodyModel
    {
        /// <summary>Guide points as [y, centre x]; rows between them are interpolated.</summary>
        public List<int[]> Path { get; set; } = new List<int[]>();

        /// <summary>Half the window's width either side of the centre.</summary>
        public int Half { get; set; } = 40;

        /// <summary>Darkness that counts as an outline stroke.</summary>
        public float Edge { get; set; } = 0.35f;

        /// <summary>Rows wider than this are a stray stroke caught in the window, and are left unfilled.</summary>
        public int MaxWidth { get; set; } = 120;

        /// <summary>Rows over which the fill fades in at the top, so it melts into whatever it hangs from.</summary>
        public int Feather { get; set; }
    }

    /// <summary>A pen drawing on paper becomes a soft-edged cut-out: the pen kept, the paper gone, the solid parts filled.</summary>
    public static class Cutout
    {
        public static Image<Rgba32> Cut(Image<Rgba32> scan, DrawingModel d, out string note)
        {
            int w = scan.Width, h = scan.Height;
            float[] alpha = new float[w * h];
            bool[] ink = new bool[w * h];

            scan.ProcessPixelRows(rows =>
            {
                for (int y = 0; y < h; y++)
                {
                    Span<Rgba32> row = rows.GetRowSpan(y);
                    for (int x = 0; x < w; x++)
                    {
                        //--- Red and green only: cream paper is low in blue, and blue would read it as faint ink.
                        float dark = (255f - (row[x].R + row[x].G) * 0.5f) / 255f;
                        float t = Math.Clamp((dark - d.Floor) / (d.Full - d.Floor), 0f, 1f);
                        alpha[y * w + x] = MathF.Pow(t, d.Gamma);
                        ink[y * w + x] = alpha[y * w + x] > 0.25f;
                    }
                }
            });

            int groups = d.KeepAll ? 0 : KeepLargest(alpha, ink, w, h, d.Link);

            float[] fill = new float[w * h];
            foreach (BodyModel body in d.Bodies)
            {
                Band(alpha, fill, w, h, body);
            }

            //--- Crop to what is left, plus the margin.
            int minX = w, minY = h, maxX = -1, maxY = -1;
            for (int y = 0; y < h; y++)
            {
                for (int x = 0; x < w; x++)
                {
                    int i = y * w + x;
                    if (alpha[i] > 0.06f || fill[i] > 0f)
                    {
                        minX = Math.Min(minX, x); maxX = Math.Max(maxX, x);
                        minY = Math.Min(minY, y); maxY = Math.Max(maxY, y);
                    }
                }
            }

            if (maxX < 0)
            {
                throw new InvalidOperationException($"{d.Name}: nothing darker than Floor {d.Floor} on the scan.");
            }

            minX = Math.Max(0, minX - d.Margin); minY = Math.Max(0, minY - d.Margin);
            maxX = Math.Min(w - 1, maxX + d.Margin); maxY = Math.Min(h - 1, maxY + d.Margin);
            int cw = maxX - minX + 1, ch = maxY - minY + 1;

            Rgba32 inkC = Palette.Get(d.Ink), fillC = Palette.Get(d.Fill);
            Image<Rgba32> cut = new Image<Rgba32>(cw, ch);

            cut.ProcessPixelRows(rows =>
            {
                for (int y = 0; y < ch; y++)
                {
                    Span<Rgba32> row = rows.GetRowSpan(y);
                    for (int x = 0; x < cw; x++)
                    {
                        int i = (y + minY) * w + (x + minX);
                        float a = alpha[i], f = fill[i];

                        //--- Pen over fill inside a body, pen alone outside, mixed premultiplied where a body fades in.
                        float outA = f + (1f - f) * a;
                        if (outA <= 0f)
                        {
                            row[x] = new Rgba32(inkC.R, inkC.G, inkC.B, 0);
                            continue;
                        }

                        float r = (f * (inkC.R * a + fillC.R * (1f - a)) + (1f - f) * inkC.R * a) / outA;
                        float g = (f * (inkC.G * a + fillC.G * (1f - a)) + (1f - f) * inkC.G * a) / outA;
                        float b = (f * (inkC.B * a + fillC.B * (1f - a)) + (1f - f) * inkC.B * a) / outA;
                        row[x] = new Rgba32((byte)MathF.Round(r), (byte)MathF.Round(g), (byte)MathF.Round(b), (byte)MathF.Round(outA * 255f));
                    }
                }
            });

            if (Math.Abs(d.Scale - 1f) > 0.001f)
            {
                int ow = Math.Max(1, (int)MathF.Round(cw * d.Scale)), oh = Math.Max(1, (int)MathF.Round(ch * d.Scale));
                cut.Mutate(c => c.Resize(new ResizeOptions { Size = new Size(ow, oh), Sampler = KnownResamplers.Bicubic, PremultiplyAlpha = true }));
            }

            note = $"crop {minX},{minY} {cw}x{ch}" + (d.KeepAll ? "" : $", kept 1 of {groups} groups") + $", {d.Bodies.Count} bodies";
            return cut;
        }

        /// <summary>Drops every mark not linked to the largest drawing: scan borders, stains, stray dots.</summary>
        private static int KeepLargest(float[] alpha, bool[] ink, int w, int h, int link)
        {
            bool[] linked = Dilate(ink, w, h, link);
            int[] label = new int[w * h];
            Stack<int> pending = new Stack<int>();
            int next = 0, best = 0, bestSize = 0;

            for (int start = 0; start < w * h; start++)
            {
                if (!linked[start] || label[start] != 0) continue;

                next++;
                int size = 0;
                label[start] = next;
                pending.Push(start);

                while (pending.Count > 0)
                {
                    int c = pending.Pop();
                    size++;
                    int cx = c % w, cy = c / w;

                    for (int dy = -1; dy <= 1; dy++)
                    {
                        for (int dx = -1; dx <= 1; dx++)
                        {
                            int nx = cx + dx, ny = cy + dy;
                            if (nx < 0 || ny < 0 || nx >= w || ny >= h) continue;

                            int n = ny * w + nx;
                            if (linked[n] && label[n] == 0)
                            {
                                label[n] = next;
                                pending.Push(n);
                            }
                        }
                    }
                }

                if (size > bestSize)
                {
                    bestSize = size;
                    best = next;
                }
            }

            for (int i = 0; i < w * h; i++)
            {
                if (label[i] != best)
                {
                    alpha[i] = 0f;
                    ink[i] = false;
                }
            }

            return next;
        }

        /// <summary>Square dilation, rows then columns, so a wide radius costs no more than a narrow one.</summary>
        private static bool[] Dilate(bool[] m, int w, int h, int r)
        {
            bool[] a = new bool[w * h], b = new bool[w * h];

            for (int y = 0; y < h; y++)
            {
                int last = int.MinValue / 2;
                for (int x = 0; x < w; x++) { if (m[y * w + x]) last = x; if (x - last <= r) a[y * w + x] = true; }
                last = int.MaxValue / 2;
                for (int x = w - 1; x >= 0; x--) { if (m[y * w + x]) last = x; if (last - x <= r) a[y * w + x] = true; }
            }

            for (int x = 0; x < w; x++)
            {
                int last = int.MinValue / 2;
                for (int y = 0; y < h; y++) { if (a[y * w + x]) last = y; if (y - last <= r) b[y * w + x] = true; }
                last = int.MaxValue / 2;
                for (int y = h - 1; y >= 0; y--) { if (a[y * w + x]) last = y; if (last - y <= r) b[y * w + x] = true; }
            }

            return b;
        }

        /// <summary>Fills one body: each row between its outermost strokes in the window, steadied over nine rows.</summary>
        private static void Band(float[] alpha, float[] fill, int w, int h, BodyModel body)
        {
            if (body.Path == null || body.Path.Count < 2)
            {
                throw new ArgumentException("A body needs at least two [y, x] guide points.");
            }

            int top = body.Path[0][0], bottom = body.Path[body.Path.Count - 1][0];
            int n = bottom - top + 1;
            int[] left = new int[n], right = new int[n];

            for (int k = 0; k < n; k++)
            {
                int y = top + k, seg = 0;
                while (seg < body.Path.Count - 2 && y > body.Path[seg + 1][0]) seg++;

                int[] p = body.Path[seg], q = body.Path[seg + 1];
                float t = (float)(y - p[0]) / Math.Max(1, q[0] - p[0]);
                int centre = (int)MathF.Round(p[1] + (q[1] - p[1]) * t);

                left[k] = -1;
                right[k] = -1;
                if (y < 0 || y >= h) continue;

                for (int x = Math.Max(0, centre - body.Half); x <= Math.Min(w - 1, centre + body.Half); x++)
                {
                    if (alpha[y * w + x] > body.Edge)
                    {
                        if (left[k] < 0) left[k] = x;
                        right[k] = x;
                    }
                }
            }

            //--- A median over nine rows, so one stray stroke crossing the window cannot widen the body.
            List<int> ls = new List<int>(), rs = new List<int>();
            for (int k = 0; k < n; k++)
            {
                ls.Clear();
                rs.Clear();
                for (int j = Math.Max(0, k - 4); j <= Math.Min(n - 1, k + 4); j++)
                {
                    if (left[j] >= 0) { ls.Add(left[j]); rs.Add(right[j]); }
                }

                if (ls.Count == 0) continue;

                ls.Sort();
                rs.Sort();
                int l = ls[ls.Count / 2], r = rs[rs.Count / 2];
                if (r <= l || r - l > body.MaxWidth) continue;

                int y = top + k;
                float weight = body.Feather > 0 ? Math.Min(1f, (float)k / body.Feather) : 1f;
                for (int x = l; x <= r; x++)
                {
                    fill[y * w + x] = Math.Max(fill[y * w + x], weight);
                }
            }
        }
    }
}
