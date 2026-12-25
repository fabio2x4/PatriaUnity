using System;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Content;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Models;

namespace PMGuanabo2x4.Services.Presentation
{
    /// <summary>The schooner Brothers out of Montecristi at night, 1 April 1895: her drawing riding the swell under sail.</summary>
    public sealed class SailingPicture : IScenePicture
    {
        private const float SeaY = 560.0f;
        private const float Speed = 46.0f;
        private const float SternX = 380.0f;

        //--- Her picture's waterline row and the hull's length along it (tools/ballpen/harbor.py).
        private const float Waterline = 506.0f;
        private const float HullFrom = 40.0f;
        private const float HullLength = 540.0f;
        private const float SkyY = -150.0f;

        private readonly Texture2D sky;
        private readonly Texture2D schooner;
        private readonly WaterObject sea;
        private readonly WaterObject[] seas;

        private float travel;
        private float angle;
        private Vector2 centre;

        public SailingPicture(ContentManager content)
        {
            sky = content.Load<Texture2D>(Level.LayerAsset("0010", "Layer0_0"));
            schooner = content.Load<Texture2D>(@"Images\BP607BROTHERS");

            //--- The water's painter draws with the shared flat texture, which a chapter makes; a scene may come first.
            if (CommonTextures.EmptyTexture4Line == null || CommonTextures.EmptyTexture4Line.IsDisposed)
            {
                CommonTextures.EmptyTexture4Line = new Texture2D(schooner.GraphicsDevice, 1, 1, false, SurfaceFormat.Color);
                CommonTextures.EmptyTexture4Line.SetData(new[] { Color.White });
            }

            sea = new WaterObject(CommonTextures.EmptyTexture4Line, new WaterObjectModel { Position = new Point(0, (int)SeaY), Size = new Point(Game2x4.DesignWidth + 128, 768 - (int)SeaY + 40),
                Swell = 8.0f, Look = "Clear", Shallow = "#1E4A58", Deep = "#081A1E", SeeDepth = 120.0f, Face = 34.0f, Reflect = 0.7f, Foam = 0.6f }, null, null);
            seas = new[] { sea };
        }

        public void Signal(string name)
        {
        }

        public void Update(GameTime gameTime)
        {
            travel += Speed * (float)gameTime.ElapsedGameTime.TotalSeconds;

            //--- The sea is a window that moves with her; its columns stay on their world grid.
            sea.Position = new Vector2(travel - 64.0f, SeaY);
            sea.Update(gameTime);

            //--- She rides the drawn surface at stern and bow, so she pitches with the swell under her.
            float stern = sea.SurfaceAt(travel + SternX);
            float bow = sea.SurfaceAt(travel + SternX + HullLength);
            angle = (float)Math.Atan2(bow - stern, HullLength);
            centre = new Vector2(SternX + (HullLength / 2.0f), ((stern + bow) / 2.0f) + 4.0f);
        }

        public void Draw(SpriteBatch spriteBatch, Rectangle view, Vector2 shake)
        {
            spriteBatch.Begin(SpriteSortMode.Deferred, null, SamplerState.LinearClamp, null, null, null, Matrix.CreateTranslation(shake.X, shake.Y, 0.0f) * VirtualScreen.Frame);

            //--- The night sky with the far coast along it, barely moving.
            float skyX = -((travel * 0.12f) % sky.Width);
            spriteBatch.Draw(sky, new Vector2(skyX, SkyY), Color.White);
            spriteBatch.Draw(sky, new Vector2(skyX + sky.Width, SkyY), Color.White);

            //--- Dimmed a little, as white sails are at night.
            spriteBatch.Draw(schooner, centre, null, new Color(190, 196, 214), angle, new Vector2(HullFrom + (HullLength / 2.0f), Waterline), 1.0f, SpriteEffects.None, 0.0f);

            //--- The sea last, so her bottom is seen in it.
            spriteBatch.End();

            if (Game2x4.Water != null)
            {
                Game2x4.Water.Draw(spriteBatch.GraphicsDevice, spriteBatch, seas, new Vector2(shake.X - travel, shake.Y), 0.0f);
                return;
            }

            spriteBatch.Begin(SpriteSortMode.Deferred, null, SamplerState.PointClamp, null, null, null, Matrix.CreateTranslation(shake.X - travel, shake.Y, 0.0f) * VirtualScreen.Frame);
            sea.Draw(null, spriteBatch);
            spriteBatch.End();
        }
    }
}
