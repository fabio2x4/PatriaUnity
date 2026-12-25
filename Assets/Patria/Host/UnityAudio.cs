using System.Collections;
using System.Collections.Generic;
using System.IO;
using Microsoft.Xna.Framework.Audio;
using Microsoft.Xna.Framework.Media;
using Patria.Xna;
using UnityEngine;
using UnityEngine.Networking;

namespace Patria.Host
{
    /// <summary>XNA's sounds on AudioSources: a clip per SoundEffect made from its PCM, a source per playing instance, songs streamed from their MP3.</summary>
    public sealed class UnityAudio : IAudioBackend
    {
        private readonly MonoBehaviour host;
        private readonly Stack<AudioSource> idle = new Stack<AudioSource>();
        private readonly List<SoundEffectInstance> playing = new List<SoundEffectInstance>();
        private readonly AudioSource music;
        private Song wanted;

        public UnityAudio(MonoBehaviour host)
        {
            this.host = host;
            music = host.gameObject.AddComponent<AudioSource>();
            music.playOnAwake = false;
        }

        public void Play(SoundEffectInstance instance)
        {
            if (!(instance.Native is AudioSource source))
            {
                source = idle.Count > 0 ? idle.Pop() : host.gameObject.AddComponent<AudioSource>();
                source.playOnAwake = false;
                source.clip = Clip(instance.Effect);
                instance.Native = source;
                playing.Add(instance);
            }

            Changed(instance);

            if (source.isPlaying)
            {
                source.UnPause();
            }
            else
            {
                source.Play();
            }
        }

        public void Stop(SoundEffectInstance instance)
        {
            if (instance.Native is AudioSource source)
            {
                source.Stop();
                Release(instance, source);
            }
        }

        public void Pause(SoundEffectInstance instance)
        {
            (instance.Native as AudioSource)?.Pause();
        }

        public void Changed(SoundEffectInstance instance)
        {
            if (instance.Native is AudioSource source)
            {
                source.volume = instance.Volume * SoundEffect.MasterVolume;
                source.pitch = Mathf.Pow(2f, instance.Pitch);
                source.panStereo = instance.Pan;
                source.loop = instance.IsLooped;
            }
        }

        public void PlaySong(Song song, bool repeat, float volume)
        {
            wanted = song;
            music.loop = repeat;
            music.volume = volume;

            if (song.Native is AudioClip clip)
            {
                music.clip = clip;
                music.Play();
            }
            else
            {
                host.StartCoroutine(LoadSong(song));
            }
        }

        public void StopSong()
        {
            wanted = null;
            music.Stop();
        }

        public void SongVolume(float volume)
        {
            music.volume = volume;
        }

        /// <summary>Once a frame: instances whose sound ended are stopped, as XNA's State reports, and their sources go back to the pool.</summary>
        public void Step()
        {
            for (int i = playing.Count - 1; i >= 0; i--)
            {
                SoundEffectInstance instance = playing[i];

                if (instance.Native is AudioSource source && !source.isPlaying && instance.State == SoundState.Playing && !instance.IsLooped)
                {
                    instance.Stop();
                }
            }
        }

        private void Release(SoundEffectInstance instance, AudioSource source)
        {
            instance.Native = null;
            playing.Remove(instance);
            source.clip = null;
            idle.Push(source);
        }

        private static AudioClip Clip(SoundEffect effect)
        {
            if (effect.Native is AudioClip made)
            {
                return made;
            }

            int bytes = System.Math.Max(1, effect.BitsPerSample / 8);
            int frames = effect.Data.Length / (bytes * effect.Channels);
            var samples = new float[frames * effect.Channels];

            for (int i = 0; i < samples.Length; i++)
            {
                samples[i] = bytes == 2
                    ? (short)(effect.Data[i * 2] | (effect.Data[(i * 2) + 1] << 8)) / 32768f
                    : (effect.Data[i] - 128) / 128f;
            }

            AudioClip clip = AudioClip.Create(effect.Name ?? "Patria sound", System.Math.Max(1, frames), effect.Channels, effect.SampleRate, false);
            clip.SetData(samples, 0);
            effect.Native = clip;
            return clip;
        }

        private IEnumerator LoadSong(Song song)
        {
            string uri = "file:///" + Path.GetFullPath(song.Path).Replace('\\', '/');

            using (UnityWebRequest request = UnityWebRequestMultimedia.GetAudioClip(uri, AudioType.MPEG))
            {
                yield return request.SendWebRequest();

                if (request.result != UnityWebRequest.Result.Success)
                {
                    Debug.LogWarning("[Patria] song " + song.Name + ": " + request.error);
                    yield break;
                }

                song.Native = DownloadHandlerAudioClip.GetContent(request);
            }

            if (wanted == song)
            {
                music.clip = (AudioClip)song.Native;
                music.Play();
            }
        }
    }
}
