using System;
using System.Collections.Generic;
using System.Linq;
using System.Text;
using Microsoft.Xna.Framework.Graphics;
using Microsoft.Xna.Framework.Content;
using Microsoft.Xna.Framework;

namespace PMGuanabo2x4
{
    public class CommonTextures
    {
        public Texture2D ShatteredObject_A;
        public Texture2D ShatteredObject_B;
        public static Texture2D EmptyTexture4Line;

        public CommonTextures(ContentManager content, GraphicsDevice GraphicsDevice)
        {
            this.ShatteredObject_A = content.Load<Texture2D>(@"Images\0004CM\MSK001");
            this.ShatteredObject_B = content.Load<Texture2D>(@"Images\0004CM\MSK002");

            //--- Shared manager, so the static outlives no texture: a blow taken, then nearly gone.
            StillObject.CrackPlates = new[] { content.Load<Texture2D>(@"Images\PR018CRACK1"), content.Load<Texture2D>(@"Images\PR019CRACK2") };

            //--- Static, so a new level used to build another one and abandon the last without disposing it.
            if (EmptyTexture4Line == null || EmptyTexture4Line.IsDisposed)
            {
                EmptyTexture4Line = new Texture2D(GraphicsDevice, 1, 1, false, SurfaceFormat.Color);
                EmptyTexture4Line.SetData(new[] { Color.White });
            }
        }

        /// <summary>Deliberately empty: these masks belong to the shared manager, so disposing them here would blank the next level.</summary>
        public void UnloadContent()
        {
        }
    }
}
