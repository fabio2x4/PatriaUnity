using System;
using Microsoft.Xna.Framework;

namespace PMGuanabo2x4.Services.Sheets
{
    /// <summary>
    /// The looks the three men are baked in, one set of sheets each: SS003MARTI is the man, SS003MARTI_SEPIA his sheet in a look. The levels and
    /// the code name only the man. Every look has the pen's cells, grips and colliders (tools/sprites/photo.py), so one never plays differently.
    /// </summary>
    public static class Looks
    {
        /// <summary>The original, drawn in pen (tools/sprites/marti.py): kept for a level or a mode of its own.</summary>
        public const string Ink = "INK";

        /// <summary>A dim brown photograph (Fabio's pick, 2026-12-24: G7).</summary>
        public const string Sepia = "SEPIA";

        /// <summary>A photograph with the pen's black heavy in the cloth (G8).</summary>
        public const string Etched = "ETCHED";

        public static readonly string[] All = { Sepia, Etched, Ink };

        /// <summary>What a chapter that names no Look is played in.</summary>
        public static string Everyday { get; set; } = Sepia;

        /// <summary>The look worn now: the only one in memory. Changed by Level.WearLook, or by a chapter as it opens.</summary>
        public static string Current { get; private set; } = Sepia;

        /// <summary>Wears that look from the next draw; null or one that does not exist is the everyday one.</summary>
        public static void Wear(string look)
        {
            Current = Find(look) ?? Find(Everyday) ?? Sepia;
        }

        public static string Find(string look)
        {
            return Array.Find(All, l => string.Equals(l, look, StringComparison.OrdinalIgnoreCase));
        }

        /// <summary>True for a man's picture, which has looks and no file under its bare name.</summary>
        public static bool Has(string name) => Dress(name) != name;

        /// <summary>A man's picture in the look worn now, else in pen, else its bare name: a picture that has no looks.</summary>
        public static string Dress(string name)
        {
            string dressed = name + "_" + Current;
            string pen = name + "_" + Ink;
            return ImageFolders.Has(@"Images\" + dressed) ? dressed : ImageFolders.Has(@"Images\" + pen) ? pen : name;
        }

        /// <summary>The ink a picture is multiplied by: the men's inks are for the pen, a photograph has its own colours.</summary>
        public static Color InkOf(string dressed, Color ink)
        {
            bool photograph = Current != Ink && dressed != null && dressed.EndsWith("_" + Current, StringComparison.Ordinal);
            return photograph && (ink == Inks.Player || ink == Inks.Leader) ? Color.White : ink;
        }
    }
}
