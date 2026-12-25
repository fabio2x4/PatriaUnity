namespace PMGuanabo2x4.Models
{
    /// <summary>What a chapter is, beyond its layout: the card it opens with, what follows it, and whether it fights.</summary>
    public class ChapterModel
    {
        /// <summary>Shown large on the card. Falls back to LevelName when absent.</summary>
        public string Place { get; set; }

        /// <summary>Shown above the place. Free text, because a chapter may be a day or a year.</summary>
        public string Date { get; set; }

        /// <summary>One line under the place. Never more; the player is trusted to read a room.</summary>
        public string Epigraph { get; set; }

        /// <summary>Palette name from the silkscreen ink set, used to tint the card.</summary>
        public string SignatureInk { get; set; }

        /// <summary>False for chapters carried by movement alone - the raft, the crowd.</summary>
        public bool CombatEnabled { get; set; } = true;

        /// <summary>Chapter that follows. Absent falls through to the next authored file.</summary>
        public GameLevel? Next { get; set; }

        /// <summary>True ends the game here, whatever files come after. Needed because an absent Next means "work it out".</summary>
        public bool IsFinal { get; set; }

        /// <summary>How hard it rains, 0 to 1. Zero, the default, is a dry chapter.</summary>
        public float Rain { get; set; }

        /// <summary>Mean seconds between lightning strikes. Zero, the default, is a storm without any.</summary>
        public float Lightning { get; set; }

        /// <summary>Sand and spray blown through the storm, 0 to 1. Zero, the default, is still air.</summary>
        public float Dust { get; set; }

        /// <summary>The wind's sound, 0 to 1: our own loop (Audio/Wind), gusting, louder higher up. Zero is none.</summary>
        public float Wind { get; set; }

        /// <summary>True holds the dust down until a reaction's Dust raises it: a storm that is one moment of the chapter.</summary>
        public bool DustWaits { get; set; }

        /// <summary>Shafts of light through the cloud as a halftone plate, 0 to 1 for how full the dots run. Zero has none.</summary>
        public float Light { get; set; }

        /// <summary>Items he is sure to have by this chapter, by Id: given on entry, so a chapter opened from the map has them.</summary>
        public System.Collections.Generic.List<string> Carries { get; set; }

        /// <summary>A scene in Content/Scenes played before the card when the chapter is entered from its start; never on a continue.</summary>
        public string Opening { get; set; }

        /// <summary>A scene in Content/Scenes played after the chapter's end, before what follows it: the poster after the last chapter.</summary>
        public string Closing { get; set; }

        /// <summary>The sheet the player is drawn from, on Martí's rig: SS004GOMEZ for Gómez's chapters. Absent is Martí.</summary>
        public string Player { get; set; }

        /// <summary>The look its men are drawn in (Services/Sheets/Looks.cs): INK for a chapter in the original pen. Absent is the everyday look.</summary>
        public string Look { get; set; }

        /// <summary>Seconds the opening card holds. Zero suppresses it.</summary>
        public float CardSeconds { get; set; } = 3.6f;
    }
}
