using System;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;

namespace PMGuanabo2x4
{
    /// <summary>
    /// Class draws textures at the bottom of the screen ( Y - Textures Height )
    /// </summary>
    public class BottomLayer : Layer
    {
        public BottomLayer(Texture2D[] textures, float scrollRate, float scale = 1.0f)
            : base(textures, scrollRate, scale)
        {
        }

        public override void Draw(SpriteBatch spriteBatch, float cameraPosition, float cameraY = 0.0f)
        {
            //--- Its foot held under the frame, so the strip's cut edge never rises into the view; each tile stands on its own foot.
            float foot = Game2x4.ClientBounds.Height + Below - Rise(cameraY, ScrollRate, Below);
            DrawRow(spriteBatch, cameraPosition, texture => foot - (float)Math.Round(texture.Height * Scale));
        }

    }
}
