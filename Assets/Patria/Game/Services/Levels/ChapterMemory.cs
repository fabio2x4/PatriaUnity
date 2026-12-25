using System.Collections.Generic;
using Microsoft.Xna.Framework;

namespace PMGuanabo2x4.Services.Levels
{
    /// <summary>
    /// What the chapter had become by the last checkpoint. Signals say what has happened; these say
    /// where things were left, which no signal can express. Identity is the level file's own order,
    /// so it survives a rebuild without anything needing an authored name.
    /// </summary>
    public sealed class ChapterMemory
    {
        /// <summary>Signals that had fired, re-seeded so a solved puzzle stays solved.</summary>
        public readonly List<string> Signals = new List<string>();

        /// <summary>Where a solid had been left, by its index in the level file's object list.</summary>
        public readonly Dictionary<int, Vector2> MovedSolids = new Dictionary<int, Vector2>();

        /// <summary>Solids that had left the world, by the same index. They are not rebuilt.</summary>
        public readonly HashSet<int> GoneSolids = new HashSet<int>();

        /// <summary>Triggers that had already spent their one shot, by index in the trigger list.</summary>
        public readonly HashSet<int> SpentTriggers = new HashSet<int>();

        /// <summary>Actors already killed, by the sheet and authored position they were spawned from.</summary>
        public readonly HashSet<string> DeadActors = new HashSet<string>();

        /// <summary>True once a checkpoint has been passed. Before that a restart is a fresh chapter.</summary>
        public bool Recorded;

        public void Clear()
        {
            Signals.Clear();
            MovedSolids.Clear();
            GoneSolids.Clear();
            SpentTriggers.Clear();
            DeadActors.Clear();
            Recorded = false;
        }
    }
}
