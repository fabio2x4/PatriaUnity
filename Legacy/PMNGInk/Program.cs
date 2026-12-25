using System;
using System.Collections.Generic;
using System.IO;
using System.Text.Json;
using SixLabors.ImageSharp;
using SixLabors.ImageSharp.PixelFormats;

namespace PMNGInk
{
    /// <summary>Command line for the silkscreen pipeline. Scans in, sprite sheets out.</summary>
    public static class Program
    {
        public static int Main(string[] args)
        {
            if (args.Length == 0 || args[0] is "-h" or "--help" or "help")
            {
                Usage();
                return 0;
            }

            try
            {
                Args a = new Args(args);
                switch (args[0].ToLowerInvariant())
                {
                    case "svg":    return Svg(a);
                    case "props":  return Props(a);
                    case "drawings": return Drawings(a);
                    case "ink":    return Ink(a);
                    case "plate":  return Plate(a);
                    case "press":  return Press(a);
                    case "swap":   return Swap(a);
                    case "trim":   return Trim(a);
                    case "pack":   return Pack(a);
                    case "bake":   return Bake(a);
                    case "newrig": return NewRig(a);
                    default:
                        Console.Error.WriteLine($"Unknown command '{args[0]}'.");
                        Usage();
                        return 2;
                }
            }
            catch (Exception ex)
            {
                Console.Error.WriteLine($"error: {ex.Message}");
                return 1;
            }
        }

        /// <summary>Redraws every prop on the sheet, or the one named, straight into Content.</summary>
        private static int Props(Args a)
        {
            string sheetPath = a.PositionalCount > 1 ? a.Positional(1, "prop sheet") : "art/props.json";
            Vector.PropSheet sheet = Vector.PropSheet.Load(sheetPath);

            int done = sheet.Press(sheetPath, a.Str("only", null), Console.WriteLine);
            Console.WriteLine($"pressed {done} prop(s) from {sheetPath}");
            return 0;
        }

        /// <summary>Cuts every scanned drawing on the sheet, or the one named, out of its paper and into Content.</summary>
        private static int Drawings(Args a)
        {
            string sheetPath = a.PositionalCount > 1 ? a.Positional(1, "drawing sheet") : "art/drawings.json";
            DrawingSheet sheet = DrawingSheet.Load(sheetPath);

            int done = sheet.Cut(sheetPath, a.Str("only", null), Console.WriteLine);
            Console.WriteLine($"cut {done} drawing(s) from {sheetPath}");
            return 0;
        }

        /// <summary>SVG to a key plate, for a prop that is shapes rather than a drawing.</summary>
        private static int Svg(Args a)
        {
            string inPath = a.Positional(1, "input svg");
            string outPath = a.Positional(2, "output key plate");

            (int w, int h) = a.Size("size", 0, 0);

            using Image<Rgba32> key = Vector.SvgPlate.Render(inPath, Palette.Get(a.Str("ink", "negro")), w, h, a.Int("supersample", 4));

            Save(key, outPath);
            Console.WriteLine($"key plate  {key.Width}x{key.Height}  {outPath}");
            return 0;
        }

        private static int Ink(Args a)
        {
            string inPath = a.Positional(1, "input scan");
            string outPath = a.Positional(2, "output key plate");

            using Image<Rgba32> scan = Image.Load<Rgba32>(inPath);
            using Image<Rgba32> key = Plates.Ink(scan, a.Float("threshold", 0.62f), a.Int("despeckle", 2));

            Save(key, outPath);
            Console.WriteLine($"key plate  {key.Width}x{key.Height}  {outPath}");
            return 0;
        }

        private static int Plate(Args a)
        {
            string inPath = a.Positional(1, "input key plate");
            string outPath = a.Positional(2, "output spot plate");

            using Image<Rgba32> key = Image.Load<Rgba32>(inPath);
            using Image<Rgba32> plate = Plates.Plate(key, Palette.Get(a.Str("ink", "rojo")));

            Save(plate, outPath);
            Console.WriteLine($"spot plate  {plate.Width}x{plate.Height}  {outPath}");
            return 0;
        }

        private static int Press(Args a)
        {
            string keyPath = a.Positional(1, "input key plate");
            string outPath = a.Positional(2, "output frame");

            using Image<Rgba32> key = Image.Load<Rgba32>(keyPath);

            //--- No spot plate given means derive one, which is the usual case.
            string platePath = a.Str("plate", null);
            Image<Rgba32> plate = platePath != null
                ? Image.Load<Rgba32>(platePath)
                : Plates.Plate(key, Palette.Get(a.Str("ink", "rojo")));

            string paper = a.Str("paper", "none");
            Rgba32? ground = string.Equals(paper, "none", StringComparison.OrdinalIgnoreCase) ? null : Palette.Get(paper);

            int offset = a.Int("offset", 2);
            using Image<Rgba32> pressed = Plates.Press(
                key, plate, ground,
                a.Int("offsetx", offset), a.Int("offsety", offset),
                a.Float("grain", 0.10f), a.Int("seed", 7));

            plate.Dispose();
            Save(pressed, outPath);
            Console.WriteLine($"pressed  {pressed.Width}x{pressed.Height}  {outPath}");
            return 0;
        }

        private static int Swap(Args a)
        {
            string inPath = a.Positional(1, "input image");
            string outPath = a.Positional(2, "output image");

            using Image<Rgba32> img = Image.Load<Rgba32>(inPath);
            Plates.Swap(img, Palette.Get(a.Require("from")), Palette.Get(a.Require("to")), a.Int("tolerance", 26));

            Save(img, outPath);
            Console.WriteLine($"swapped  {a.Str("from", "")} -> {a.Str("to", "")}  {outPath}");
            return 0;
        }

        /// <summary>Reports a texture's transparent margin, and crops it when an output is given.</summary>
        private static int Trim(Args a)
        {
            string inPath = a.Positional(1, "input image");
            int threshold = a.Int("alpha", 8);

            using Image<Rgba32> img = Image.Load<Rgba32>(inPath);
            (int left, int right, int top, int bottom) = Plates.Padding(img, threshold);

            Console.WriteLine($"{Path.GetFileName(inPath)}  {img.Width}x{img.Height}");
            Console.WriteLine($"  padding  left {left}  right {right}  top {top}  bottom {bottom}");
            Console.WriteLine($"  art      {img.Width - left - right}x{img.Height - top - bottom}");

            if (a.PositionalCount <= 2)
            {
                return 0;
            }

            string outPath = a.Positional(2, "output image");
            using Image<Rgba32> cut = Plates.Trim(img, threshold);
            Save(cut, outPath);

            Console.WriteLine($"  trimmed  {cut.Width}x{cut.Height}  {outPath}");
            return 0;
        }

        private static int Pack(Args a)
        {
            string dir = a.Positional(1, "frames directory");
            string outPath = a.Positional(2, "output sheet");

            List<string> files = Sheets.FrameFiles(dir);
            if (files.Count == 0)
            {
                throw new InvalidOperationException($"No .png frames in {dir}.");
            }

            List<Image<Rgba32>> frames = new List<Image<Rgba32>>();
            foreach (string f in files) frames.Add(Image.Load<Rgba32>(f));

            (int fw, int fh) = a.Size("frame", frames[0].Width, frames[0].Height);
            using Image<Rgba32> sheet = Sheets.Pack(frames, fw, fh, a.Int("cols", frames.Count), out int rows);
            foreach (Image<Rgba32> f in frames) f.Dispose();

            Save(sheet, outPath);
            Console.WriteLine($"sheet  {files.Count} frames  {a.Int("cols", files.Count)}x{rows} grid  {fw}x{fh} per frame  {outPath}");

            return WriteJson(a, fw, fh, a.Int("cols", files.Count), rows, outPath);
        }

        private static int Bake(Args a)
        {
            string dir = a.Positional(1, "rig directory");
            string outPath = a.Positional(2, "output sheet");

            string rigPath = Path.Combine(dir, "rig.json");
            RigDoc doc = RigDoc.Load(rigPath);

            int defW = doc.FrameSize != null && doc.FrameSize.Length > 0 ? doc.FrameSize[0] : 128;
            int defH = doc.FrameSize != null && doc.FrameSize.Length > 1 ? doc.FrameSize[1] : 128;
            (int workW, int rowH) = a.Size("frame", defW, defH);

            //--- Ragged by default: each action keeps its own cell width, the way the sprite reads it.
            bool uniform = a.Flag("uniform");
            List<SheetRow> rows = Rig.Bake(doc, dir, workW, rowH, uniform);

            using Image<Rgba32> sheet = Sheets.PackRows(rows, rowH);
            Save(sheet, outPath);

            int total = 0;
            foreach (SheetRow r in rows) total += r.Frames.Count;

            Console.WriteLine($"baked  {rows.Count} rows  {total} frames  {sheet.Width}x{sheet.Height}  {outPath}");
            foreach (SheetRow r in rows)
            {
                Console.WriteLine($"  row {rows.IndexOf(r),2}  {r.State,-14} {r.Frames.Count,2} frames  {r.FrameWidth,4}x{rowH}  {(r.Loop ? "loop" : "once")}");
            }

            string table = Sheets.WriteAnimTable(rows, rowH, outPath);
            Console.WriteLine($"table  {table}");

            if (a.Flag("csharp"))
            {
                Console.WriteLine();
                Console.WriteLine(Sheets.AsCSharp(rows));
            }

            foreach (SheetRow r in rows)
            {
                foreach (Image<Rgba32> f in r.Frames) f.Dispose();
            }

            //--- A ragged sheet has no single cell size, so the level JSON gets the widest row.
            int widest = 0, maxCols = 0;
            foreach (SheetRow r in rows)
            {
                widest = Math.Max(widest, r.FrameWidth);
                maxCols = Math.Max(maxCols, r.Frames.Count);
            }

            return WriteJson(a, widest, rowH, maxCols, rows.Count, outPath);
        }

        private static int NewRig(Args a)
        {
            string dir = a.Positional(1, "rig directory");
            (int fw, int fh) = a.Size("frame", 128, 128);

            RigDoc doc = Rig.Scaffold(dir, fw, fh);
            string path = Path.Combine(dir, "rig.json");

            if (File.Exists(path) && !a.Flag("force"))
            {
                throw new InvalidOperationException($"{path} already exists. Pass --force to overwrite it.");
            }

            File.WriteAllText(path, JsonSerializer.Serialize(doc, RigDoc.Json));
            Console.WriteLine($"scaffolded  {doc.Parts.Count} parts  {path}");
            return 0;
        }

        /// <summary>Keeps the level JSON in step with the sheet just written, so the two cannot drift.</summary>
        private static int WriteJson(Args a, int fw, int fh, int cols, int rows, string sheetPath)
        {
            string json = a.Str("json", null);
            if (json == null) return 0;

            string sprite = a.Str("sprite", Path.GetFileNameWithoutExtension(sheetPath));
            int touched = Sheets.UpdateLevelJson(json, sprite, cols, rows, fw, fh);

            Console.WriteLine(touched > 0
                ? $"json  updated {touched} entr{(touched == 1 ? "y" : "ies")} for '{sprite}' in {json}"
                : $"json  no WorldSprites entry named '{sprite}' in {json} - nothing written");

            return 0;
        }

        private static void Save(Image<Rgba32> img, string path)
        {
            string dir = Path.GetDirectoryName(Path.GetFullPath(path));
            if (!string.IsNullOrEmpty(dir)) Directory.CreateDirectory(dir);
            img.SaveAsPng(path);
        }

        private static void Usage()
        {
            Console.WriteLine(@"PMNGInk - silkscreen plate and sprite sheet pipeline

  svg    <in.svg> <key.png>      [--size WxH] [--ink negro] [--supersample 4]
  props  [sheet.json]            [--only NAME]   redraws every prop straight into Content
  drawings [sheet.json]          [--only NAME]   cuts every scanned drawing out of its paper into Content
  ink    <scan> <key.png>        [--threshold 0.62] [--despeckle 2]
  plate  <key.png> <spot.png>    [--ink rojo]
  press  <key.png> <frame.png>   [--ink rojo] [--plate spot.png] [--paper none|papel]
                                 [--offset 2] [--grain 0.10] [--seed 7]
  swap   <in.png> <out.png>      --from rojo --to turquesa [--tolerance 26]
  trim   <in.png> [out.png]        [--alpha 8]   reports padding; crops when out.png is given
  pack   <framesdir> <sheet.png> [--frame WxH] [--cols N] [--json level.json] [--sprite NAME]
  bake   <rigdir> <sheet.png>    [--frame WORKxROWH] [--uniform] [--csharp]
                                 [--json level.json] [--sprite NAME]
  newrig <rigdir>                [--frame WxH] [--force]

pack builds a uniform grid, for sprites that run on the base Sprite.Update.
bake builds ragged rows - one action per row at its own cell width - for sprites
driven by a SpriteSheetState table, and writes <sheet>.anim.json beside the sheet.
--frame on bake is the working canvas and the row height, not the cell size.

props is the one that is normally run: art/props.json names every flat prop, its SVG
and its ink, and rebuilds the lot into Content/images with nothing intermediate on disk.
The PNG is build output; the SVG and the sheet are the source, and both are text.

drawings is for pen drawings: art/drawings.json names each scan in art/drawings and how
it is cut out. The pen keeps its soft edge and is printed in one ink, the paper goes
transparent, stray marks away from the drawing are dropped, and each Body listed is
filled so the background does not show through a trunk or a fruit. ink is the hard
threshold for a key plate that will be pressed; drawings is for art used as it is.

svg rasterises the straight-line subset of SVG - rect, line, polygon, polyline and
path with M L H V Z. A curve command is refused rather than silently dropped. Use it
for props that are shapes; a drawn key plate still comes in through ink.

Inks: rojo turquesa ocre negro papel, or a literal #RRGGBB.");
        }
    }

    /// <summary>Minimal argument reader: positionals by index, everything else as --name value.</summary>
    internal sealed class Args
    {
        private readonly string[] raw;
        private readonly Dictionary<string, string> flags = new(StringComparer.OrdinalIgnoreCase);
        private readonly List<string> positionals = new();

        public Args(string[] args)
        {
            raw = args;

            for (int i = 0; i < args.Length; i++)
            {
                if (!args[i].StartsWith("--", StringComparison.Ordinal))
                {
                    positionals.Add(args[i]);
                    continue;
                }

                string name = args[i].Substring(2);
                bool hasValue = i + 1 < args.Length && !args[i + 1].StartsWith("--", StringComparison.Ordinal);
                flags[name] = hasValue ? args[++i] : "true";
            }
        }

        public string Positional(int index, string what)
        {
            if (index >= positionals.Count)
            {
                throw new ArgumentException($"Missing {what}.");
            }
            return positionals[index];
        }

        public int PositionalCount { get { return positionals.Count; } }

        public string Str(string name, string fallback) => flags.TryGetValue(name, out string v) ? v : fallback;

        public string Require(string name) => flags.TryGetValue(name, out string v) ? v : throw new ArgumentException($"Missing --{name}.");

        public bool Flag(string name) => flags.ContainsKey(name);

        public int Int(string name, int fallback) => flags.TryGetValue(name, out string v) && int.TryParse(v, out int n) ? n : fallback;

        public float Float(string name, float fallback) =>
            flags.TryGetValue(name, out string v) && float.TryParse(v, System.Globalization.NumberStyles.Float, System.Globalization.CultureInfo.InvariantCulture, out float n) ? n : fallback;

        /// <summary>Reads a --name WxH pair.</summary>
        public (int, int) Size(string name, int fw, int fh)
        {
            string v = Str(name, null);
            if (v == null) return (fw, fh);

            string[] parts = v.Split('x', 'X', ',');
            if (parts.Length != 2 || !int.TryParse(parts[0], out int w) || !int.TryParse(parts[1], out int h))
            {
                throw new ArgumentException($"--{name} wants WxH, got '{v}'.");
            }

            return (w, h);
        }
    }
}
