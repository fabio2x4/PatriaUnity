using System;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Content;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Models;
using PMGuanabo2x4.Services.Sheets;
using PMGuanabo2x4.Sprites;

namespace PMGuanabo2x4
{
    /// <summary>
    /// A hero's Stand row played on its own, at any size: big on the pause book's status leaf, small over the
    /// place he is on the map. Read from the sheet's baked table, so a rebake changes it with no code.
    /// </summary>
    public sealed class StandingFigure
    {
        /// <summary>The sheets' row height in sheet pixels (every hero's table says 160).</summary>
        private const int FrameHeight = 160;

        /// <summary>The Stand row's column between his soles (marti_poses.stand: the ankles at 34 and 28).</summary>
        private const float FeetColumn = 33.0f;

        private readonly SheetPages pages;
        private readonly SpriteSheetState stand;
        private readonly int row;

        public string Sheet => pages.Name;

        private StandingFigure(SheetPages pages, SpriteSheetState stand, int row)
        {
            this.pages = pages;
            this.stand = stand;
            this.row = row;
        }

        /// <summary>The sheet's Stand row, or null for a sheet that will not load or has none.</summary>
        public static StandingFigure Load(ContentManager content, string sheet)
        {
            try
            {
                SheetPages pages = SheetPages.Load(content, sheet);

                for (int i = 0; pages.Rows != null && i < pages.Rows.Count; i++)
                {
                    if (pages.Rows[i].State == SpriteState.Stand && string.IsNullOrEmpty(pages.Rows[i].Carry) && pages.Rows[i].FrameLength > 0)
                    {
                        return new StandingFigure(pages, pages.Rows[i], i);
                    }
                }
            }
            catch (Exception e)
            {
                Game2x4.SecondaryConsole = "Standing figure " + sheet + ": " + e.Message;
            }

            return null;
        }

        /// <summary>Him standing with his feet at feet, height screen pixels from sole to the top of the cell, breathing on the clock.</summary>
        public void Draw(SpriteBatch spriteBatch, Vector2 feet, float height, float seconds, Color ink, bool facingLeft = false)
        {
            int frame = (int)(Math.Max(0.0f, seconds) / SheetPages.StandFrameSeconds) % stand.FrameLength;
            Texture2D page = pages.Cell(stand, row, frame, stand.FrameWidth, FrameHeight, out Rectangle cell, out Point pad);

            //--- Held by the column his soles are baked on, one for the whole row: centred on each frame's ink, a swaying arm slid his shoes.
            const float middle = FeetColumn;

            int density = Math.Max(1, pages.Density);
            float across = facingLeft ? (cell.Width / (float)density) - (pad.X + middle) : pad.X + middle;
            Vector2 origin = new Vector2(across, pad.Y + FrameHeight) * density;
            float scale = height / FrameHeight / density;
            spriteBatch.Draw(page, feet, cell, pages.InkOf(ink), 0.0f, origin, scale, facingLeft ? SpriteEffects.FlipHorizontally : SpriteEffects.None, 0.0f);
        }
    }
}
