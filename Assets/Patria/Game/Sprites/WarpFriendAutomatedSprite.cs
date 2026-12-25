using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;

namespace PMGuanabo2x4.Sprites
{
    public class WarpFriendAutomatedSprite : AutomatedSprite
    {
        private const int playLevelSoundDelay = 1999;
        private const int endLevelDelay = 1999;

        /// <summary>
        /// How close the player must stand to end the level.
        /// </summary>
        private const float ReachRange = 100f;

        /// <summary>
        /// Vertical tolerance, so a jump beside the actor still counts but a ledge above does not.
        /// </summary>
        private const float VerticalSlack = 40f;
        private int playLevelSoundCounter;
        private int endLevelCounter;

        public WarpFriendAutomatedSprite(Texture2D textureImage, Vector2 position, Point frameSize, int collisionOffset, Point currentFrame, Point sheetSize, Vector2 speed, int millisecondsPerFrame, string collisionCueName, float scale, UserControlledSprite player, Level level)
            : base(textureImage, position, frameSize, collisionOffset, currentFrame, sheetSize, speed, millisecondsPerFrame, collisionCueName, scale, player, level)
        {
            this.playLevelSoundCounter = 0;
            this.endLevelCounter = endLevelDelay;
        }

        public override void Update(GameTime gameTime, Rectangle clientBounds)
        {
            this.EnforcePhysics(gameTime);
            this.InteractWithPlayer(gameTime);
            base.Update(gameTime, clientBounds);
        }

        private void InteractWithPlayer(GameTime gameTime)
        {
            // final step - orchid
            if (IsPlayerWithin(ReachRange, VerticalSlack))
            {
                if (playLevelSoundCounter <= 0)
                {
                    Game2x4.PlayCue("Yolandi");
                    playLevelSoundCounter = playLevelSoundDelay;
                    this.player.TransitionToState(SpriteState.Win);
                }
                //else if (playLevelSoundCounter > 0)
                //{
                //    playLevelSoundCounter -= gameTime.ElapsedGameTime.Milliseconds;// decreasing counter only when in range
                //}

                if (endLevelCounter <= 0)
                {
                    endLevelCounter = endLevelDelay;
                    this.player.TransitionToState(SpriteState.Warp);
                }
                else if (endLevelCounter > 0)
                {
                    endLevelCounter -= gameTime.ElapsedGameTime.Milliseconds;// decreasing counter only when in range
                }
            }
            else if (endLevelCounter != endLevelDelay)
            {
                endLevelCounter = endLevelDelay;
            }
            else if (playLevelSoundCounter > 0)
            {
                playLevelSoundCounter = 0;
            }
        }
    }
}
