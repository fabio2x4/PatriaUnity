using System;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;


namespace PMGuanabo2x4
{
    /// <summary>
    /// Class draws textures at the top of the screen ( Y = 0 )
    /// </summary>
    public class TopLayer : Layer
    {
        public TopLayer(Texture2D[] textures, float scrollRate, float scale = 1.0f)
            : base(textures, scrollRate, scale)
        {
        }

        public override void Draw(SpriteBatch spriteBatch, float cameraPosition, float cameraY = 0.0f)
        {
            float y = (-cameraY * ScrollRate) - Lift;
            DrawRow(spriteBatch, cameraPosition, texture => y);
        }

    }
}
