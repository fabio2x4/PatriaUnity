using System;
using System.Collections.Generic;
using System.Linq;
using System.Text;
using Microsoft.Xna.Framework.Graphics;
using Microsoft.Xna.Framework;

namespace PMGuanabo2x4.Particles
{
    public class Particle
    {
        public Texture2D Texture4ParticleShape { get; set; }//--- Particle shape
        public Vector2 Position { get; set; }
        public Vector2 Velocity { get; set; }
        public float Rotation { get; set; }
        public float AngularVelocity { get; set; }//--- The speed that the angle is changing
        public Color Color { get; set; }
        public float Scale { get; set; }

        /// <summary>Per-axis multiplier on <see cref="Scale"/>. One by one unless an engine says otherwise.</summary>
        public Vector2 Stretch { get; set; } = Vector2.One;

        //private Rectangle sourceRectangle;
        public Vector2 Origin;

        public int Fade { get; set; }
        public int InitialOpacity { get; private set; }
        public float CurrentLifeTime { get; set; }

        public Particle(Texture2D texture, Vector2 position, Vector2 velocity, float angle, float angularVelocity, Color color, float scale, int lifeTime)
        {
            Texture4ParticleShape = texture;
            Position = position;
            Velocity = velocity;
            Rotation = angle;
            AngularVelocity = angularVelocity;
            Color = color;
            Scale = scale;
            CurrentLifeTime = lifeTime;
            //sourceRectangle = new Rectangle(0, 0, Texture4ParticleShape.Width, Texture4ParticleShape.Height);
            Origin = new Vector2(Texture4ParticleShape.Width / 2, Texture4ParticleShape.Height / 2);
            InitialOpacity = Fade = 255;//--- Full Color
        }

        public Particle(Texture2D texture, Vector2 position, Vector2 velocity, float rotation, float rotationSpeed, int opacity)
        {
            Texture4ParticleShape = texture;
            Position = position;
            Velocity = velocity;
            CurrentLifeTime = 0;
            Rotation = rotation;
            AngularVelocity = rotationSpeed;
            Origin = new Vector2((float)texture.Width / 2, (float)texture.Height / 2);
            Scale = 1.0f;
            Fade = opacity;
            InitialOpacity = opacity;
            Color = new Color(Fade, Fade, Fade, Fade);
        }

        public void Update(GameTime gameTime)
        {
            CurrentLifeTime += gameTime.ElapsedGameTime.Milliseconds;
            Position += Velocity;
            Rotation += AngularVelocity;            
        }

        public void Draw(SpriteBatch spriteBatch)
        {
            spriteBatch.Draw(Texture4ParticleShape, Position, null, Color, Rotation, Origin, Scale * Stretch, SpriteEffects.None, Depths.Loose());
        }


    }//---
}
