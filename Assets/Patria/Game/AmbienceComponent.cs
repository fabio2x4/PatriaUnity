using System.Collections.Generic;
using System.Linq;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Services.Presentation;
using PMGuanabo2x4.Particles;
using PMGuanabo2x4.Sprites;

namespace PMGuanabo2x4
{
    /// <summary>
    /// This is a game component that implements IUpdateable.
    /// </summary>
    public class AmbienceComponent : Microsoft.Xna.Framework.DrawableGameComponent
    {
        public List<ParticleEngineBase> ParticleEngines = new List<ParticleEngineBase>();
        public ParticleEngine_Emitter tempRainEmitter;

        SpriteBatch spriteBatch;
        private static bool raining = true;

        public AmbienceComponent(Game game)
            : base(game)
        {
            this.DrawOrder = 1;
        }

        protected override void LoadContent()
        {
            spriteBatch = new SpriteBatch(Game.GraphicsDevice);
            base.LoadContent();
        }

        public override void Update(GameTime gameTime)
        {
            //--- Particle Engines
            for (int i = 0; i < ParticleEngines.Count; ++i)
            {
                ParticleEngines[i].Update(gameTime);
                // If explosion is finished, obliterate it
                if (ParticleEngines[i].IsDead)
                {
                    ParticleEngines.RemoveAt(i);
                    --i;
                }
            }

            //--- Nothing to do per frame: a rain emitter carries the sky as its area and scatters over
            //--- it for itself. It used to be moved from here, one x for every drop born in the frame.
            if (raining && ParticleEngines.Count == 0)
            {
                DisableComponent();
                raining = false;
            }

            base.Update(gameTime);
        }

        /// <summary>Under the ground, the screen y the weather stops at in each equal slice of the screen; null above it.</summary>
        public int[] RainFloors;

        /// <summary>The share of the chapter's rain still falling, 0 to 1: a stretch can bring a lull.</summary>
        private float rainKept = 1.0f;

        public float RainKept
        {
            set
            {
                if (value == rainKept)
                {
                    return;
                }

                rainKept = value;

                foreach (ParticleEngine_Emitter emitter in ParticleEngines.OfType<ParticleEngine_Emitter>().Where(e => e.EngineType == ParticleEngineType.Rain))
                {
                    emitter.Kept = value;
                }
            }
        }

        private static readonly RasterizerState Clipped = new RasterizerState { CullMode = CullMode.None, ScissorTestEnable = true };

        public override void Draw(GameTime gameTime)
        {
            DrawUnderSky(spriteBatch, RainFloors, () =>
            {
                foreach (var exp in ParticleEngines)
                    exp.Draw(spriteBatch);
            });

            base.Draw(gameTime);
        }

        /// <summary>Draws screen-space weather: whole when above the ground, else one pass per slice, each cut at its own ground.</summary>
        public static void DrawUnderSky(SpriteBatch batch, int[] floors, System.Action draw)
        {
            if (floors == null)
            {
                batch.Begin(transformMatrix: VirtualScreen.Frame);
                draw();
                batch.End();
                return;
            }

            Rectangle screen = Game2x4.ClientBounds;
            int width = screen.Width / floors.Length;

            for (int i = 0; i < floors.Length; i++)
            {
                int floor = MathHelper.Clamp(floors[i], 0, screen.Height);
                if (floor == 0)
                {
                    continue;
                }

                int right = i == floors.Length - 1 ? screen.Width : (i + 1) * width;
                batch.GraphicsDevice.ScissorRectangle = VirtualScreen.ToFrame(new Rectangle(i * width, 0, right - (i * width), floor));
                batch.Begin(SpriteSortMode.Deferred, null, null, null, Clipped, null, VirtualScreen.Frame);
                draw();
                batch.End();
            }
        }

        private void DisableComponent()
        {
            if (Enabled)
                Enabled = false;
        }

        /// <summary>Starts the weather a chapter asked for: a far curtain and a near one in two inks, so it has depth and reads over anything.</summary>
        public void StartRain(float hard)
        {
            StopRain();
            rainKept = 1.0f;

            if (hard <= 0.0f)
            {
                return;
            }

            ParticleEngines.Add(ParticleEngineBuilder.Build_Rain_ParticleEngine(hard, near: false));
            ParticleEngines.Add(ParticleEngineBuilder.Build_Rain_ParticleEngine(hard, near: true));
            ParticleEngines.Add(ParticleEngineBuilder.Build_Rain_ParticleEngine(hard, near: true, pale: true));

            raining = true;

            if (!Enabled)
            {
                Enabled = true;
            }
        }

        public void ToggleRain()
        {
            //--- Stop the Rain
            var emitter = ParticleEngines.FirstOrDefault(e => e.EngineType == ParticleEngineType.Rain);
            if (emitter != null)
                ((ParticleEngine_Emitter)emitter).IsEmitting = false;
            else
            {
                //--- Start the Rain
                tempRainEmitter = null;
                tempRainEmitter = ParticleEngineBuilder.Build_Rain_ParticleEngine();
                ParticleEngines.Add(tempRainEmitter);
                Game2x4.PlayCue("SoulflyBumbaBringTheShit");
                raining = true;
                if (!Enabled)
                    Enabled = true;
            }
        }

        public int ActiveParticleEngines
        {
            get { return ParticleEngines.Count; }
        }

        public void StopRain()
        {
            //--- All of them: there is a curtain per depth, and stopping only the first left the other
            //--- one falling. What is already in the air goes on falling and dies of its own accord.
            foreach (ParticleEngine_Emitter emitter in ParticleEngines.OfType<ParticleEngine_Emitter>()
                .Where(e => e.EngineType == ParticleEngineType.Rain))
            {
                emitter.IsEmitting = false;
            }
        }
    }
}
