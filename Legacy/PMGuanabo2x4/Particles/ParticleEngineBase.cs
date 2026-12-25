using System;
using System.Collections.Generic;
using Microsoft.Xna.Framework.Graphics;
using Microsoft.Xna.Framework;
using PMGuanabo2x4.Sprites;

namespace PMGuanabo2x4.Particles
{
    public class ParticleEngineBase
    {
        public List<Particle> Particles;
        protected List<Texture2D> ParticleShapeTextures;
        public Vector2 Position;
        public Vector2 Velocity;
        protected Rectangle Area;
        /// <summary>Ink the particles are printed in. White, the default, leaves a texture its own colour.</summary>
        public Color Tint = Color.White;

        /// <summary>Per-axis scale on top of the scaler, so a round shape can be drawn as a streak.</summary>
        public Vector2 Stretch = Vector2.One;

        /// <summary>How much a particle's length may differ from Stretch, as a fraction either way. Rain of one length is a grid.</summary>
        public float StretchSpread;

        /// <summary>The tint at a particle current opacity. Premultiplied, as the pipeline builds the textures.</summary>
        protected Color Shade(int fade)
        {
            float a = fade / 255.0f;
            return new Color((byte)(Tint.R * a), (byte)(Tint.G * a), (byte)(Tint.B * a), (byte)(Tint.A * a));
        }

        public ParticleEngine_Fader ParticleFader;
        public ParticleEngine_Scaler ParticleScaler;
        protected int emissionCountDown = 0;
        /// <summary>
        /// Where the emission point should be, asked every frame. A burst on a walking enemy
        /// otherwise keeps spitting particles at the spot it was struck while the enemy walks away
        /// from them. A delegate rather than a type, because the things worth following are a
        /// sprite and a world object and they share no base.
        /// </summary>
        public Func<Rectangle> Follow { get; set; }

        /// <summary>Moves the emission point onto whatever is followed. Already-emitted particles keep their own place.</summary>
        protected void TrackTarget()
        {
            if (Follow == null)
            {
                return;
            }

            Rectangle box = Follow();
            Position = new Vector2(box.Center.X, box.Center.Y);
            Area = box;
        }

        /// <summary>Added to a particle's velocity as it lives, in the same per-frame units the velocities use. Wind, or a sag.</summary>
        public Vector2 Acceleration { get; set; }

        /// <summary>Fraction of its velocity a particle keeps each frame. 1 is no drag.</summary>
        public float Drag { get; set; } = 1.0f;

        public int EmissionDuration { get; set; }
        public ParticleEngineType EngineType { get; set; }
        public ParticleEngineLifeTimeMode LifeTimeMode { get; set; }

        public ParticleEngineBase(List<Texture2D> particleShapeTextures, ParticleEngineLifeTimeMode lifeTimeMode = ParticleEngineLifeTimeMode.Ephemeral)
        {
            Particles = new List<Particle>();
            ParticleShapeTextures = particleShapeTextures;
            LifeTimeMode = lifeTimeMode;
        }

        public virtual bool IsDead
        {
            get { return !(Particles.Count > 0 && emissionCountDown != 0); }
        }

        public virtual void Update(GameTime gameTime)
        {
        }

        public virtual void Draw(SpriteBatch spriteBatch)
        {
        }
    }
}
