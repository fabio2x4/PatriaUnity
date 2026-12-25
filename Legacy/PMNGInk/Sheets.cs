using System;
using System.Collections.Generic;
using System.IO;
using System.Text.Json;
using System.Text.Json.Nodes;
using SixLabors.ImageSharp;
using SixLabors.ImageSharp.PixelFormats;

namespace PMNGInk
{
    /// <summary>One row of the sheet: one action, its own cell width, its own frame count.</summary>
    public sealed class SheetRow
    {
        public string Name { get; set; }
        public string State { get; set; }
        public int FrameWidth { get; set; }
        public bool Loop { get; set; }
        public List<Image<Rgba32>> Frames { get; set; } = new();
    }

    /// <summary>Frames into the grid the engine reads, and the level JSON kept truthful about it.</summary>
    public static class Sheets
    {
        /// <summary>Ragged rows: every action packed at its own cell width, which is what SpriteSheetState reads.</summary>
        public static Image<Rgba32> PackRows(IReadOnlyList<SheetRow> rows, int rowH)
        {
            if (rows.Count == 0)
            {
                throw new InvalidOperationException("No rows to pack.");
            }

            int width = 0;
            foreach (SheetRow r in rows)
            {
                width = Math.Max(width, r.FrameWidth * r.Frames.Count);
            }

            Image<Rgba32> sheet = new Image<Rgba32>(Math.Max(1, width), rowH * rows.Count);

            for (int r = 0; r < rows.Count; r++)
            {
                SheetRow row = rows[r];
                for (int i = 0; i < row.Frames.Count; i++)
                {
                    Blit(row.Frames[i], sheet, i * row.FrameWidth, r * rowH);
                }
            }

            return sheet;
        }

        /// <summary>Writes the SpriteSheetState table the sprite needs, so the sheet and the code cannot drift apart.</summary>
        public static string WriteAnimTable(IReadOnlyList<SheetRow> rows, int rowH, string sheetPath)
        {
            JsonArray arr = new JsonArray();
            foreach (SheetRow r in rows)
            {
                arr.Add(new JsonObject
                {
                    ["State"] = r.State,
                    ["FrameWidth"] = r.FrameWidth,
                    ["FrameLength"] = r.Frames.Count,
                    ["Loop"] = r.Loop,
                });
            }

            JsonObject doc = new JsonObject
            {
                ["Sheet"] = Path.GetFileNameWithoutExtension(sheetPath),
                ["FrameHeight"] = rowH,
                ["Rows"] = arr,
            };

            string path = Path.ChangeExtension(sheetPath, ".anim.json");
            File.WriteAllText(path, doc.ToJsonString(new JsonSerializerOptions { WriteIndented = true }));
            return path;
        }

        /// <summary>The same table as C#, for pasting over the hand-typed sheetStatesInfo list.</summary>
        public static string AsCSharp(IReadOnlyList<SheetRow> rows)
        {
            System.Text.StringBuilder sb = new System.Text.StringBuilder();
            sb.AppendLine("sheetStatesInfo = new List<SpriteSheetState>() {");

            for (int i = 0; i < rows.Count; i++)
            {
                SheetRow r = rows[i];
                string comma = i == rows.Count - 1 ? "" : ",";
                sb.AppendLine($"    new SpriteSheetState(){{ State = SpriteState.{r.State}, FrameWidth = {r.FrameWidth}, FrameLength = {r.Frames.Count}}}{comma} //row {i}, loop {r.Loop.ToString().ToLowerInvariant()}");
            }

            sb.AppendLine("};");
            return sb.ToString();
        }

        /// <summary>Lays frames left to right, top to bottom, centred horizontally and sitting on the cell floor.</summary>
        public static Image<Rgba32> Pack(IReadOnlyList<Image<Rgba32>> frames, int frameW, int frameH, int cols, out int rows)
        {
            if (frames.Count == 0)
            {
                throw new InvalidOperationException("No frames to pack.");
            }

            if (cols <= 0) cols = frames.Count;
            rows = (frames.Count + cols - 1) / cols;

            Image<Rgba32> sheet = new Image<Rgba32>(frameW * cols, frameH * rows);

            for (int i = 0; i < frames.Count; i++)
            {
                Image<Rgba32> f = frames[i];
                int cx = (i % cols) * frameW;
                int cy = (i / cols) * frameH;

                //--- Bottom-aligned: characters share a ground line whatever their height.
                int ox = cx + (frameW - f.Width) / 2;
                int oy = cy + (frameH - f.Height);

                Blit(f, sheet, ox, oy);
            }

            return sheet;
        }

        public static void Blit(Image<Rgba32> src, Image<Rgba32> dst, int ox, int oy)
        {
            for (int y = 0; y < src.Height; y++)
            {
                int ty = oy + y;
                if (ty < 0 || ty >= dst.Height) continue;

                for (int x = 0; x < src.Width; x++)
                {
                    int tx = ox + x;
                    if (tx < 0 || tx >= dst.Width) continue;

                    Rgba32 s = src[x, y];
                    if (s.A == 0) continue;

                    dst[tx, ty] = s.A == 255 ? s : Over(s, dst[tx, ty]);
                }
            }
        }

        /// <summary>Straight source-over composite.</summary>
        public static Rgba32 Over(Rgba32 s, Rgba32 d)
        {
            float sa = s.A / 255.0f;
            float da = d.A / 255.0f;
            float oa = sa + da * (1.0f - sa);

            if (oa <= 0.0f) return new Rgba32(0, 0, 0, 0);

            byte Ch(byte sc, byte dc) => (byte)((sc / 255.0f * sa + dc / 255.0f * da * (1.0f - sa)) / oa * 255.0f);

            return new Rgba32(Ch(s.R, d.R), Ch(s.G, d.G), Ch(s.B, d.B), (byte)(oa * 255.0f));
        }

        /// <summary>Writes SheetSize and FrameSize back into every matching WorldSprites entry, so the loader and the file cannot drift.</summary>
        public static int UpdateLevelJson(string jsonPath, string textureName, int cols, int rows, int frameW, int frameH)
        {
            JsonNode root = JsonNode.Parse(File.ReadAllText(jsonPath));
            JsonArray sprites = root?["WorldSprites"] as JsonArray;

            if (sprites == null)
            {
                throw new InvalidOperationException($"No WorldSprites array in {jsonPath}.");
            }

            int touched = 0;
            foreach (JsonNode entry in sprites)
            {
                if (entry is not JsonObject obj) continue;
                if (!string.Equals(obj["TextureName"]?.GetValue<string>(), textureName, StringComparison.OrdinalIgnoreCase)) continue;

                obj["SheetSize"] = new JsonArray(cols, rows);
                obj["FrameSize"] = new JsonArray(frameW, frameH);
                touched++;
            }

            if (touched > 0)
            {
                File.WriteAllText(jsonPath, root.ToJsonString(new JsonSerializerOptions { WriteIndented = true }));
            }

            return touched;
        }

        /// <summary>PNG files in name order; the filename is the frame order, so name them with zero padding.</summary>
        public static List<string> FrameFiles(string dir)
        {
            List<string> files = new List<string>(Directory.GetFiles(dir, "*.png"));
            files.Sort(StringComparer.OrdinalIgnoreCase);
            return files;
        }
    }
}
