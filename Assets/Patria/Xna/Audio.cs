using System;
using System.IO;
using Microsoft.Xna.Framework.Audio;
using Microsoft.Xna.Framework.Media;

namespace Patria.Xna
{
    /// <summary>What plays sound: Unity's AudioSources in the player, nothing headless.</summary>
    public interface IAudioBackend
    {
        void Play(SoundEffectInstance instance);
        void Stop(SoundEffectInstance instance);
        void Pause(SoundEffectInstance instance);
        void Changed(SoundEffectInstance instance);
        void PlaySong(Song song, bool repeat, float volume);
        void StopSong();
        void SongVolume(float volume);
    }

    public sealed class NullAudio : IAudioBackend
    {
        public void Play(SoundEffectInstance instance) { }
        public void Stop(SoundEffectInstance instance) { }
        public void Pause(SoundEffectInstance instance) { }
        public void Changed(SoundEffectInstance instance) { }
        public void PlaySong(Song song, bool repeat, float volume) { }
        public void StopSong() { }
        public void SongVolume(float volume) { }
    }

    public static class AudioBackend
    {
        public static IAudioBackend Current = new NullAudio();
    }
}

namespace Microsoft.Xna.Framework.Audio
{
    public enum SoundState { Playing, Paused, Stopped }

    /// <summary>A sound read from its WAV: the PCM samples and their format, played by the audio backend.</summary>
    public sealed class SoundEffect : IDisposable
    {
        private static float masterVolume = 1f;

        private SoundEffect(string name)
        {
            Name = name;
        }

        public string Name { get; set; }
        public int SampleRate { get; private set; } = 44100;
        public int Channels { get; private set; } = 1;
        public int BitsPerSample { get; private set; } = 16;
        public int FormatTag { get; private set; } = 1;
        public byte[] Data { get; private set; } = Array.Empty<byte>();
        public bool IsDisposed { get; private set; }

        /// <summary>The backend's own clip, made once.</summary>
        public object Native;

        public TimeSpan Duration
        {
            get
            {
                int bytesPerSecond = SampleRate * Channels * Math.Max(1, BitsPerSample / 8);
                return bytesPerSecond == 0 ? TimeSpan.Zero : Patria.Xna.Polyfills.Seconds((double)Data.Length / bytesPerSecond);
            }
        }

        public static float MasterVolume
        {
            get { return masterVolume; }
            set { masterVolume = MathHelper.Clamp(value, 0f, 1f); }
        }

        public static SoundEffect Silent(string name)
        {
            return new SoundEffect(name);
        }

        public static SoundEffect FromFile(string path)
        {
            using (FileStream stream = File.OpenRead(path))
            {
                SoundEffect effect = FromStream(stream);
                effect.Name = Path.GetFileNameWithoutExtension(path);
                return effect;
            }
        }

        public static SoundEffect FromStream(Stream stream)
        {
            var effect = new SoundEffect(null);
            var reader = new BinaryReader(stream);

            if (new string(reader.ReadChars(4)) != "RIFF")
            {
                return effect;
            }

            reader.ReadInt32();
            reader.ReadChars(4);

            while (stream.Position + 8 <= stream.Length)
            {
                string id = new string(reader.ReadChars(4));
                int size = reader.ReadInt32();

                if (id == "fmt ")
                {
                    long end = stream.Position + size;
                    effect.FormatTag = reader.ReadInt16();
                    effect.Channels = reader.ReadInt16();
                    effect.SampleRate = reader.ReadInt32();
                    reader.ReadInt32();
                    reader.ReadInt16();
                    effect.BitsPerSample = reader.ReadInt16();
                    stream.Position = end;
                }
                else if (id == "data")
                {
                    effect.Data = reader.ReadBytes(size);
                }
                else
                {
                    stream.Position += size;
                }

                if ((size & 1) == 1 && stream.Position < stream.Length)
                {
                    stream.Position++;
                }
            }

            return effect;
        }

        public bool Play()
        {
            return Play(1f, 0f, 0f);
        }

        public bool Play(float volume, float pitch, float pan)
        {
            SoundEffectInstance instance = CreateInstance();
            instance.Volume = volume;
            instance.Pitch = pitch;
            instance.Pan = pan;
            instance.Play();
            return true;
        }

        public SoundEffectInstance CreateInstance()
        {
            return new SoundEffectInstance(this);
        }

        public void Dispose()
        {
            IsDisposed = true;
        }
    }

    public class SoundEffectInstance : IDisposable
    {
        private float volume = 1f;
        private float pitch;
        private float pan;
        private bool looped;

        internal SoundEffectInstance(SoundEffect effect)
        {
            Effect = effect;
        }

        public SoundEffect Effect { get; }
        public SoundState State { get; internal set; } = SoundState.Stopped;
        public bool IsDisposed { get; private set; }

        /// <summary>The backend's own source while it plays.</summary>
        public object Native;

        public float Volume
        {
            get { return volume; }
            set { volume = MathHelper.Clamp(value, 0f, 1f); Patria.Xna.AudioBackend.Current.Changed(this); }
        }

        public float Pitch
        {
            get { return pitch; }
            set { pitch = MathHelper.Clamp(value, -1f, 1f); Patria.Xna.AudioBackend.Current.Changed(this); }
        }

        public float Pan
        {
            get { return pan; }
            set { pan = MathHelper.Clamp(value, -1f, 1f); Patria.Xna.AudioBackend.Current.Changed(this); }
        }

        public bool IsLooped
        {
            get { return looped; }
            set { looped = value; Patria.Xna.AudioBackend.Current.Changed(this); }
        }

        public void Play()
        {
            State = SoundState.Playing;
            Patria.Xna.AudioBackend.Current.Play(this);
        }

        public void Stop()
        {
            State = SoundState.Stopped;
            Patria.Xna.AudioBackend.Current.Stop(this);
        }

        public void Stop(bool immediate)
        {
            Stop();
        }

        public void Pause()
        {
            State = SoundState.Paused;
            Patria.Xna.AudioBackend.Current.Pause(this);
        }

        public void Resume()
        {
            Play();
        }

        public void Dispose()
        {
            Stop();
            IsDisposed = true;
        }
    }
}

namespace Microsoft.Xna.Framework.Media
{
    public enum MediaState { Stopped, Playing, Paused }

    public sealed class Song : IDisposable
    {
        public Song(string name, string path)
        {
            Name = name;
            Path = path;
        }

        public string Name { get; }
        public string Path { get; }
        public object Native;
        public void Dispose() { }
    }

    public static class MediaPlayer
    {
        private static float volume = 1f;

        public static MediaState State { get; private set; } = MediaState.Stopped;
        public static bool IsRepeating { get; set; }
        public static bool IsMuted { get; set; }

        public static float Volume
        {
            get { return volume; }
            set { volume = MathHelper.Clamp(value, 0f, 1f); Patria.Xna.AudioBackend.Current.SongVolume(volume); }
        }

        public static void Play(Song song)
        {
            State = MediaState.Playing;
            Patria.Xna.AudioBackend.Current.PlaySong(song, IsRepeating, volume);
        }

        public static void Stop()
        {
            State = MediaState.Stopped;
            Patria.Xna.AudioBackend.Current.StopSong();
        }

        public static void Pause()
        {
            State = MediaState.Paused;
        }

        public static void Resume()
        {
            State = MediaState.Playing;
        }
    }
}
