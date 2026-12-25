using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;

namespace PMGuanabo2x4.Sprites
{
    class StillSprite : Sprite
    {
        UserControlledSprite player;

        public StillSprite(Texture2D textureImage, Vector2 position, Point frameSize, int collisionOffset, Point currentFrame, Point sheetSize, int millisecondsPerFrame, float scale, UserControlledSprite player)
            : base(textureImage, position, frameSize, collisionOffset, currentFrame, sheetSize, Vector2.Zero, millisecondsPerFrame, null, 0, scale)
        {
            this.player = player;
        }

        public StillSprite(Texture2D textureImage, Vector2 position, Point frameSize, int collisionOffset, Point currentFrame, Point sheetSize, int millisecondsPerFrame, float scale)
            : base(textureImage, position, frameSize, collisionOffset, currentFrame, sheetSize, Vector2.Zero, millisecondsPerFrame, null, 0, scale) { }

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
            if (player != null)
            {
                if (CollisionRectangle.Center.X >= player.CollisionRectangle.Center.X)
                {
                    Velocity.X = 0.1f;
                }
                else
                {
                    Velocity.X = -0.1f;
                }
            }

            base.Update(gameTime, clientBounds);
        }

    }
}
