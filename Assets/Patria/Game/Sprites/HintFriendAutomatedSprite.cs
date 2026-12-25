using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;

namespace PMGuanabo2x4.Sprites
{
    public class HintFriendAutomatedSprite : AutomatedSprite
    {
        private const int playLevelSoundDelay = 1999;

        /// <summary>
        /// How close the player must be for the hint to play.
        /// </summary>
        private const float HearingRange = 100f;

        /// <summary>
        /// Vertical tolerance, so the hint does not fire from a ledge above the actor.
        /// </summary>
        private const float VerticalSlack = 40f;

        private int playLevelSoundCounter = 0;

        public HintFriendAutomatedSprite(Texture2D textureImage, Vector2 position, Point frameSize, int collisionOffset, Point currentFrame, Point sheetSize, Vector2 speed, int millisecondsPerFrame, string collisionCueName, float scale, UserControlledSprite player, Level level)
            : base(textureImage, position, frameSize, collisionOffset, currentFrame, sheetSize, speed, millisecondsPerFrame, collisionCueName, scale, player, level)
        {
        }

        public override void Update(GameTime gameTime, Rectangle clientBounds)
        {
            this.EnforcePhysics(gameTime);
            this.InteractWithPlayer(gameTime);
            base.Update(gameTime, clientBounds);
        }

        private void InteractWithPlayer(GameTime gameTime)
        {
            // step 1 - cammy
            if (IsPlayerWithin(HearingRange, VerticalSlack))
            {
                if (playLevelSoundCounter <= 0)
                {
                    Game2x4.PlayCue("LoisWTH");
                    playLevelSoundCounter = playLevelSoundDelay;
                }
                else
                {
                    // Counts down only while in range, so the line repeats on each approach.
                    playLevelSoundCounter -= gameTime.ElapsedGameTime.Milliseconds;
                }
            }
            else if (playLevelSoundCounter > 0)
            {
                playLevelSoundCounter = 0;
            }
        }
    }
}
