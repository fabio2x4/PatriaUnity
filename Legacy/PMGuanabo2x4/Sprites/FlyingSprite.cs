using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;

namespace PMGuanabo2x4.Sprites
{
    class FlyingSprite : Sprite
    {
        private bool changeAltitude;
        Vector2 previusPosition;

        //--- Neutral
        public FlyingSprite(Texture2D textureImage, Vector2 position, Point frameSize, int collisionOffset, Point currentFrame, Point sheetSize, Vector2 speed, int millisecondsPerFrame, string collisionCueName, float scale)
            : base(textureImage, position, frameSize, collisionOffset, currentFrame, sheetSize, speed, millisecondsPerFrame, collisionCueName, 0, scale)
        {        
            previusPosition = position;
            switch (Game2x4.rnd.Next(2))
            {
                case 0:
                    changeAltitude = false;
                    break;
                case 1:
                    changeAltitude = true;
                    break;
            }
        }

        //--- Player Projectiles
        public FlyingSprite(Texture2D textureImage, Vector2 position, Point frameSize, int collisionOffset, Point currentFrame, Point sheetSize, Vector2 speed, int millisecondsPerFrame, float scale, string Name = "")
            : base(textureImage, position, frameSize, collisionOffset, currentFrame, sheetSize, speed, millisecondsPerFrame, null, 0, scale)
        {
            base.SpriteName = Name;            
        }

        public override Vector2 Direction
        {
            get { return Velocity; }
        }

        public float Scale
        {
            get { return scale; }
        }    

        public override void Update(GameTime gameTime, Rectangle clientBounds)
        {
            position += Velocity;

            if (changeAltitude)
            {
                if (previusPosition.Y > 150)
                    position.Y -= .53f;
                else if(position.Y <= 299)
                    position.Y += .53f;
            }

            base.Update(gameTime, clientBounds);
        }

    }
}
