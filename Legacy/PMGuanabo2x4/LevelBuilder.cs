using Microsoft.Xna.Framework;
using PMGuanabo2x4.Models;
using PMGuanabo2x4.Services.Levels;

namespace PMGuanabo2x4
{
    /// <summary>
    /// Builds a level from its JSON file. Layout used to live here as ~1000 lines of object
    /// literal for L1, L2 and L3; those now live in Content/Levels and are the only source.
    /// </summary>
    public class LevelBuilder
    {
        /// <summary>
        /// Last error from reading a level file, surfaced on the debug console.
        /// </summary>
        public static string LastFileError { get; private set; }

        /// <summary>The chapter most recently loaded, for the debug console.</summary>
        public static GameLevel Current { get; private set; }

        public static Level BuildLevel(Game game, GameLevel gameLevel)
        {
            LevelBuildCommand command = Load(gameLevel);
            return command == null ? null : new Level(game, command);
        }

        /// <summary>
        /// Reads one level, or returns null if the file is missing or will not parse.
        /// </summary>
        public static LevelBuildCommand Load(GameLevel gameLevel)
        {
            string error;
            LevelBuildCommand command = LevelSerializer.Load(gameLevel, out error);

            LastFileError = error ?? (command == null ? "No file for " + gameLevel + "." : null);
            Current = gameLevel;

            return command;
        }
    }
}
