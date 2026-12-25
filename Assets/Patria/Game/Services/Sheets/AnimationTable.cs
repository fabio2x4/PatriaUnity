using System;
using System.Collections.Generic;
using System.IO;
using System.Text.Json;
using System.Text.Json.Serialization;
using PMGuanabo2x4.Sprites;

namespace PMGuanabo2x4.Services.Sheets
{
    /// <summary>The row table PMNGInk bakes beside a sheet, so retiming an animation costs no code.</summary>
    public sealed class AnimationTableModel
    {
        public string Sheet { get; set; }

        /// <summary>Row height in pixels. Every row of a sheet shares it; only the widths vary.</summary>
        public int FrameHeight { get; set; }

        /// <summary>Texture pixels per sheet pixel: every width, height and point in the table is in sheet pixels, and the PNG is this many times bigger.</summary>
        public int Density { get; set; } = 1;

        /// <summary>The page textures in order, the first being the sheet itself; absent, the sheet is one texture.</summary>
        public List<string> Pages { get; set; }

        /// <summary>Points the bake measured on the rig for the code, by name, in sheet pixels: Belt is where a hacho hangs.</summary>
        public Dictionary<string, float> Marks { get; set; }

        /// <summary>One entry per sheet row, in row order. The sprite indexes this by row, so the order is the sheet's.</summary>
        public List<SpriteSheetState> Rows { get; set; }
    }

    /// <summary>Reads a baked animation table, leaving the caller's hand-typed list in place when there is none.</summary>
    public static class AnimationTable
    {
        private static readonly JsonSerializerOptions Options = CreateOptions();

        /// <summary>Sheets running off a baked table.</summary>
        public static readonly SortedSet<string> Baked = new SortedSet<string>();

        /// <summary>Sheets still running off a list typed into the sprite class.</summary>
        public static readonly SortedSet<string> HandTyped = new SortedSet<string>();

        private static readonly Dictionary<string, int> Densities = new Dictionary<string, int>(StringComparer.OrdinalIgnoreCase);

        /// <summary>Texture pixels per sheet pixel for a loaded sheet; 1 for any sheet without a table.</summary>
        public static int DensityOf(string sheetName)
        {
            return sheetName != null && Densities.TryGetValue(sheetName, out int d) ? d : 1;
        }

        private static readonly Dictionary<string, List<string>> PageNames = new Dictionary<string, List<string>>(StringComparer.OrdinalIgnoreCase);

        private static readonly Dictionary<string, Dictionary<string, float>> MarkTables = new Dictionary<string, Dictionary<string, float>>(StringComparer.OrdinalIgnoreCase);

        /// <summary>A loaded sheet's mark by name, or the fallback when its table has none.</summary>
        public static float MarkOf(string sheetName, string mark, float fallback)
        {
            return sheetName != null && MarkTables.TryGetValue(sheetName, out var marks) && marks != null && marks.TryGetValue(mark, out float v) ? v : fallback;
        }

        /// <summary>A loaded sheet's page textures, the sheet's own name first; null for a sheet of one texture.</summary>
        public static List<string> PagesOf(string sheetName)
        {
            return sheetName != null && PageNames.TryGetValue(sheetName, out List<string> p) ? p : null;
        }

        /// <summary>Last read that failed for a reason other than the file being absent.</summary>
        public static string LastError { get; private set; }

        private static JsonSerializerOptions CreateOptions()
        {
            var options = new JsonSerializerOptions();
            options.Converters.Add(new JsonStringEnumConverter());
            return options;
        }

        /// <summary>Loads <sheet>.anim.json from the images folder. False means the caller keeps its own table.</summary>
        public static bool TryLoad(string sheetName, out List<SpriteSheetState> rows)
        {
            rows = null;

            if (string.IsNullOrWhiteSpace(sheetName))
            {
                return false;
            }

            string path = ContentPaths.Under("Images", sheetName + ".anim.json");

            if (!ContentPaths.Exists("Images", sheetName + ".anim.json"))
            {
                Record(sheetName, false);
                return false;
            }

            try
            {
                AnimationTableModel table = JsonSerializer.Deserialize<AnimationTableModel>(ContentPaths.ReadText("Images", sheetName + ".anim.json"), Options);

                if (table == null || table.Rows == null || table.Rows.Count == 0)
                {
                    LastError = sheetName + ".anim.json has no rows";
                    Record(sheetName, false);
                    return false;
                }

                rows = table.Rows;
                Densities[sheetName] = Math.Max(1, table.Density);
                PageNames[sheetName] = table.Pages != null && table.Pages.Count > 1 ? table.Pages : null;
                MarkTables[sheetName] = table.Marks;
                Record(sheetName, true);
                ClearErrorFile(path);
                return true;
            }
            catch (JsonException e)
            {
                //--- A broken table must not take the game down; the hand-typed list still works.
                LastError = sheetName + ".anim.json: " + e.Message;
                WriteErrorFile(path, e.Message);
                Record(sheetName, false);
                return false;
            }
        }

        /// <summary>
        /// Checks a table covers every state the sprite can actually enter. A missing row is not an
        /// error the game can see: playback keeps whatever was showing, so the wrong animation runs
        /// and nothing says why. Problems land in <sheet>.anim.warnings and on the Q console.
        /// </summary>
        public static void CheckCoverage(string sheetName, List<SpriteSheetState> rows, SpriteState[] required)
        {
            if (string.IsNullOrWhiteSpace(sheetName) || rows == null || required == null)
            {
                return;
            }

            var missing = new List<string>();

            for (int i = 0; i < required.Length; i++)
            {
                bool found = false;

                for (int r = 0; r < rows.Count && !found; r++)
                {
                    found = rows[r].State == required[i];
                }

                if (!found)
                {
                    missing.Add(required[i].ToString());
                }
            }

            string path = ContentPaths.Under("Images", sheetName + ".anim.warnings");

            if (missing.Count == 0)
            {
                Problems.Remove(sheetName);
                ClearFile(path);
                return;
            }

            Problems[sheetName] = string.Join(", ", missing);
            WriteFile(path, sheetName + " has no row for: " + string.Join(", ", missing));
        }

        /// <summary>Sheets missing rows a sprite can ask for, by sheet name, for the debug console.</summary>
        public static readonly SortedDictionary<string, string> Problems = new SortedDictionary<string, string>();

        /// <summary>Leaves the reason beside the file, as the level loader does, since there is no console to print to.</summary>
        private static void WriteErrorFile(string path, string message)
        {
            WriteFile(path + ".error", message);
        }

        private static void ClearErrorFile(string path)
        {
            ClearFile(path + ".error");
        }

        private static void WriteFile(string path, string message)
        {
            if (ContentPaths.Packed)
            {
                return;
            }

            try
            {
                //--- Only when the message changes. The stamp alone used to rewrite this file on every
                //--- boot, so a generated diagnostic turned up as a modification in every single diff.
                if (File.Exists(path))
                {
                    string existing = File.ReadAllText(path);
                    int firstBreak = existing.IndexOf('\n');

                    if (firstBreak >= 0 && existing.Substring(firstBreak + 1).TrimEnd() == message.TrimEnd())
                    {
                        return;
                    }
                }

                File.WriteAllText(path, DateTime.Now.ToString("s") + Environment.NewLine + message);
            }
            catch
            {
                // Reporting must never take the game down.
            }
        }

        private static void ClearFile(string path)
        {
            if (ContentPaths.Packed)
            {
                return;
            }

            try
            {
                if (File.Exists(path))
                {
                    File.Delete(path);
                }
            }
            catch
            {
                // Reporting must never take the game down.
            }
        }

        private static void Record(string sheetName, bool baked)
        {
            if (baked)
            {
                HandTyped.Remove(sheetName);
                Baked.Add(sheetName);
            }
            else
            {
                Baked.Remove(sheetName);
                HandTyped.Add(sheetName);
            }
        }
    }
}
