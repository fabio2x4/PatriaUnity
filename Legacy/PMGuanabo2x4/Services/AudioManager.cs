using System;
using System.Collections.Generic;
using Microsoft.Xna.Framework.Audio;
using Microsoft.Xna.Framework.Content;
using Microsoft.Xna.Framework.Media;

namespace PMGuanabo2x4.Services
{
    /// <summary>
    /// Replaces the retired XACT trio. Cue names come verbatim from GameAudio.xap and double as asset names.
    /// </summary>
    public static class AudioManager
    {
        private static readonly Dictionary<string, SoundEffect> Effects =
            new Dictionary<string, SoundEffect>(StringComparer.OrdinalIgnoreCase);

        private static readonly Dictionary<string, Song> Tracks =
            new Dictionary<string, Song>(StringComparer.OrdinalIgnoreCase);

        private static readonly HashSet<string> Warned =
            new HashSet<string>(StringComparer.OrdinalIgnoreCase);

        private static bool loaded;

        /// <summary>
        /// Master switch. Mirrors the old Game2x4.PlayBackgroundMusic flag.
        /// </summary>
        public static bool Enabled { get; set; } = true;

        /// <summary>
        /// Name of the track currently playing, or null.
        /// </summary>
        public static string CurrentTrack { get; private set; }

        /// <summary>
        /// The five long music tracks, played through MediaPlayer.
        /// </summary>
        private static readonly string[] TrackCues =
        {
            "Brinstar",
            "DK2Lava",
            "Donkey_Kong_Country_Factory",
            "Super_Metroid_Brinstar_Underground_Depths",
            "Super_Metroid_Maridia_Sandy_Desert",
            "LaBellaCubana", // José White's danza by El Trío Cubano, Edison 1924, public domain: the end credits
        };

        /// <summary>
        /// The 63 short cues, played as overlapping SoundEffects.
        /// </summary>
        private static readonly string[] EffectCues =
        {
            "ChunLiLaughter",
            "Excellent2",
            "Growl01",
            "Growl02",
            "Growl03",
            "Growl04",
            "Growl05",
            "Growl06",
            "Growl07",
            "Growl08",
            "Growl09",
            "HT001MKBigHit",
            "HT002MKKungHum",
            "HT003MKNightScream",
            "HT004SWRD",
            "HT005MK3",
            "HT006MK3",
            "HT009MKSK",
            "HT010MK",
            "HT011MK",
            "HT012MK",
            "HT013MKMOT",
            "HT014MK",
            "HT015MK",
            "HT016HWK",
            "HT017DK",
            "HT018MKCharSel",
            "Hiss",
            "Roar",
            "Hurt01",
            "Hurt02",
            "Hurt03",
            "Jump",
            "JumpGotcha",
            "LoisWTH",
            "Outstanding",
            "PanteraByDemons01",
            "PanteraByDemons02",
            "Scream01",
            "Scream03",
            "Scream05",
            "Scream06",
            "SHKLaugh",
            "SHKLaugh2",
            "SHKLaugh3",
            "SHKLaugh4",
            "SHKYouSuck",
            "SHT004",
            "SHT005",
            "SHT006",
            "smw_break_block",
            "smw_thud",
            "SoulflyBumbaBringTheShit",
            "Start",
            "ThrowCammy",
            "ThrowDhalsim",
            "ThrowFire",
            "ThrowFire2",
            "ThrowFire3",
            "ThrowFire4",
            "ThrowGuile",
            "ThrowKen",
            "ThrowSagat",
            "Toasty",
            "Yolandi",
            "Wind", // made by tools/audio/wind.py from noise: ours, no licence
            "Caray", // his "¡Caray!" at the last blow: Fabio's own voice as Audio/Caray.wav, awaited as Caramba is
            "Caramba", // his "¡Caramba!" on falling into an L3 dip: Fabio's own voice as Audio/Caramba.wav, silent until it is in Content.mgcb
        };

        /// <summary>
        /// Loads every cue up front; a failed cue is reported once and treated as silent.
        /// </summary>
        public static void Load(ContentManager content)
        {
            if (loaded)
            {
                return;
            }

            foreach (var cue in EffectCues)
            {
                try
                {
                    Effects[cue] = content.Load<SoundEffect>(@"Audio\" + cue);
                }
                catch (Exception e)
                {
                    Report(cue, "sound effect", e);
                }
            }

            foreach (var cue in TrackCues)
            {
                try
                {
                    Tracks[cue] = content.Load<Song>(@"Audio\" + cue);
                }
                catch (Exception e)
                {
                    Report(cue, "track", e);
                }
            }

            MediaPlayer.IsRepeating = true;
            loaded = true;
        }

        /// <summary>True when the name is in the cue manifest. Checked against the table, not the loaded content, so a content failure does not read as a typo.</summary>
        public static bool IsKnownCue(string cueName)
        {
            return Array.IndexOf(EffectCues, cueName) >= 0 || IsKnownTrack(cueName);
        }

        /// <summary>True when the name is one of the five long tracks.</summary>
        public static bool IsKnownTrack(string cueName)
        {
            return Array.IndexOf(TrackCues, cueName) >= 0;
        }

        /// <summary>
        /// Plays a short cue. Unknown names are reported once, never thrown.
        /// </summary>
        public static void PlayCue(string cueName)
        {
            if (!Enabled || string.IsNullOrEmpty(cueName))
            {
                return;
            }

            SoundEffect effect;
            if (Effects.TryGetValue(cueName, out effect))
            {
                effect.Play();
            }
            else if (Tracks.ContainsKey(cueName))
            {
                PlayTrack(cueName);
            }
            else
            {
                Report(cueName, "cue", null);
            }
        }

        /// <summary>A cue played round and round, silent until the caller sets its volume; null when it cannot play.</summary>
        public static SoundEffectInstance Loop(string cueName)
        {
            if (!Enabled || string.IsNullOrEmpty(cueName) || !Effects.TryGetValue(cueName, out SoundEffect effect))
            {
                return null;
            }

            SoundEffectInstance instance = effect.CreateInstance();
            instance.IsLooped = true;
            instance.Volume = 0.0f;
            instance.Play();
            return instance;
        }

        /// <summary>Starts a music track, replacing whatever was playing; always plays it with the switch off (the credits' licensed music).</summary>
        public static void PlayTrack(string cueName, bool repeat = true, bool always = false)
        {
            if (!Enabled || string.IsNullOrEmpty(cueName))
            {
                return;
            }

            Song song;
            if (!Tracks.TryGetValue(cueName, out song))
            {
                Report(cueName, "track", null);
                return;
            }

            MediaPlayer.IsRepeating = repeat;
            MediaPlayer.Play(song);
            CurrentTrack = cueName;
        }

        /// <summary>
        /// Stops the current track. Safe to call when nothing is playing.
        /// </summary>
        public static void StopTrack()
        {
            if (CurrentTrack == null)
            {
                return;
            }

            MediaPlayer.Stop();
            CurrentTrack = null;
        }

        private static void Report(string cueName, string kind, Exception e)
        {
            if (!Warned.Add(cueName))
            {
                return;
            }

            Console.WriteLine(e == null
                ? string.Format("[audio] unknown {0} '{1}' - ignored.", kind, cueName)
                : string.Format("[audio] failed to load {0} '{1}': {2}", kind, cueName, e.Message));
        }
    }
}
