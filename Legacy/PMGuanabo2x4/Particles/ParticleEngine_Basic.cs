using System;
using System.Collections.Generic;
using System.Linq;
using System.Text;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Sprites;

namespace PMGuanabo2x4.Particles
{
    public class ParticleEngine_Basic : ParticleEngineBase
    {
        private Random random;
        private Texture2D particleColorsTexture;
        int AmountOfParticlesGeneratedInEachUpdate;
        Color[] colors;

        //--- Blood
        public ParticleEngine_Basic(List<Texture2D> shapeTextures, List<Texture2D> explosionColorsTextures, Vector2 position)
            : base(shapeTextures)
        {
            Position = position;
            random = Game2x4.rnd;
            emissionCountDown = 0;
            EngineType = ParticleEngineType.Second;

            this.particleColorsTexture = explosionColorsTextures[1];
            EmissionDuration = 555;
            AmountOfParticlesGeneratedInEachUpdate = 23;

            colors = new Color[particleColorsTexture.Width * particleColorsTexture.Height];
            particleColorsTexture.GetData(colors);
            //ParticleScaler = new ParticleEngine_Scaler(.49f, .14f, 49, EmissionDuration);
        }

        //---  Sprite Explosion considering bullet
        public ParticleEngine_Basic(List<Texture2D> shapeTextures, Sprite target, string bullet)
            : base(shapeTextures)
        {
            Position = new Vector2(target.CollisionRectangle.Center.X, target.CollisionRectangle.Center.Y);
            this.EngineType = bullet == SpriteState.Spit.ToString() ? ParticleEngineType.Fourth : ParticleEngineType.Fifth;
            random = Game2x4.rnd;
            emissionCountDown = 0;

            EmissionDuration = 199;
            AmountOfParticlesGeneratedInEachUpdate = 21;

            this.particleColorsTexture = target.TextureImage;
            colors = new Color[particleColorsTexture.Width * particleColorsTexture.Height];
            particleColorsTexture.GetData(colors);
            //ParticleScaler = new ParticleEngine_Scaler(.49f, .14f, 49, EmissionDuration);
        }

        //--- Responsive Object collision with other solid object
        public ParticleEngine_Basic(Texture2D targetTexture, List<Texture2D> shapeTextures, Rectangle targetArea)
            : base(shapeTextures)
        {
            this.EngineType = ParticleEngineType.ObjectExplosion;
            this.Area = targetArea;
            random = Game2x4.rnd;
            emissionCountDown = 0;
            EmissionDuration = 199;
            AmountOfParticlesGeneratedInEachUpdate = Area.Width > 49 ? 53 : 32;//--- TEMP;
            this.particleColorsTexture = targetTexture;
            colors = new Color[particleColorsTexture.Width * particleColorsTexture.Height];
            particleColorsTexture.GetData(colors);
            colors = colors.Where(c => c.A != 0).ToArray();
        }

        //--- Bullet collision with solid objets - Level.Update() PLAYER PROJECTILES
        public ParticleEngine_Basic(Color[] textureColors, List<Texture2D> shapeTextures, Rectangle targetArea)
            : base(shapeTextures)
        {
            this.EngineType = ParticleEngineType.ObjectExplosion;
            this.Area = targetArea;
            random = Game2x4.rnd;
            emissionCountDown = 0;
            EmissionDuration = 221;
            AmountOfParticlesGeneratedInEachUpdate = Area.Width > 49 ? 49 : 30;//--- TEMP;
            colors = textureColors.Where(c => c.A != 0).ToArray();
        }

        public override void Update(GameTime gameTime)
        {
            TrackTarget();

            if (emissionCountDown <= EmissionDuration)
            {
                emissionCountDown += gameTime.ElapsedGameTime.Milliseconds;

                for (int i = 0; i < AmountOfParticlesGeneratedInEachUpdate; i++)
                    Particles.Add(GenerateNewParticle());
            }

            for (int i = 0; i < Particles.Count; i++)
            {
                Particle particle = Particles[i];
                particle.Update(gameTime);
                ParticleScaler.Scale(particle, EmissionDuration);
                particle.Fade = ParticleFader.Fade(particle, EmissionDuration);
                particle.Color = new Color(particle.Color.R, particle.Color.G, particle.Color.B, particle.Fade);

                if (particle.CurrentLifeTime > EmissionDuration * 2)//--- Oh Dude! Check
                {
                    Particles.RemoveAt(i);
                    i--;
                }
            }
        }

        public override void Draw(SpriteBatch spriteBatch)
        {
            //spriteBatch.Begin();
            for (int index = 0; index < Particles.Count; index++)
            {
                Particles[index].Draw(spriteBatch);
            }
            //spriteBatch.End();
        }

        private Particle GenerateNewParticle()
        {
            Color color = new Color();
            Vector2 position = new Vector2();
            Vector2 velocity = new Vector2();
            Texture2D texture;
            float angle = 0;
            float angularVelocity = 0.1f * (float)(random.NextDouble() * 2 - 1);
            float scale;
            int lifeTime;
            int maxLife;
            int minLife;

            switch (EngineType)
            {
                case ParticleEngineType.First:
                    color = colors[(random.Next(0, particleColorsTexture.Height) * particleColorsTexture.Width) + random.Next(0, particleColorsTexture.Width)];

                    position = new Vector2(random.Next((int)Position.X - 1, (int)Position.X + 1), random.Next((int)Position.Y - 21, (int)Position.Y + 21));
                    velocity = new Vector2(1.5f * (float)(random.NextDouble() * 2 - 1), 2f * (float)(random.NextDouble() * 2 - 1));
                    texture = ParticleShapeTextures[random.Next(ParticleShapeTextures.Count)];
                    scale = (float)random.NextDouble();
                    minLife = 21;
                    maxLife = 53;
                    break;
                case ParticleEngineType.Second:
                    color = colors[(random.Next(0, particleColorsTexture.Height) * particleColorsTexture.Width) + random.Next(0, particleColorsTexture.Width)];

                    //--- Rectangle surrounding source X(-5, 5) and Y(-10, 10)
                    position = new Vector2(random.Next((int)Position.X - 5, (int)Position.X + 5), random.Next((int)Position.Y - 10, (int)Position.Y + 10));
                    velocity = new Vector2(1f * (float)(random.NextDouble() * 2 - 1), 1f * (float)(random.NextDouble() * 2 - 1));
                    texture = ParticleShapeTextures[4];
                    scale = (float)random.NextDouble();
                    minLife = 21;
                    maxLife = 30;
                    break;
                case ParticleEngineType.Third:
                    color = colors[(random.Next(0, particleColorsTexture.Height) * particleColorsTexture.Width) + random.Next(0, particleColorsTexture.Width)];

                    position = new Vector2(random.Next((int)Position.X - 3, (int)Position.X + 3), random.Next((int)Position.Y - 14, (int)Position.Y + 14));
                    //position = sourceLocation;
                    velocity = new Vector2(.9f * (float)(random.NextDouble() * 2 - 1), 1.3f * (float)(random.NextDouble() * 2 - 1));
                    int[] texturesIndices = new int[] { 0, 3, 4, 5 };
                    texture = ParticleShapeTextures[texturesIndices[random.Next(0, texturesIndices.Count())]];
                    scale = (float)random.NextDouble();
                    minLife = 12;
                    maxLife = 53;
                    break;
                case ParticleEngineType.Fourth:
                    color = colors[(random.Next(0, particleColorsTexture.Height) * particleColorsTexture.Width) + random.Next(0, particleColorsTexture.Width)];

                    position = new Vector2(random.Next((int)Position.X - 1, (int)Position.X + 1), random.Next((int)Position.Y - 12, (int)Position.Y + 12));
                    velocity = new Vector2(.5f * (float)(random.NextDouble() * 2 - 1), 1f * (float)(random.NextDouble() * 2 - 1));
                    texture = ParticleShapeTextures[5];
                    //float[] scaleIndices = new float[] { .1f, .12f, .17f, .21f, .23f };
                    //scale = scaleIndices[random.Next(0, scaleIndices.Count())];
                    scale = Math.Min((float)random.NextDouble(), 0.3f);
                    minLife = 30;
                    maxLife = 133;
                    break;
                case ParticleEngineType.ObjectExplosion:
                    color = colors[(random.Next(0, colors.Count() - 1))];

                    position = new Vector2(random.Next((int)Area.X - 1, (int)Area.Right + 1), random.Next((int)Area.Y - 12, (int)Area.Bottom + 12));
                    velocity = new Vector2(.5f * (float)(random.NextDouble() * 2 - 1), 1f * (float)(random.NextDouble() * 2));
                    texture = ParticleShapeTextures[random.Next(ParticleShapeTextures.Count)];
                    float scaleMax = Area.Width > 49 ? .49f : .21f;//--- TEMP1
                    scale = Math.Min((float)random.NextDouble(), scaleMax);
                    minLife = 30;
                    maxLife = 133;
                    break;
                default:
                    color = colors[(random.Next(0, particleColorsTexture.Height) * particleColorsTexture.Width) + random.Next(0, particleColorsTexture.Width)];

                    position = new Vector2(random.Next((int)Position.X - 1, (int)Position.X + 1), random.Next((int)Position.Y - 21, (int)Position.Y + 21));
                    velocity = new Vector2(1.5f * (float)(random.NextDouble() * 2 - 1), 2f * (float)(random.NextDouble() * 2 - 1));
                    texture = ParticleShapeTextures[random.Next(ParticleShapeTextures.Count)];
                    scale = (float)random.NextDouble();
                    minLife = 21;
                    maxLife = 53;
                    break;
            }
            lifeTime = random.Next(minLife, maxLife);
            return new Particle(texture, position, velocity, angle, angularVelocity, color, scale, lifeTime);
        }





    }//---
}
