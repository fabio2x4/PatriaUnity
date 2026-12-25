using System;
using System.Collections.Generic;
using System.Linq;
using System.Text;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Audio;
using Microsoft.Xna.Framework.Content;
using Microsoft.Xna.Framework.Graphics;
using Microsoft.Xna.Framework.Input;
using Microsoft.Xna.Framework.Media;
using PMGuanabo2x4.Services;


namespace PMGuanabo2x4.Particles
{
    public class ParticleEngine_Emitter : ParticleEngineBase
    {
        public Particle LastEmittedParticle { get; set; }
        public bool IsEmitting { get; set; }
        //public int ParticleLifeTime { get; set; } //--- LifeTime of Particles for not-timed PE such as rain. Used to kill the particle
        public MinMax4Rnd ParticleVelocityX { get; set; }
        public MinMax4Rnd ParticleVelocityY { get; set; }
        public MinMax4Rnd RandomEmissionInterval { get; set; }//--- MS
        public MinMax4Rnd ParticleRotation { get; set; }
        public MinMax4Rnd RotationSpeed { get; set; }
        public int Opacity { get; set; }

        /// <summary>The share of its particles actually born, 0 to 1: a lull in the rain.</summary>
        public float Kept { get; set; } = 1.0f;
        private int index4Textures = 0;
        private double emitterFrequency = 0;
        private double timeSinceLastEmission = 0;

        //--- Rain
        public ParticleEngine_Emitter(List<Texture2D> shapeTextures, int particleLifeTime, ParticleEngineLifeTimeMode lifeTimeMode)
            : base(shapeTextures, lifeTimeMode)
        {
            EmissionDuration = particleLifeTime;
            IsEmitting = true;
            Opacity = 255;//--- Full Color
        }

        //--- Smoke
        public ParticleEngine_Emitter(List<Texture2D> shapeTextures, Vector2 position, int duration)
            : base(shapeTextures)
        {
            Position = position;
            emissionCountDown = EmissionDuration = duration;
            IsEmitting = true;
            Opacity = 255;//--- Full Color
        }

        public ParticleEngine_Emitter(List<Texture2D> shapeTextures, Rectangle area, int duration)
            : base(shapeTextures)
        {
            Area = area;
            emissionCountDown = EmissionDuration = duration;
            IsEmitting = true;
            Opacity = 255;//--- Full Color
        }

        public override bool IsDead
        {
            get { return !IsEmitting && Particles.Count == 0; }
        }

        public override void Update(GameTime gameTime)
        {

                TrackTarget();

                //--- Emission
                if (IsEmitting)
                {
                    timeSinceLastEmission += gameTime.ElapsedGameTime.Milliseconds;

                    if (timeSinceLastEmission >= emitterFrequency)
                    {
                        emitterFrequency = Randomizer.RandomizeDouble(RandomEmissionInterval);

                        //--- Level data can ask for zero. One millisecond is the fastest meaningful
                        //--- rate, and this used to throw and take the game down.
                        if (emitterFrequency <= 0)
                            emitterFrequency = 1;

                        for (int i = 0; i < Math.Round(timeSinceLastEmission / emitterFrequency); i++)
                            if (Kept >= 1.0f || Game2x4.rnd.NextDouble() < Kept)
                                EmitParticle();

                        timeSinceLastEmission = 0;
                    }
                }

                //--- Particle velocities are per frame, not per second, so forces are scaled by how
                //--- many 60Hz frames this step was worth. A long frame then still bends the same arc.
                float frames = gameTime.ElapsedGameTime.Milliseconds / 16.6667f;
                bool hasForce = Acceleration != Vector2.Zero || Drag < 1.0f;

                //--- Update Particles
                foreach (Particle particle in Particles.ToArray())
                {
                    if (hasForce)
                    {
                        particle.Velocity = (particle.Velocity + (Acceleration * frames)) * (float)Math.Pow(Drag, frames);
                    }

                    particle.Update(gameTime);
                    ParticleScaler.Scale(particle, EmissionDuration);
                    particle.Fade = ParticleFader.Fade(particle, EmissionDuration);
                    particle.Color = Shade(particle.Fade);

                    if (particle.CurrentLifeTime > EmissionDuration)
                        Particles.Remove(particle);
                }

                //--- Obliterate Emission if Ephemeral
                if (LifeTimeMode == ParticleEngineLifeTimeMode.Ephemeral)
                {
                    if (emissionCountDown >= 0)
                        emissionCountDown -= gameTime.ElapsedGameTime.Milliseconds;

                    if (emissionCountDown <= 0)
                    {
                        IsEmitting = false;
                        emissionCountDown = EmissionDuration;
                    }
                }


        }

        private void EmitParticle()
        {
            if (index4Textures > ParticleShapeTextures.Count - 1)
                index4Textures = 0;

            //--- An emitter given an area scatters over it, one draw per particle. Weather asked for
            //--- this: the caller used to move the emitter itself, so every drop born in a frame fell
            //--- from the same x and the rain came down in columns.
            Vector2 from = Follow == null && Area.Width > 0 && Area.Height > 0
                ? new Vector2(Game2x4.rnd.Next(Area.Left, Area.Right), Game2x4.rnd.Next(Area.Top, Area.Bottom))
                : Position;

            Particle particle = new Particle(ParticleShapeTextures[index4Textures], from, new Vector2((float)Randomizer.RandomizeDouble(ParticleVelocityX), (float)Randomizer.RandomizeDouble(ParticleVelocityY)), MathHelper.ToRadians((float)Randomizer.RandomizeDouble(ParticleRotation)),
                (float)Randomizer.RandomizeDouble(RotationSpeed), Opacity);

            //--- A drop is long and thin, and a square texture scaled up is a chip of confetti.
            particle.Stretch = StretchSpread > 0.0f
                ? new Vector2(Stretch.X, Stretch.Y * (1.0f + ((float)Game2x4.rnd.NextDouble() * 2.0f - 1.0f) * StretchSpread))
                : Stretch;
            Particles.Add(particle);
            //LastEmittedParticle = particle;
            index4Textures++;
        }

        public override void Draw(SpriteBatch spriteBatch)
        {
            foreach (Particle particle in Particles)
            {
                particle.Draw(spriteBatch);
                //spriteBatch.Draw(particle.Texture4ParticleShape, particle.Position, null, particle.Color, particle.Rotation, particle.Origin,
                //    particle.Scale, SpriteEffects.None, 0);
            }
        }

    }
}
