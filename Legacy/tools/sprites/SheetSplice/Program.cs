using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text.Json.Nodes;

namespace SheetSplice
{
    /// <summary>Command line for splicing hand-built rows into a sprite sheet.</summary>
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
                switch (args[0].ToLowerInvariant())
                {
                    case "check": return Check(Arg(args, 1, "sheet png"));
                    case "build": return Build(Arg(args, 1, "source sheet png"), Arg(args, 2, "output png"));
                    case "strain": return Strain(Arg(args, 1, "sheet png with rows 14 to 17"), Arg(args, 2, "output png"));
                    case "swim": return Swim(Arg(args, 1, "sheet png with row 18"), Arg(args, 2, "output png"));
                    case "crouch": return Crouch(Arg(args, 1, "sheet png with row 19"), Arg(args, 2, "output png"));
                    case "lie": return Lie(Arg(args, 1, "sheet png with row 20"), Arg(args, 2, "output png"));
                    case "verbs": return Verbs(Arg(args, 1, "sheet png with rows 20 and 21"), Arg(args, 2, "output png"), Arg(args, 3, "MK3Falling.png"));
                    case "hold": return Hold(Arg(args, 1, "sheet png with rows 1 to 23"), Arg(args, 2, "output png"), Arg(args, 3, "SS001SZ.anim.json"));
                    case "slide": return Slide(Arg(args, 1, "sheet png with rows 1 to 31"), Arg(args, 2, "output png"), Arg(args, 3, "SS001SZ.anim.json"));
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

        /// <summary>Re-saves a sheet in memory and compares bytes. A sheet that passes can be spliced without its storage changing.</summary>
        private static int Check(string path)
        {
            PngFile png = PngFile.Load(path);
            byte[] original = File.ReadAllBytes(path);
            byte[] again = png.Encode();
            bool same = original.AsSpan().SequenceEqual(again);
            Console.WriteLine($"{path}: {png.Width}x{png.Height}, re-encode {(same ? "is byte-identical" : "DIFFERS")}");
            return same ? 0 : 1;
        }

        /// <summary>Rows that move down to make room for rows 15 to 17: the loose frames under row 14.</summary>
        private const int LooseFramesTop = 2250;

        /// <summary>
        /// Builds SS001SZ rows 14 to 17 into a copy of the original sheet. The loose frames under row
        /// 14 move down three rows, untouched, and the sheet grows to hold them.
        /// </summary>
        private static int Build(string src, string dst)
        {
            PngFile original = PngFile.Load(src);
            PngFile png = PngFile.Load(src);

            PushRow.Splice(png);
            png.InsertRows(LooseFramesTop, 3 * ClimbLedgeRow.FrameHeight);
            ClimbLedgeRow.Splice(png, original);
            ProfileRopeRows.Splice(png, original);

            png.Save(dst);
            Console.WriteLine($"wrote {dst}: {png.Width}x{png.Height}");
            Console.WriteLine($"  row {PushRow.Row + 1} Push        {PushRow.CellWidth}px cells");
            Console.WriteLine($"  row {ClimbLedgeRow.Row + 1} ClimbLedge  {ClimbLedgeRow.CellWidth}px cells, ledge corner x {ClimbLedgeRow.LedgeX}, y per frame: {string.Join(", ", ClimbLedgeRow.LedgeY)}");
            Console.WriteLine($"  row {ProfileRopeRows.RopeRow + 1} ClimbRope   {ProfileRopeRows.RopeWidth}px cells, rope at x {ProfileRopeRows.RopeX}");
            Console.WriteLine($"  row {ProfileRopeRows.SwingRow + 1} SwingRope   {ProfileRopeRows.SwingWidth}px cells, grip at ({ProfileRopeRows.GripX}, {ProfileRopeRows.GripY}), rope angle per frame: {string.Join(", ", ProfileRopeRows.SwingDegrees)}");
            return 0;
        }

        /// <summary>Adds row 18, Strain, to a sheet that already has rows 14 to 17, and refuses to save if any old pixel was lost.</summary>
        private static int Strain(string src, string dst)
        {
            PngFile before = PngFile.Load(src);
            PngFile png = PngFile.Load(src);

            StrainRow.Splice(png);

            if (!StrainRow.KeptEverything(before, png))
            {
                Console.Error.WriteLine("error: an existing pixel changed; nothing written");
                return 1;
            }

            png.Save(dst);

            //--- Read back from disk, so what is checked is the file and not the copy in memory.
            bool same = StrainRow.KeptEverything(before, PngFile.Load(dst));
            Console.WriteLine($"wrote {dst}: {png.Width}x{png.Height}");
            Console.WriteLine($"  row {StrainRow.Row + 1} Strain      {StrainRow.CellWidth}px cells, {StrainRow.FrameCount} frames");
            Console.WriteLine($"  old pixels {(same ? "all kept, the loose frames 160px lower" : "CHANGED")}");
            return same ? 0 : 1;
        }

        /// <summary>Replaces row 19 with Swim, and refuses to save if any pixel outside that strip changed.</summary>
        private static int Swim(string src, string dst)
        {
            PngFile before = PngFile.Load(src);
            PngFile png = PngFile.Load(src);

            SwimRow.Splice(png);

            if (!SwimRow.KeptEverything(before, png))
            {
                Console.Error.WriteLine("error: a pixel outside row 19 changed; nothing written");
                return 1;
            }

            png.Save(dst);

            bool same = SwimRow.KeptEverything(before, PngFile.Load(dst));
            Console.WriteLine($"wrote {dst}: {png.Width}x{png.Height}");
            Console.WriteLine($"  row {SwimRow.Row + 1} Swim        {SwimRow.CellWidth}px cells, {SwimRow.FrameCount} frames");
            Console.WriteLine($"  pixels outside y {SwimRow.ClearTop}-{SwimRow.ClearBottom - 1} {(same ? "all kept" : "CHANGED")}");
            return same ? 0 : 1;
        }

        /// <summary>Adds row 20, Crouch, under Swim, and refuses to save if any old pixel was lost.</summary>
        private static int Crouch(string src, string dst)
        {
            PngFile before = PngFile.Load(src);
            PngFile png = PngFile.Load(src);

            CrouchRow.Splice(png);

            if (!CrouchRow.KeptEverything(before, png))
            {
                Console.Error.WriteLine("error: an existing pixel changed; nothing written");
                return 1;
            }

            png.Save(dst);

            bool same = CrouchRow.KeptEverything(before, PngFile.Load(dst));
            Console.WriteLine($"wrote {dst}: {png.Width}x{png.Height}");
            Console.WriteLine($"  row {CrouchRow.Row + 1} Crouch      {CrouchRow.CellWidth}px cells, {CrouchRow.FrameCount} frames");
            Console.WriteLine($"  old pixels {(same ? "all kept, the loose frames 160px lower" : "CHANGED")}");
            return same ? 0 : 1;
        }

        /// <summary>Adds row 21, LieDown, under Crouch, and refuses to save if any old pixel was lost.</summary>
        private static int Lie(string src, string dst)
        {
            PngFile before = PngFile.Load(src);
            PngFile png = PngFile.Load(src);

            LieRow.Splice(png);

            if (!LieRow.KeptEverything(before, png))
            {
                Console.Error.WriteLine("error: an existing pixel changed; nothing written");
                return 1;
            }

            png.Save(dst);

            bool same = LieRow.KeptEverything(before, PngFile.Load(dst));
            Console.WriteLine($"wrote {dst}: {png.Width}x{png.Height}");
            Console.WriteLine($"  row {LieRow.Row + 1} LieDown     {LieRow.CellWidth}px cells, {LieRow.FrameCount} frames");
            Console.WriteLine($"  old pixels {(same ? "all kept, the loose frames 160px lower" : "CHANGED")}");
            return same ? 0 : 1;
        }

        /// <summary>Redraws rows 20 and 21 longer and adds 22, Crawl, and 23, Throw; refuses to save if any other pixel was lost.</summary>
        private static int Verbs(string src, string dst, string falling)
        {
            PngFile before = PngFile.Load(src);
            PngFile png = PngFile.Load(src);

            VerbRows.Splice(png, PngFile.Load(falling));

            if (!VerbRows.KeptEverything(before, png))
            {
                Console.Error.WriteLine("error: a pixel outside rows 20 and 21 changed; nothing written");
                return 1;
            }

            png.Save(dst);

            bool same = VerbRows.KeptEverything(before, PngFile.Load(dst));
            Console.WriteLine($"wrote {dst}: {png.Width}x{png.Height}");
            Console.WriteLine($"  row {VerbRows.CrouchRow + 1} Crouch      {VerbRows.CrouchCell}px cells, {VerbRows.CrouchFrames} frames");
            Console.WriteLine($"  row {VerbRows.LieRow + 1} LieDown     {VerbRows.LieCell}px cells, {VerbRows.LieFrames} frames");
            Console.WriteLine($"  row {VerbRows.CrawlRow + 1} Crawl       {VerbRows.CrawlCell}px cells, {VerbRows.CrawlFrames} frames");
            Console.WriteLine($"  row {VerbRows.ThrowRow + 1} Throw       {VerbRows.ThrowCell}px cells, {VerbRows.ThrowFrames} frames");
            Console.WriteLine($"  other pixels {(same ? "all kept, the loose frames 320px lower" : "CHANGED")}");
            return same ? 0 : 1;
        }

        /// <summary>Adds rows 24 to 31, the carries, and their hand cells, and writes the hand points into the table; refuses to save if any old pixel was lost.</summary>
        private static int Hold(string src, string dst, string table)
        {
            PngFile before = PngFile.Load(src);
            PngFile png = PngFile.Load(src);

            HoldRows.Splice(png);

            if (!HoldRows.KeptEverything(before, png))
            {
                Console.Error.WriteLine("error: an existing pixel changed; nothing written");
                return 1;
            }

            png.Save(dst);
            WriteTable(table);

            bool same = HoldRows.KeptEverything(before, PngFile.Load(dst));
            Console.WriteLine($"wrote {dst}: {png.Width}x{png.Height}");
            foreach (HoldRows.Row row in HoldRows.Rows)
            {
                Console.WriteLine($"  row {row.SheetRow + 1} {row.State,-6} {row.Carry ?? "plain",-5} hand cells {row.OverSize}px at y {row.OverY}");
            }
            Console.WriteLine($"  old pixels {(same ? $"all kept, the loose frames {HoldRows.Inserted}px lower" : "CHANGED")}");
            return same ? 0 : 1;
        }

        /// <summary>Adds row 32, Slide, moves the hand strips down a row in the sheet and the table, and cuts off the unused loose frames under them.</summary>
        private static int Slide(string src, string dst, string table)
        {
            PngFile before = PngFile.Load(src);
            PngFile png = PngFile.Load(src);

            SlideRow.Splice(png);

            if (!SlideRow.KeptEverything(before, png))
            {
                Console.Error.WriteLine("error: a row or a hand strip changed; nothing written");
                return 1;
            }

            png.Save(dst);

            //--- The table: every hand strip a row lower, and the new row after the 31.
            string text = File.ReadAllText(table);
            string newline = text.Contains("\r\n") ? "\r\n" : "\n";
            JsonNode root = JsonNode.Parse(text);
            List<string> lines = new List<string>();
            foreach (JsonNode node in root["Rows"].AsArray())
            {
                JsonObject o = node.AsObject();
                int[][] grip = o["Grip"] == null ? null : o["Grip"].AsArray().Select(g => new[] { g[0].GetValue<int>(), g[1].GetValue<int>() }).ToArray();
                int[] over = o["Over"] == null ? null : new[] { o["Over"][0].GetValue<int>() + SlideRow.FrameHeight, o["Over"][1].GetValue<int>() };
                lines.Add(RowLine(o["State"].GetValue<string>(), o["Carry"]?.GetValue<string>(), o["FrameWidth"].GetValue<int>(), o["FrameLength"].GetValue<int>(), o["Loop"].GetValue<bool>(), grip, over));
            }

            if (lines.Count != SlideRow.Row)
            {
                Console.Error.WriteLine($"error: the table has {lines.Count} rows, not {SlideRow.Row}; the sheet is written, the table is not");
                return 1;
            }

            lines.Add(RowLine("Slide", null, SlideRow.Cell, SlideRow.Frames, true, null, null));
            File.WriteAllText(table, "{" + newline
                + $"  \"Sheet\": \"{root["Sheet"].GetValue<string>()}\"," + newline
                + $"  \"FrameHeight\": {root["FrameHeight"].GetValue<int>()}," + newline
                + "  \"Rows\": [" + newline
                + string.Join("," + newline, lines) + newline
                + "  ]" + newline
                + "}" + newline);

            bool same = SlideRow.KeptEverything(before, PngFile.Load(dst));
            Console.WriteLine($"wrote {dst}: {png.Width}x{png.Height} (was {before.Height})");
            Console.WriteLine($"  row {SlideRow.Row + 1} Slide       {SlideRow.Cell}px cells, {SlideRow.Frames} frames, hip at x {SlideRow.HipX}");
            Console.WriteLine($"  old pixels {(same ? "all kept, the hand strips 160px lower, the loose frames cut off" : "CHANGED")}");
            return same ? 0 : 1;
        }

        private static string RowLine(string state, string carry, int width, int length, bool loop, int[][] grip, int[] over)
        {
            string line = $"    {{ \"State\": \"{state}\", " + (carry == null ? "" : $"\"Carry\": \"{carry}\", ")
                + $"\"FrameWidth\": {width}, \"FrameLength\": {length}, \"Loop\": {(loop ? "true" : "false")}";

            if (grip != null)
            {
                line += ", \"Grip\": [" + string.Join(", ", Array.ConvertAll(grip, g => $"[{g[0]}, {g[1]}]")) + "]";
            }

            if (over != null)
            {
                line += $", \"Over\": [{over[0]}, {over[1]}]";
            }

            return line + " }";
        }

        /// <summary>The table's first 23 rows as they stand, the four plain ones given their hand points, and the carry rows after them.</summary>
        private static void WriteTable(string path)
        {
            string text = File.ReadAllText(path);
            string newline = text.Contains("\r\n") ? "\r\n" : "\n";
            JsonNode root = JsonNode.Parse(text);
            JsonArray rows = root["Rows"].AsArray();
            List<string> lines = new List<string>();

            for (int i = 0; i < HoldRows.FirstRow; i++)
            {
                JsonObject o = rows[i].AsObject();
                HoldRows.Row hand = HoldRows.Rows.Find(r => r.Carry == null && r.SheetRow == i);
                lines.Add(Line(o["State"].GetValue<string>(), null, o["FrameWidth"].GetValue<int>(), o["FrameLength"].GetValue<int>(), o["Loop"].GetValue<bool>(), hand));
            }

            foreach (HoldRows.Row row in HoldRows.Rows)
            {
                if (row.Carry != null)
                {
                    lines.Add(Line(row.State, row.Carry, row.Cell, row.Length, true, row));
                }
            }

            string body = "{" + newline
                + $"  \"Sheet\": \"{root["Sheet"].GetValue<string>()}\"," + newline
                + $"  \"FrameHeight\": {root["FrameHeight"].GetValue<int>()}," + newline
                + "  \"Rows\": [" + newline
                + string.Join("," + newline, lines) + newline
                + "  ]" + newline
                + "}" + newline;
            File.WriteAllText(path, body);
        }

        private static string Line(string state, string carry, int width, int length, bool loop, HoldRows.Row hand)
        {
            string line = $"    {{ \"State\": \"{state}\", " + (carry == null ? "" : $"\"Carry\": \"{carry}\", ")
                + $"\"FrameWidth\": {width}, \"FrameLength\": {length}, \"Loop\": {(loop ? "true" : "false")}";

            if (hand != null)
            {
                line += ", \"Grip\": [" + string.Join(", ", Array.ConvertAll(hand.Grip, g => $"[{g[0]}, {g[1]}]")) + $"], \"Over\": [{hand.OverY}, {hand.OverSize}]";
            }

            return line + " }";
        }

        private static string Arg(string[] args, int i, string what)
        {
            if (args.Length <= i)
            {
                throw new ArgumentException($"missing {what}");
            }
            return args[i];
        }

        private static void Usage()
        {
            Console.WriteLine("SheetSplice check <sheet.png>");
            Console.WriteLine("    Confirms the sheet re-saves byte for byte (8-bit RGBA, stored deflate).");
            Console.WriteLine("SheetSplice build <SS001SZ.png> <out.png>");
            Console.WriteLine("    Builds rows 14 to 17 (Push, ClimbLedge, ClimbRope, SwingRope) from the original sheet.");
            Console.WriteLine("    The loose frames under row 14 move down 480px; every other pixel is copied untouched.");
            Console.WriteLine("SheetSplice strain <SS001SZ.png> <out.png>");
            Console.WriteLine("    Adds row 18 (Strain) to the sheet build leaves. The loose frames move down 160px, and the");
            Console.WriteLine("    file is only written if every old pixel is still there.");
            Console.WriteLine("SheetSplice swim <SS001SZ.png> <out.png>");
            Console.WriteLine("    Replaces row 19's four loose frames with Swim, six 158px cells. Written only if nothing");
            Console.WriteLine("    outside y 2880-3053 changed.");
            Console.WriteLine("SheetSplice crouch <SS001SZ.png> <out.png>");
            Console.WriteLine("    Adds row 20 (Crouch) under Swim from the loose figure going down on all fours. The loose");
            Console.WriteLine("    frames move down 160px, and the file is only written if every old pixel is still there.");
            Console.WriteLine("SheetSplice lie <SS001SZ.png> <out.png>");
            Console.WriteLine("    Adds row 21 (LieDown) under Crouch: a knee, the hands, and Walk frame 7 turned onto its back.");
            Console.WriteLine("SheetSplice verbs <SS001SZ.png> <out.png> <tools/sprites/sources/MK3Falling.png>");
            Console.WriteLine("    Redraws rows 20 (Crouch, 7 frames) and 21 (LieDown, 7) and adds 22 (Crawl, 8) and 23 (Throw, 8).");
            Console.WriteLine("    The loose frames move down 320px; written only if every other pixel is still there.");
            Console.WriteLine("SheetSplice hold <SS001SZ.png> <out.png> <SS001SZ.anim.json>");
            Console.WriteLine("    Adds rows 24 to 31: Stand, Walk, Run and Jump holding a thing High, then in his Arms, and under");
            Console.WriteLine("    them strips of hand cells the game draws over what he holds. Writes each frame's hand point and");
            Console.WriteLine("    the new rows into the table. Written only if every old pixel is still there.");
            Console.WriteLine("SheetSplice slide <SS001SZ.png> <out.png> <SS001SZ.anim.json>");
            Console.WriteLine("    Adds row 32 (Slide, seated feet first down a chute), moves the hand strips a row down in the sheet and");
            Console.WriteLine("    the table, and cuts off the loose frames under them (kept in tools/sprites/sources/SS001SZLoose.png).");
        }
    }
}
