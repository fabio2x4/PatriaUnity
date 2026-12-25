using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text.Json;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Content;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Particles;

namespace PMGuanabo2x4.Services.Presentation
{
    /// <summary>One moment of a scene: a line shown, a cue played, a shake, or a signal to the picture.</summary>
    public sealed class SceneBeat
    {
        public float At { get; set; }
        public string Caption { get; set; }

        /// <summary>How long the caption holds, fades included.</summary>
        public float Seconds { get; set; } = 4.0f;

        public string Cue { get; set; }
        public float Shake { get; set; }
        public string Signal { get; set; }
    }

    /// <summary>Content/Scenes/&lt;name&gt;.json: a timeline over a picture drawn in code.</summary>
    public sealed class SceneModel
    {
        public string Picture { get; set; }
        public float Seconds { get; set; } = 20.0f;
        public float FadeIn { get; set; } = 1.0f;
        public float FadeOut { get; set; } = 1.2f;
        public float Rain { get; set; }
        public List<SceneBeat> Beats { get; set; } = new List<SceneBeat>();

        /// <summary>Items put into the jolongo when the scene ends or is skipped, by Id.</summary>
        public List<string> Grants { get; set; } = new List<string>();
    }

    /// <summary>What a scene shows: it moves on its own clock and answers the timeline's signals.</summary>
    public interface IScenePicture
    {
        void Update(GameTime gameTime);
        void Signal(string name);
        void Draw(SpriteBatch spriteBatch, Rectangle view, Vector2 shake);
    }

    /// <summary>A film between chapters, played full screen and skipped with Enter, Space or Escape.</summary>
    public sealed class Scene
    {
        private readonly SceneModel model;
        private readonly IScenePicture picture;
        private readonly List<ParticleEngineBase> rain = new List<ParticleEngineBase>();
        private float clock;
        private int fired;
        private float shake;

        public string Name { get; private set; }
        public bool Done { get; private set; }

        private Scene(string name, SceneModel model, IScenePicture picture)
        {
            Name = name;
            this.model = model;
            this.picture = picture;
            this.model.Beats = this.model.Beats.OrderBy(b => b.At).ToList();

            if (model.Rain > 0.0f)
            {
                rain.Add(ParticleEngineBuilder.Build_Rain_ParticleEngine(model.Rain, near: false));
                rain.Add(ParticleEngineBuilder.Build_Rain_ParticleEngine(model.Rain, near: true));
                rain.Add(ParticleEngineBuilder.Build_Rain_ParticleEngine(model.Rain, near: true, pale: true));
            }
        }

        public static bool Exists(string name)
        {
            return !string.IsNullOrWhiteSpace(name) && ContentPaths.Exists("Scenes", name + ".json");
        }

        /// <summary>The scene, or null when it is missing, unreadable or names a picture there is no code for.</summary>
        public static Scene Load(string name, ContentManager content)
        {
            if (!Exists(name))
            {
                return null;
            }

            try
            {
                var options = new JsonSerializerOptions { PropertyNameCaseInsensitive = true, ReadCommentHandling = JsonCommentHandling.Skip };
                SceneModel model = JsonSerializer.Deserialize<SceneModel>(ContentPaths.ReadText("Scenes", name + ".json"), options);
                IScenePicture picture = MakePicture(model?.Picture, content);

                if (picture == null)
                {
                    Game2x4.SecondaryConsole = "Scene " + name + ": no picture called " + model?.Picture;
                    return null;
                }

                ParticleEngineBuilder.RainDrop ??= content.Load<Texture2D>(@"Images\PR010DROP");
                Game2x4.Trace?.WriteLine("    scene " + name + " begins");
                return new Scene(name, model, picture);
            }
            catch (Exception e)
            {
                Game2x4.SecondaryConsole = "Scene " + name + ": " + e.Message;
                return null;
            }
        }

        private static IScenePicture MakePicture(string picture, ContentManager content)
        {
            switch (picture)
            {
                case "Crossing": return new CrossingPicture(content);
                case "Sailing": return new SailingPicture(content);
                case "Poster": return new PosterPicture(content);
                default: return null;
            }
        }

        public void Update(GameTime gameTime, bool skip)
        {
            if (Done)
            {
                return;
            }

            float elapsed = (float)gameTime.ElapsedGameTime.TotalSeconds;
            clock += elapsed;

            while (fired < model.Beats.Count && model.Beats[fired].At <= clock)
            {
                Fire(model.Beats[fired++]);
            }

            picture.Update(gameTime);

            foreach (ParticleEngineBase engine in rain)
            {
                engine.Update(gameTime);
            }

            shake *= (float)Math.Exp(-6.0 * elapsed);

            if (skip || clock >= model.Seconds)
            {
                Done = true;
                Game2x4.CurrentRun.Carry(model.Grants);
                Game2x4.Trace?.WriteLine("    scene " + Name + (skip ? " skipped at " + clock.ToString("0.0") : " ends"));
            }
        }

        private void Fire(SceneBeat beat)
        {
            if (!string.IsNullOrEmpty(beat.Cue))
            {
                Game2x4.PlayCue(beat.Cue);
            }

            if (beat.Shake > 0.0f)
            {
                shake = Math.Max(shake, beat.Shake);
            }

            if (!string.IsNullOrEmpty(beat.Signal))
            {
                picture.Signal(beat.Signal);
            }

            Game2x4.Trace?.WriteLine("    scene beat at " + beat.At.ToString("0.0") + ": " + (beat.Signal ?? beat.Caption ?? beat.Cue));
        }

        public void Draw(SpriteBatch spriteBatch, SpriteFont font, Texture2D pixel, Rectangle view)
        {
            Vector2 jolt = shake > 0.3f
                ? new Vector2((float)(Game2x4.rnd.NextDouble() - 0.5) * 2.0f * shake, (float)(Game2x4.rnd.NextDouble() - 0.5) * 2.0f * shake)
                : Vector2.Zero;

            picture.Draw(spriteBatch, view, jolt);

            spriteBatch.Begin(transformMatrix: VirtualScreen.Frame);

            foreach (ParticleEngineBase engine in rain)
            {
                engine.Draw(spriteBatch);
            }

            foreach (SceneBeat beat in model.Beats)
            {
                //--- A scene's lines are the diary's.
                Caption.Draw(spriteBatch, pixel, view, Strings.World(beat.Caption), Caption.Alpha(clock - beat.At, beat.Seconds), Voice.Diary);
            }

            float dark = clock < model.FadeIn ? 1.0f - (clock / model.FadeIn)
                : clock > model.Seconds - model.FadeOut ? (clock - (model.Seconds - model.FadeOut)) / model.FadeOut
                : 0.0f;

            if (dark > 0.0f)
            {
                spriteBatch.Draw(pixel, view, new Color(20, 17, 14) * MathHelper.Clamp(dark, 0.0f, 1.0f));
            }

            spriteBatch.End();
        }
    }
}
