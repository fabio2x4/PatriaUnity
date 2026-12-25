using System;
using System.Collections.Generic;
using System.Linq;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Audio;
using Microsoft.Xna.Framework.Content;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Services.Presentation;
using Microsoft.Xna.Framework.Input;
using Microsoft.Xna.Framework.Media;


namespace PMGuanabo2x4.Particles
{
    /// <summary>
    /// This is a game component that implements IUpdateable.
    /// </summary>
    public class ParticleGameComponent : DrawableGameComponent
    {
        private SpriteBatch spriteBatch;
        public List<ParticleEngine_Emitter> particleEngineEmitterList;
        //public List<ParticleEngine_Basic> particleEngineBasicList;        

        public ParticleGameComponent(Game game)
            : base(game)
        {
            // TODO: Construct any child components here
        }

        /// <summary>
        /// Allows the game component to perform any initialization it needs to before starting
        /// to run.  This is where it can query for any required services and load content.
        /// </summary>
        public override void Initialize()
        {
            particleEngineEmitterList = new List<ParticleEngine_Emitter>();
            //particleEngineBasicList = new List<ParticleEngine_Basic>();

            base.Initialize();
        }

        protected override void LoadContent()
        {
            // Create a new SpriteBatch, which can be used to draw textures.
            spriteBatch = new SpriteBatch(Game.GraphicsDevice);

            base.LoadContent();
        }

        protected override void UnloadContent()
        {
            base.UnloadContent();
        }

        /// <summary>
        /// Allows the game component to update itself.
        /// </summary>
        /// <param name="gameTime">Provides a snapshot of timing values.</param>
        public override void Update(GameTime gameTime)
        {
            foreach (ParticleEngine_Emitter emitter in particleEngineEmitterList)
            {
                emitter.Update(gameTime);
            }

            //for (int i = 0; i < particleEngineBasicList.Count; ++i)
            //{
            //    particleEngineBasicList[i].Update(gameTime);
            //    //--- If explosion is finished, obliterate it
            //    if (particleEngineBasicList[i].IsDead)
            //    {
            //        particleEngineBasicList.RemoveAt(i);
            //        --i;
            //    }
            //}

            base.Update(gameTime);
        }

        public override void Draw(GameTime gameTime)
        {
            spriteBatch.Begin(transformMatrix: VirtualScreen.Frame);

            foreach (ParticleEngine_Emitter emitter in particleEngineEmitterList)
            {                
                emitter.Draw(spriteBatch);                
            }
            //foreach (ParticleEngine_Basic basic in particleEngineBasicList)
            //{            
            //    basic.Draw(spriteBatch);
            //}

            spriteBatch.End();

            base.Draw(gameTime);
        }
    }
}
