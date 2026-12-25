using System;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Content;
using Microsoft.Xna.Framework.Graphics;

namespace PMGuanabo2x4.Services.Presentation
{
    /// <summary>The closing poster (2026-12-04): the three riders of La Mejorana printed as an ICAIC poster in greens, plate by plate, each
    /// ink pulled across the paper by a squeegee from left to right, a hair out of register as a hand print is (tools/title/poster.py).</summary>
    public sealed class PosterPicture : IScenePicture
    {
        private const string Prefix = @"Images\BP1390POSTER";
        private const int Plates = 7;

        //--- When the first pull starts, how long a pull takes, the pause between two.
        private const float First = 0.8f;
        private const float Pull = 1.15f;
        private const float Between = 0.4f;

        private static readonly Color Paper = new Color(239, 231, 214);
        private static readonly Vector2[] Register = { new Vector2(0.0f, 0.0f), new Vector2(1.2f, -0.6f), new Vector2(-0.8f, 0.9f), new Vector2(0.6f, 1.1f),
                                                       new Vector2(-1.1f, -0.4f), new Vector2(1.4f, 0.5f), new Vector2(-0.3f, -0.9f) };

        private readonly Texture2D[] plates = new Texture2D[Plates];
        private readonly Texture2D pixel;
        private float clock;

        public PosterPicture(ContentManager content)
        {
            for (int i = 0; i < Plates; i++)
            {
                plates[i] = content.Load<Texture2D>(Prefix + i);
            }
            pixel = new Texture2D(plates[0].GraphicsDevice, 1, 1, false, SurfaceFormat.Color);
            pixel.SetData(new[] { Color.White });
        }

        public void Signal(string name)
        {
        }

        public void Update(GameTime gameTime)
        {
            clock += (float)gameTime.ElapsedGameTime.TotalSeconds;
        }

        public void Draw(SpriteBatch spriteBatch, Rectangle view, Vector2 shake)
        {
            float w = Game2x4.DesignWidth, h = 768.0f;
            spriteBatch.Begin(SpriteSortMode.Deferred, null, SamplerState.LinearClamp, null, null, null, Matrix.CreateTranslation(shake.X, shake.Y, 0.0f) * VirtualScreen.Frame);
            spriteBatch.Draw(pixel, new Rectangle(-20, -20, (int)w + 40, (int)h + 40), Paper);
            for (int i = 0; i < Plates; i++)
            {
                float t = (clock - First - (i * (Pull + Between))) / Pull;
                if (t <= 0.0f)
                {
                    break;
                }
                //--- Pulled as far as the squeegee has gone, a soft edge where the ink thins off its blade.
                float edge = MathHelper.Clamp(t, 0.0f, 1.0f) * (w + 60.0f);
                Texture2D plate = plates[i];
                float k = plate.Width / w;
                int across = (int)Math.Min(w, edge);
                if (across > 0)
                {
                    spriteBatch.Draw(plate, new Rectangle((int)Register[i].X, (int)Register[i].Y, across, (int)h), new Rectangle(0, 0, (int)(across * k), plate.Height), Color.White);
                }
                if (t < 1.0f)
                {
                    //--- The squeegee: its rubber blade a dark bar riding the ink's edge.
                    spriteBatch.Draw(pixel, new Rectangle((int)edge - 6, -10, 12, (int)h + 20), new Color(40, 36, 32) * 0.85f);
                    spriteBatch.Draw(pixel, new Rectangle((int)edge - 14, -10, 8, (int)h + 20), new Color(120, 110, 96) * 0.5f);
                }
            }
            spriteBatch.End();
        }
    }
}
