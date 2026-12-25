using System;
using System.Collections.Generic;
using System.IO;
using System.Text.Json;
using System.Text.Json.Serialization;
using Microsoft.Xna.Framework;
using PMGuanabo2x4.Services.Levels;

namespace PMGuanabo2x4.Services
{
    /// <summary>Where the player is in the game, kept between sessions: the chapter, the checkpoint, and what that chapter had become by it.</summary>
    public sealed class SaveGame
    {
        public int Version { get; set; } = SaveStore.Renumbered;

        /// <summary>The chapter to continue in.</summary>
        public GameLevel Chapter { get; set; }

        /// <summary>Where he comes back: the chapter's start, or the last checkpoint taken.</summary>
        public Vector2 Respawn { get; set; }

        /// <summary>The next checkpoint still to be passed, by its index in the level file.</summary>
        public int NextCheckpoint { get; set; }

        /// <summary>The chapter's memory at that checkpoint; the same fields a death restores.</summary>
        public bool Recorded { get; set; }
        public List<string> Signals { get; set; } = new List<string>();
        public Dictionary<int, Vector2> MovedSolids { get; set; } = new Dictionary<int, Vector2>();
        public List<int> GoneSolids { get; set; } = new List<int>();
        public List<int> SpentTriggers { get; set; } = new List<int>();
        public List<string> DeadActors { get; set; } = new List<string>();

        /// <summary>Signals one chapter told the next, which a new game forgets and a continue must not.</summary>
        public List<string> RememberedSignals { get; set; } = new List<string>();

        /// <summary>The jolongo and the pages found, as the run had them. Absent in a version 1 save, which reads as empty.</summary>
        public List<string> Items { get; set; } = new List<string>();
        public List<string> Pages { get; set; } = new List<string>();

        /// <summary>How many of each spent thing he had. Absent in an older save, which reads as none.</summary>
        public Dictionary<string, int> Counts { get; set; } = new Dictionary<string, int>();

        /// <summary>The jolongo's log and the prompt verbs learnt. Absent in an older save, which reads as empty.</summary>
        public List<LogEntry> Log { get; set; } = new List<LogEntry>();
        public Dictionary<string, int> Verbs { get; set; } = new Dictionary<string, int>();

        /// <summary>The stones, leaves and things gathered, counted under the bottle. Absent in an older save, which reads as none.</summary>
        public Dictionary<string, int> Gathered { get; set; } = new Dictionary<string, int>();

        /// <summary>Every chapter ever opened and ever finished, kept across new games, for the map.</summary>
        public List<GameLevel> Reached { get; set; } = new List<GameLevel>();
        public List<GameLevel> Finished { get; set; } = new List<GameLevel>();

        /// <summary>Chapters finished in a play that went on to the end of the game: their cards carry the flag's star, through every new game after.</summary>
        public List<GameLevel> Beaten { get; set; } = new List<GameLevel>();

        /// <summary>True once the last chapter is played out: the map keeps what was reached, but there is nothing to continue.</summary>
        public bool Ended { get; set; }

        /// <summary>True when Continue has somewhere to go: the game is not over, the chapter is a story one and its file still exists.</summary>
        [JsonIgnore]
        public bool CanContinue
        {
            get { return !Ended && !Chapter.IsTest() && LevelSerializer.Exists(Chapter); }
        }

        /// <summary>Copies a chapter's memory in, so the save says exactly what a death would restore.</summary>
        public void Remember(ChapterMemory memory)
        {
            Recorded = memory.Recorded;
            Signals = new List<string>(memory.Signals);
            MovedSolids = new Dictionary<int, Vector2>(memory.MovedSolids);
            GoneSolids = new List<int>(memory.GoneSolids);
            SpentTriggers = new List<int>(memory.SpentTriggers);
            DeadActors = new List<string>(memory.DeadActors);
        }

        /// <summary>Puts the saved memory back into a chapter's, as the last checkpoint left it.</summary>
        public void Restore(ChapterMemory memory)
        {
            memory.Clear();
            memory.Recorded = Recorded;
            memory.Signals.AddRange(Signals);

            foreach (KeyValuePair<int, Vector2> moved in MovedSolids)
            {
                memory.MovedSolids[moved.Key] = moved.Value;
            }

            memory.GoneSolids.UnionWith(GoneSolids);
            memory.SpentTriggers.UnionWith(SpentTriggers);
            memory.DeadActors.UnionWith(DeadActors);
        }
    }

    /// <summary>Reads and writes the save file. Off for headless runs unless one names a file, so a test never touches the player's game.</summary>
    public static class SaveStore
    {
        private static readonly JsonSerializerOptions Options = CreateOptions();

        /// <summary>The save file; under the user's local application data unless --save names another.</summary>
        public static string Path { get; set; } = System.IO.Path.Combine(
            Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "Patria", "save.json");

        /// <summary>False for a --level run that did not ask for a save file.</summary>
        public static bool Enabled { get; set; } = true;

        private static JsonSerializerOptions CreateOptions()
        {
            var options = new JsonSerializerOptions { WriteIndented = true };
            options.Converters.Add(new Vector2Converter());
            options.Converters.Add(new JsonStringEnumConverter());
            return options;
        }

        /// <summary>The save, or null when there is none or it cannot be read. A broken one is set aside rather than lost.</summary>
        public static SaveGame Load()
        {
            if (!Enabled || !File.Exists(Path))
            {
                return null;
            }

            try
            {
                SaveGame save = JsonSerializer.Deserialize<SaveGame>(File.ReadAllText(Path), Options);

                if (save != null && save.Version < Renumbered)
                {
                    throw new InvalidDataException("version " + save.Version + " names the chapters as they were before the renumbering");
                }

                return save;
            }
            catch (Exception e)
            {
                Game2x4.Trace?.WriteLine("    save unreadable, set aside: " + e.Message);
                TrySetAside();
                return null;
            }
        }

        /// <summary>Version 4 renumbered the chapters to fourteen (2026-12-04, Arroyo Hondo into L7, Hato del Medio into L10); an older save is set aside, not read.</summary>
        public const int Renumbered = 4;

        /// <summary>Writes the save through a temporary file, so a crash mid-write leaves the old one whole.</summary>
        public static void Write(SaveGame save)
        {
            if (!Enabled || save == null)
            {
                return;
            }

            try
            {
                Directory.CreateDirectory(System.IO.Path.GetDirectoryName(Path));
                string temporary = Path + ".tmp";
                File.WriteAllText(temporary, JsonSerializer.Serialize(save, Options));
                File.Move(temporary, Path, true);
                Game2x4.Trace?.WriteLine("    saved " + save.Chapter + " at " + (int)save.Respawn.X + "," + (int)save.Respawn.Y + ", next checkpoint " + save.NextCheckpoint);
            }
            catch (Exception e)
            {
                Game2x4.SecondaryConsole = "Save failed: " + e.Message;
                Game2x4.Trace?.WriteLine("    save failed: " + e.Message);
            }
        }

        private static void TrySetAside()
        {
            try
            {
                File.Move(Path, Path + ".bad", true);
            }
            catch (Exception)
            {
            }
        }
    }
}
