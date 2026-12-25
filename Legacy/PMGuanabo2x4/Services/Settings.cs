using System;
using System.IO;
using System.Text.Json;
using Microsoft.Xna.Framework.Audio;
using Microsoft.Xna.Framework.Media;

namespace PMGuanabo2x4.Services
{
    /// <summary>What the player chose in the options, kept between sessions beside the save.</summary>
    public sealed class Settings
    {
        /// <summary>Steps a volume has, 0 being silent.</summary>
        public const int VolumeSteps = 10;

        public int MusicVolume { get; set; } = 8;
        public int EffectsVolume { get; set; } = 8;
        public bool FullScreen { get; set; }

        /// <summary>"en" or "es"; absent until the player chooses, and the system's language decides till then.</summary>
        public string Language { get; set; }

        /// <summary>The settings in force.</summary>
        public static Settings Current { get; private set; } = new Settings();

        /// <summary>The settings file; under the user's local application data unless --settings names another.</summary>
        public static string Path { get; set; } = System.IO.Path.Combine(
            Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "Patria", "settings.json");

        /// <summary>False for a headless run that did not name a file, so a test always runs on the defaults.</summary>
        public static bool Enabled { get; set; } = true;

        /// <summary>Reads the file if there is one; a missing or broken one leaves the defaults.</summary>
        public static void Load()
        {
            if (Enabled && File.Exists(Path))
            {
                try
                {
                    Current = JsonSerializer.Deserialize<Settings>(File.ReadAllText(Path)) ?? new Settings();
                }
                catch (Exception e)
                {
                    Game2x4.Trace?.WriteLine("    settings unreadable, defaults used: " + e.Message);
                    Current = new Settings();
                }
            }

            Current.MusicVolume = Math.Clamp(Current.MusicVolume, 0, VolumeSteps);
            Current.EffectsVolume = Math.Clamp(Current.EffectsVolume, 0, VolumeSteps);
            ApplyVolumes();
        }

        /// <summary>Writes through a temporary file, as the save does.</summary>
        public static void Save()
        {
            if (!Enabled)
            {
                return;
            }

            try
            {
                Directory.CreateDirectory(System.IO.Path.GetDirectoryName(Path));
                string temporary = Path + ".tmp";
                File.WriteAllText(temporary, JsonSerializer.Serialize(Current, new JsonSerializerOptions { WriteIndented = true }));
                File.Move(temporary, Path, true);
                Game2x4.Trace?.WriteLine("    settings saved: music " + Current.MusicVolume + ", effects " + Current.EffectsVolume + ", full screen " + Current.FullScreen);
            }
            catch (Exception e)
            {
                Game2x4.Trace?.WriteLine("    settings not saved: " + e.Message);
            }
        }

        /// <summary>Hands both volumes to the mixer.</summary>
        public static void ApplyVolumes()
        {
            MediaPlayer.Volume = Current.MusicVolume / (float)VolumeSteps;
            SoundEffect.MasterVolume = Current.EffectsVolume / (float)VolumeSteps;
        }
    }
}
