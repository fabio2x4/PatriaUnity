using System.Linq;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Sprites;

namespace PMGuanabo2x4
{
    public class ResponsiveObject : StillObject
    {
        private int waitToResponseDelay = 999;
        private int waitCountDown;
        public Vector2 Speed;
        public bool ActivePhase1;
        public bool ActivePhase2;
        private string CueNameStage1 = "HT017DK";
        private string CueNameStage4 = "HT005MK3";
        private Level Level;
        ObjectStage Stage;
        int shatterOpacity = 0;

        public ResponsiveObject(Texture2D textureImage, Vector2 position, float scale, UserControlledSprite player, Level level)
            : base(textureImage, position, scale, player)
        {
            this.Level = level;
            ActiveInScreen = true;
            Stage = ObjectStage.Asleep;
        }

        public override void Update(GameTime gameTime)
        {
            if (SpriteIsAbove && Stage == ObjectStage.Asleep)
            {
                Stage = ObjectStage.Stage1;
            }

            else if (Stage == ObjectStage.Stage1)
            {
                Game2x4.PlayCue(CueNameStage1);
                Stage = ObjectStage.Stage2;
                waitCountDown = waitToResponseDelay;
                shatterOpacity = 0;
            }
            else if (Stage == ObjectStage.Stage2)
            {
                if (waitCountDown > 0)
                {
                    waitCountDown -= gameTime.ElapsedGameTime.Milliseconds;
                }

                if (waitCountDown <= 0)
                {
                    if (SpriteIsAbove)
                    {
                        Stage = ObjectStage.Stage3;
                    }
                    else
                    {
                        Stage = ObjectStage.Asleep;
                    }
                }
                if (shatterOpacity < 255)
                {
                    shatterOpacity += 5;
                }
            }
            else if (Stage == ObjectStage.Stage3)
            {
                position.Y += 5;

                //--- this Asks 4 collision rectangle rather than Handle common collision !!!
                if (Level.StillObjects.Where(o => o.ActiveInScreen && o.Position.X != position.X /*Oh Dude! Find a way to self exclude*/).Any(o => o.CollisionRectangle.Intersects(CollisionRectangle)))
                {
                    Stage = ObjectStage.Stage4;
                }

                else if (Position.Y > Game2x4.ClientBounds.Bottom)
                {
                    Stage = ObjectStage.Dead;
                    Broken = true;
                }
            }
            else if (Stage == ObjectStage.Stage4)
            {
                Level.ParticleEngines.Add(Level.ParticleEngineBuilder.CreateExplosionEngine(textureImage, CollisionRectangle));
                Game2x4.PlayCue(CueNameStage4);
                Stage = ObjectStage.Dead;
                Broken = true;
                waitCountDown = 0;
            }
        }

        public override void Draw(GameTime gameTime, SpriteBatch spriteBatch)
        {
            if (Stage == ObjectStage.Stage2 || Stage == ObjectStage.Stage3)
            {
                spriteBatch.Draw(Level.CommonTextures.ShatteredObject_B, CollisionRectangle, null, new Color(255, 255, 255, shatterOpacity), 0, Vector2.Zero, SpriteEffects.None, 0);
            }

            base.Draw(gameTime, spriteBatch);
        }
    }
}
