using System;
using System.IO;
using System.Text.Json;
using System.Text.Json.Serialization;
using PMGuanabo2x4.Models;

namespace PMGuanabo2x4.Services.Levels
{
    /// <summary>
    /// Reads and writes a LevelBuildCommand as JSON, so level layout stops being source code.
    /// </summary>
    public static class LevelSerializer
    {
        private static readonly JsonSerializerOptions Options = CreateOptions();

        private static JsonSerializerOptions CreateOptions()
        {
            var options = new JsonSerializerOptions
            {
                WriteIndented = true,
                DefaultIgnoreCondition = JsonIgnoreCondition.WhenWritingNull,
            };

            options.Converters.Add(new Vector2Converter());
            options.Converters.Add(new PointConverter());
            options.Converters.Add(new RangeConverter());
            options.Converters.Add(new CharacterConverter());
            options.Converters.Add(new JsonStringEnumConverter());
            return options;
        }

        private static string levelsDirectory;

        /// <summary>
        /// Where level files live: the project's own Content/Levels when running from a build
        /// tree, so edits persist and stay in version control, otherwise the copy beside the exe.
        /// </summary>
        public static string LevelsDirectory
        {
            get
            {
                if (levelsDirectory == null)
                {
                    levelsDirectory = ResolveLevelsDirectory();
                }

                return levelsDirectory;
            }
        }

        private static string ResolveLevelsDirectory()
        {
            return ContentPaths.Under("Levels");
        }

        /// <summary>
        /// Full path of one level's file.
        /// </summary>
        public static string PathFor(GameLevel level)
        {
            return Path.Combine(LevelsDirectory, level.ToString() + ".json");
        }

        public static bool Exists(GameLevel level)
        {
            return ContentPaths.Exists("Levels", level.ToString() + ".json");
        }

        /// <summary>
        /// Loads a level, or returns null if the file is missing or will not parse.
        /// </summary>
        public static LevelBuildCommand Load(GameLevel level, out string error)
        {
            error = null;
            string path = PathFor(level);

            if (!Exists(level))
            {
                return null;
            }

            try
            {
                LevelBuildCommand command = JsonSerializer.Deserialize<LevelBuildCommand>(ContentPaths.ReadText("Levels", level.ToString() + ".json"), Options);
                ClearErrorFile(path);
                return command;
            }
            catch (Exception e)
            {
                error = e.Message;

                if (ContentPaths.Packed)
                {
                    return null;
                }

                // A hand-edited level file that will not parse leaves a note beside it,
                // rather than silently reverting to the version compiled into the game.
                try
                {
                    File.WriteAllText(path + ".error", DateTime.Now.ToString("s") + Environment.NewLine + e.Message);
                }
                catch
                {
                }

                return null;
            }
        }

        private static void ClearErrorFile(string path)
        {
            if (ContentPaths.Packed)
            {
                return;
            }

            try
            {
                if (File.Exists(path + ".error"))
                {
                    File.Delete(path + ".error");
                }
            }
            catch
            {
            }
        }

        /// <summary>
        /// Writes a level out, creating the directory if needed. Never throws.
        /// </summary>
        public static bool Save(GameLevel level, LevelBuildCommand command, out string error)
        {
            error = null;

            try
            {
                Directory.CreateDirectory(LevelsDirectory);
                File.WriteAllText(PathFor(level), JsonSerializer.Serialize(command, Options));
                return true;
            }
            catch (Exception e)
            {
                error = e.Message;
                return false;
            }
        }
    }
}
