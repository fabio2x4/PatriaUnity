using System.Collections.Generic;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;

namespace PMGuanabo2x4
{
    /// <summary>A short vertical list of choices, moved with the arrows and taken with Enter or Space. The pause menu and the title list are both one.</summary>
    public sealed class MenuList
    {
        private readonly List<System.Func<string>> labels = new List<System.Func<string>>();
        private readonly List<string> actions = new List<string>();
        private int selected;

        private static readonly Color Paper = new Color(239, 231, 214);
        private static readonly Color Rojo = new Color(179, 47, 38);

        /// <summary>Pixels between the tops of two lines, before the font's scale.</summary>
        private const float Leading = 42.0f;

        public int Count { get { return labels.Count; } }

        /// <summary>Adds a line: what the player reads, asked for each time so a change of language shows at once, and what the code acts on.</summary>
        public MenuList Add(System.Func<string> label, string action)
        {
            labels.Add(label);
            actions.Add(action);
            return this;
        }

        public void Clear()
        {
            labels.Clear();
            actions.Clear();
            selected = 0;
        }

        /// <summary>Back to the first line, so a menu opens where it always does.</summary>
        public void Reset()
        {
            selected = 0;
        }

        /// <summary>Moves with the arrows, W and S, the D-pad or the stick, wrapping; returns the action taken this frame, or null.</summary>
        public string Update()
        {
            if (labels.Count == 0)
            {
                return null;
            }

            if (Controls.Pressed(Act.MenuNext))
            {
                selected = (selected + 1) % labels.Count;
            }
            else if (Controls.Pressed(Act.MenuPrevious))
            {
                selected = (selected + labels.Count - 1) % labels.Count;
            }

            if (Controls.Pressed(Act.Confirm))
            {
                Game2x4.Trace?.WriteLine("    menu chose " + actions[selected]);
                return actions[selected];
            }

            return null;
        }

        /// <summary>The lines centred on a point, the chosen one in full papel with a rojo bar beside it.</summary>
        public void Draw(SpriteBatch spriteBatch, SpriteFont font, Texture2D flat, Vector2 centre, float scale)
        {
            float top = centre.Y - ((labels.Count - 1) * Leading * scale * 0.5f);

            for (int i = 0; i < labels.Count; i++)
            {
                string label = labels[i]();
                Vector2 size = font.MeasureString(label) * scale;
                Vector2 at = new Vector2((float)System.Math.Round(centre.X - (size.X / 2.0f)), (float)System.Math.Round(top + (i * Leading * scale) - (size.Y / 2.0f)));

                if (i == selected)
                {
                    spriteBatch.Draw(flat, new Rectangle((int)at.X - 26, (int)(at.Y + (size.Y * 0.2f)), 10, (int)(size.Y * 0.6f)), Rojo);
                }

                spriteBatch.DrawString(font, label, at, i == selected ? Paper : Paper * 0.5f, 0.0f, Vector2.Zero, scale, SpriteEffects.None, 0.0f);
            }
        }
    }
}
