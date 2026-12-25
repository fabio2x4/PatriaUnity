using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Services;

namespace PMGuanabo2x4
{
    /// <summary>The options page: two volumes, full screen, the language, and the way back. Up and down choose, left and right change.</summary>
    public sealed class OptionsMenu
    {
        private const int Music = 0;
        private const int Effects = 1;
        private const int FullScreen = 2;
        private const int Language = 3;
        private const int Back = 4;
        private const int Rows = 5;

        private static string Label(int row)
        {
            return row == Music ? Strings.Music
                : row == Effects ? Strings.Effects
                : row == FullScreen ? Strings.FullScreen
                : row == Language ? Strings.LanguageLabel
                : Strings.OptionsBack;
        }

        private static readonly Color Paper = new Color(239, 231, 214);
        private static readonly Color Rojo = new Color(179, 47, 38);

        private const float Leading = 50.0f;

        private int selected;

        /// <summary>Set when full screen was switched here, for the game to carry out.</summary>
        public bool FullScreenChanged { get; set; }

        public void Reset()
        {
            selected = 0;
        }

        /// <summary>True when the page should close. Every change is in force and saved at once.</summary>
        public bool Update()
        {
            if (Controls.Pressed(Act.Down))
            {
                selected = (selected + 1) % Rows;
            }
            else if (Controls.Pressed(Act.Up))
            {
                selected = (selected + Rows - 1) % Rows;
            }

            int step = Controls.Pressed(Act.Right) ? 1 : Controls.Pressed(Act.Left) ? -1 : 0;
            bool confirm = Controls.Pressed(Act.Confirm);
            Settings settings = Settings.Current;

            if (selected == Music && step != 0)
            {
                settings.MusicVolume = MathHelper.Clamp(settings.MusicVolume + step, 0, Settings.VolumeSteps);
                Changed();
            }
            else if (selected == Effects && step != 0)
            {
                settings.EffectsVolume = MathHelper.Clamp(settings.EffectsVolume + step, 0, Settings.VolumeSteps);
                Changed();
                Game2x4.PlayCue("Jump");
            }
            else if (selected == FullScreen && (step != 0 || confirm))
            {
                settings.FullScreen = !settings.FullScreen;
                FullScreenChanged = true;
                Changed();
            }
            else if (selected == Language && (step != 0 || confirm))
            {
                settings.Language = Strings.Language == Strings.Spanish ? Strings.English : Strings.Spanish;
                Strings.Use(settings.Language);
                Changed();
            }

            return selected == Back && confirm;
        }

        private static void Changed()
        {
            Settings.ApplyVolumes();
            Settings.Save();
        }

        /// <summary>Labels to the left of the centre, what each is set to on the right, the chosen row in full papel with the rojo bar.</summary>
        public void Draw(SpriteBatch spriteBatch, SpriteFont font, Texture2D flat, Vector2 centre, float scale)
        {
            Vector2 heading = font.MeasureString(Strings.Options);
            spriteBatch.DrawString(font, Strings.Options, new Vector2((int)(centre.X - (heading.X / 2.0f)), (int)(centre.Y - 190)), Paper);

            float top = centre.Y - ((Rows - 1) * Leading * scale * 0.5f);
            Settings settings = Settings.Current;

            for (int i = 0; i < Rows; i++)
            {
                Color colour = i == selected ? Paper : Paper * 0.5f;
                Vector2 size = font.MeasureString(Label(i)) * scale;
                int y = (int)(top + (i * Leading * scale));
                bool alone = i == Back;
                Vector2 at = new Vector2((int)(alone ? centre.X - (size.X / 2.0f) : centre.X - 30 - size.X), (int)(y - (size.Y / 2.0f)));

                if (i == selected)
                {
                    spriteBatch.Draw(flat, new Rectangle((int)at.X - 26, (int)(at.Y + (size.Y * 0.2f)), 10, (int)(size.Y * 0.6f)), Rojo);
                }

                spriteBatch.DrawString(font, Label(i), at, colour, 0.0f, Vector2.Zero, scale, SpriteEffects.None, 0.0f);

                if (i == Music || i == Effects)
                {
                    DrawVolume(spriteBatch, flat, (int)centre.X + 30, y, i == Music ? settings.MusicVolume : settings.EffectsVolume, colour);
                }
                else if (i == FullScreen || i == Language)
                {
                    string value = i == Language ? Strings.LanguageName : settings.FullScreen ? Strings.On : Strings.Off;
                    Vector2 valueSize = font.MeasureString(value) * scale;
                    spriteBatch.DrawString(font, value, new Vector2((int)centre.X + 30, (int)(y - (valueSize.Y / 2.0f))), colour, 0.0f, Vector2.Zero, scale, SpriteEffects.None, 0.0f);
                }
            }
        }

        /// <summary>Ten bars, the ones up to the volume solid and the rest faint.</summary>
        private static void DrawVolume(SpriteBatch spriteBatch, Texture2D flat, int x, int y, int volume, Color colour)
        {
            for (int i = 0; i < Settings.VolumeSteps; i++)
            {
                spriteBatch.Draw(flat, new Rectangle(x + (i * 16), y - 14, 10, 22), i < volume ? colour : colour * 0.25f);
            }
        }
    }
}
