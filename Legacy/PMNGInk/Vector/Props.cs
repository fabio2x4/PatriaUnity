using System;
using System.Collections.Generic;
using System.IO;
using System.Text.Json;
using System.Text.Json.Serialization;
using SixLabors.ImageSharp;
using SixLabors.ImageSharp.PixelFormats;
using SixLabors.ImageSharp.Processing;

namespace PMNGInk.Vector
{
    /// <summary>
    /// The prop sheet: every flat prop in the game, what it is drawn from and how it is printed.
    /// Both halves are text and both are committed, so a prop's PNG is build output and never the
    /// only copy of anything — change an ink here and every prop that uses it is one command away.
    /// </summary>
    public sealed class PropSheet
    {
        /// <summary>Where the finished frames are written, relative to the sheet file.</summary>
        public string Output { get; set; } = "../PMGuanabo2x4/Content/images";

        /// <summary>Where the SVG sources live, relative to the sheet file.</summary>
        public string Source { get; set; } = "props";

        public List<PropModel> Props { get; set; } = new List<PropModel>();

        private static readonly JsonSerializerOptions Options = new JsonSerializerOptions
        {
            PropertyNameCaseInsensitive = true,
            ReadCommentHandling = JsonCommentHandling.Skip,
            AllowTrailingCommas = true,
            WriteIndented = true,
        };

        public static PropSheet Load(string path)
        {
            return JsonSerializer.Deserialize<PropSheet>(File.ReadAllText(path), Options)
                ?? throw new ArgumentException($"{path} is empty.");
        }

        /// <summary>
        /// Redraws every prop, or the one named. Nothing intermediate is written: the key plate is
        /// rendered, the spot plate derived and the frame pressed in memory, because a key plate on
        /// disk is a second copy of something the SVG already says and it goes stale silently.
        /// </summary>
        public int Press(string sheetPath, string only, Action<string> report)
        {
            string root = Path.GetDirectoryName(Path.GetFullPath(sheetPath)) ?? ".";
            string sourceDir = Path.Combine(root, Source);
            string outputDir = Path.Combine(root, Output);

            Directory.CreateDirectory(outputDir);

            int done = 0;

            foreach (PropModel prop in Props)
            {
                if (!string.IsNullOrWhiteSpace(only) && !string.Equals(only, prop.Name, StringComparison.OrdinalIgnoreCase))
                {
                    continue;
                }

                string svg = Path.Combine(sourceDir, (string.IsNullOrWhiteSpace(prop.From) ? prop.Name : prop.From) + ".svg");

                if (!File.Exists(svg))
                {
                    throw new FileNotFoundException($"{prop.Name}: no {svg}.");
                }

                using Image<Rgba32> key = SvgPlate.Render(svg, Palette.Get(prop.Key), prop.Width, prop.Height, prop.Supersample);
                using Image<Rgba32> plate = Plates.Plate(key, Palette.Get(prop.Ink), prop.Borders);

                //--- Paper is "none" for a prop, which is a cut-out over the world rather than a sheet.
                Rgba32? ground = string.Equals(prop.Paper, "none", StringComparison.OrdinalIgnoreCase)
                    ? (Rgba32?)null
                    : Palette.Get(prop.Paper);

                using Image<Rgba32> pressed = Plates.Press(
                    key, plate, ground, prop.SlipX, prop.SlipY, prop.Grain, prop.Seed);

                //--- Fabio's drawings laid over the print as they are: already inked, so no plate and no slip.
                foreach (DrawingOverModel drawing in prop.Drawings ?? new List<DrawingOverModel>())
                {
                    using Image<Rgba32> picture = Image.Load<Rgba32>(Path.Combine(sourceDir, drawing.Image));

                    if (drawing.FlipX)
                    {
                        picture.Mutate(c => c.Flip(FlipMode.Horizontal));
                    }

                    pressed.Mutate(c => c.DrawImage(picture, new Point(drawing.X, drawing.Y), 1.0f));
                }

                //--- Cut after pressing, so the piece is the same pixels as that part of the whole.
                if (prop.Crop != null)
                {
                    if (prop.Crop.Length != 4)
                    {
                        throw new ArgumentException($"{prop.Name}: Crop is [x, y, width, height].");
                    }

                    pressed.Mutate(c => c.Crop(new Rectangle(prop.Crop[0], prop.Crop[1], prop.Crop[2], prop.Crop[3])));
                }

                if (prop.Line != null)
                {
                    Split(pressed, prop);
                }

                string outPath = Path.Combine(outputDir, prop.Name + ".png");
                pressed.SaveAsPng(outPath);

                report($"{prop.Name,-12} {pressed.Width}x{pressed.Height}  {prop.Ink}  {outPath}");
                done++;
            }

            if (done == 0 && !string.IsNullOrWhiteSpace(only))
            {
                throw new ArgumentException($"No prop named '{only}' in the sheet.");
            }

            return done;
        }

        /// <summary>Clears everything on one side of a polyline, column by column: the two halves of one picture fit back together exactly.</summary>
        private static void Split(Image<Rgba32> image, PropModel prop)
        {
            bool above = string.Equals(prop.Keep, "above", StringComparison.OrdinalIgnoreCase);

            if (!above && !string.Equals(prop.Keep, "below", StringComparison.OrdinalIgnoreCase))
            {
                throw new ArgumentException($"{prop.Name}: Keep is \"above\" or \"below\" its Line.");
            }

            for (int x = 0; x < image.Width; x++)
            {
                int cut = (int)Math.Round(LineAt(prop.Line, x));

                for (int y = 0; y < image.Height; y++)
                {
                    if (above ? y >= cut : y < cut)
                    {
                        image[x, y] = new Rgba32(0, 0, 0, 0);
                    }
                }
            }
        }

        private static float LineAt(int[][] line, int x)
        {
            if (x <= line[0][0])
            {
                return line[0][1];
            }

            for (int i = 1; i < line.Length; i++)
            {
                if (x <= line[i][0])
                {
                    float t = (x - line[i - 1][0]) / (float)Math.Max(1, line[i][0] - line[i - 1][0]);
                    return line[i - 1][1] + (t * (line[i][1] - line[i - 1][1]));
                }
            }

            return line[line.Length - 1][1];
        }
    }

    /// <summary>A drawing laid over a pressed prop: a PNG beside the SVGs, placed by its top-left corner.</summary>
    public sealed class DrawingOverModel
    {
        /// <summary>The PNG, relative to the sheet's Source.</summary>
        public string Image { get; set; }

        public int X { get; set; }

        public int Y { get; set; }

        public bool FlipX { get; set; }
    }

    /// <summary>One prop: the SVG it is drawn from, and the press settings that print it.</summary>
    public sealed class PropModel
    {
        /// <summary>Base name of the SVG, of the PNG, and of the TextureName a level file uses.</summary>
        public string Name { get; set; }

        /// <summary>The SVG it is pressed from, when that is another prop's: Name if absent.</summary>
        public string From { get; set; }

        /// <summary>A part of the pressed picture to keep, [x, y, width, height]; absent keeps all of it.</summary>
        public int[] Crop { get; set; }

        /// <summary>A polyline, [[x, y], ...] in the pressed picture's pixels, that the picture is split along.</summary>
        public int[][] Line { get; set; }

        /// <summary>Which side of <see cref="Line"/> is kept: "above" or "below" (the line's own row goes below).</summary>
        public string Keep { get; set; }

        /// <summary>What it is, for whoever reads the sheet. Never used by the pipeline.</summary>
        public string Note { get; set; }

        /// <summary>Spot ink under the key. Never negro: a spot plate the colour of the key swallows every line inside it.</summary>
        public string Ink { get; set; } = "rojo";

        /// <summary>Ink the key plate is laid in. Negro for anything drawn; another ink for a mark that is a shape and has no line, such as a rain drop.</summary>
        public string Key { get; set; } = "negro";

        /// <summary>Paper behind it, or "none" for a cut-out prop, which is nearly always what is wanted.</summary>
        public string Paper { get; set; } = "none";

        /// <summary>Borders the spot plate floods in from, as a list. A tiling backdrop leaves out the ones it is cut off at.</summary>
        public string Flood { get; set; } = "all";

        /// <summary><see cref="Flood"/> as the flags the plate wants.</summary>
        [JsonIgnore]
        public Plates.Edges Borders
        {
            get
            {
                if (string.IsNullOrWhiteSpace(Flood) || Flood.Equals("all", StringComparison.OrdinalIgnoreCase))
                {
                    return Plates.Edges.All;
                }

                Plates.Edges edges = Plates.Edges.None;

                foreach (string name in Flood.Split(',', StringSplitOptions.RemoveEmptyEntries | StringSplitOptions.TrimEntries))
                {
                    if (!Enum.TryParse(name, true, out Plates.Edges one))
                    {
                        throw new ArgumentException($"Unknown border '{name}'. Known: left, right, top, bottom, all, none.");
                    }

                    edges |= one;
                }

                return edges;
            }
        }

        /// <summary>How far the spot plate sits out of register. Two pixels is the house misregistration.</summary>
        public int Offset { get; set; } = 2;

        /// <summary>Sideways misregistration on its own. A layer that tiles wants none: the unfilled column it leaves is a seam.</summary>
        public int? OffsetX { get; set; }

        /// <summary>Downward misregistration on its own.</summary>
        public int? OffsetY { get; set; }

        /// <summary>What the press actually slips the spot plate by.</summary>
        [JsonIgnore]
        public int SlipX { get { return OffsetX ?? Offset; } }

        /// <summary>What the press actually slips the spot plate by.</summary>
        [JsonIgnore]
        public int SlipY { get { return OffsetY ?? Offset; } }

        public float Grain { get; set; } = 0.10f;
        public int Seed { get; set; } = 7;

        /// <summary>Output size. Zero takes the SVG's own viewBox, which is the usual case.</summary>
        public int Width { get; set; }
        public int Height { get; set; }

        /// <summary>How far it is oversampled before being boxed down and thresholded back to a hard edge.</summary>
        public int Supersample { get; set; } = 4;

        /// <summary>Drawings laid over the pressed frame, before any Crop or Line. Usually none.</summary>
        public List<DrawingOverModel> Drawings { get; set; }
    }
}
