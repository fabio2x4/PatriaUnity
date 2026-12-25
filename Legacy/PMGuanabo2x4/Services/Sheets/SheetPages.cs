using System.Collections.Generic;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Content;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Models;

namespace PMGuanabo2x4.Services.Sheets
{
    /// <summary>
    /// A man's sheet in the look worn now (Looks): its textures, one per page of its table, and where each row's cells sit on them. A page is
    /// loaded the first time a row on it is drawn, or all at once for the player; when the look changes the old one's pages are let go first.
    /// </summary>
    public sealed class SheetPages
    {
        private readonly ContentManager content;
        private readonly bool whole;
        private string look;
        private string file;
        private List<string> names;
        private Texture2D[] pages;

        /// <summary>This look's own table, for where its cells are; Rows, the first look's, is what everyone reads and never changes.</summary>
        private List<SpriteSheetState> placed;

        private SheetPages(ContentManager content, string name, bool whole)
        {
            this.content = content;
            this.whole = whole;
            Name = name;
            Dress();
            Rows = placed;
        }

        /// <summary>The man, by his sheet's name without its look.</summary>
        public string Name { get; }

        /// <summary>Seconds of each Stand frame: one breath of 2.0 s across the row's 24 (Fabio's choice; tools/sprites/stand_options.py).</summary>
        public const float StandFrameSeconds = 2.0f / 24.0f;

        /// <summary>The baked table's rows; null when the sheet has no table.</summary>
        public List<SpriteSheetState> Rows { get; }

        /// <summary>Texture pixels per sheet pixel.</summary>
        public int Density { get; private set; }

        /// <summary>The sheet's own texture, page 0.</summary>
        public Texture2D First => Page(0);

        /// <summary>The man's sheet in the look worn now; whole loads every page at once, so changing rows never waits on a load.</summary>
        public static SheetPages Load(ContentManager content, string sheetName, bool whole = false)
        {
            return new SheetPages(content, sheetName, whole);
        }

        /// <summary>Puts on the look worn now, if it is not the one these pages are in; every draw asks.</summary>
        public void Keep()
        {
            if (look == Looks.Current)
            {
                return;
            }

            if (Looks.Dress(Name) == file)
            {
                look = Looks.Current;
                return;
            }

            for (int i = 0; i < pages.Length; i++)
            {
                if (pages[i] != null)
                {
                    content.UnloadAsset(@"Images\" + names[i]);
                }
            }

            Dress();
        }

        private void Dress()
        {
            look = Looks.Current;
            file = Looks.Dress(Name);
            AnimationTable.TryLoad(file, out placed);
            names = AnimationTable.PagesOf(file) ?? new List<string> { file };
            Density = AnimationTable.DensityOf(file);
            pages = new Texture2D[names.Count];

            for (int i = 0; whole && i < pages.Length; i++)
            {
                Page(i);
            }
        }

        private Texture2D Page(int i)
        {
            //--- Disposed: another holder of the same man changed look and back while this one was not drawn.
            if (pages[i] == null || pages[i].IsDisposed)
            {
                pages[i] = content.Load<Texture2D>(@"Images\" + names[i]);
                pages[i].Name = names[i];
            }

            return pages[i];
        }

        /// <summary>The ink a row is drawn in: the men's inks are for the pen.</summary>
        public Color InkOf(Color ink) => Looks.InkOf(file, ink);

        /// <summary>A mark the bake measured, in sheet pixels, or the fallback for a sheet without it.</summary>
        public float Mark(string name, float fallback)
        {
            return AnimationTable.MarkOf(file, name, fallback);
        }

        /// <summary>
        /// The texture holding a frame and its rectangle there in texture pixels, the row's Pad included; pad is how far the
        /// cell's top left sits into that rectangle, in sheet pixels, which the draw adds to its origin (x only facing right).
        /// </summary>
        public Texture2D Cell(in SpriteSheetState state, int row, int frame, int width, int height, out Rectangle source, out Point pad)
        {
            Keep();
            int[] at = Placed(state, row).At;
            int[] p = state.Pad;
            pad = p != null && p.Length >= 3 ? new Point(p[0], p[1]) : Point.Zero;
            int below = p != null && p.Length >= 3 ? p[2] : 0;
            int x = at != null && at.Length >= 3 ? at[1] : 0;
            int y = at != null && at.Length >= 3 ? at[2] : row * height;
            int w = pad.X + width;
            source = new Rectangle((x + (frame * w)) * Density, y * Density, w * Density, (pad.Y + height + below) * Density);
            return Page(PageAt(at));
        }

        /// <summary>The texture holding a frame's Front and its rectangle there; box is the part of the cell it covers, in sheet pixels. Null for a row without one.</summary>
        public Texture2D Front(in SpriteSheetState state, int row, int frame, out Rectangle source, out Rectangle box)
        {
            Keep();
            int[] f = Placed(state, row).Front;

            if (f == null || f.Length < 7 || f[0] >= pages.Length)
            {
                source = Rectangle.Empty;
                box = Rectangle.Empty;
                return null;
            }

            box = new Rectangle(f[3], f[4], f[5], f[6]);
            source = new Rectangle((f[1] + (frame * f[5])) * Density, f[2] * Density, f[5] * Density, f[6] * Density);
            return Page(f[0]);
        }

        /// <summary>The same row in this look's table: only where it lies on the pages differs.</summary>
        private SpriteSheetState Placed(in SpriteSheetState state, int row)
        {
            return placed != null && row >= 0 && row < placed.Count ? placed[row] : state;
        }

        /// <summary>How many page textures the sheet has.</summary>
        public int Count => pages.Length;

        /// <summary>How many of them are in memory.</summary>
        public int Loaded => System.Array.FindAll(pages, p => p != null).Length;

        /// <summary>The page a row's cells sit on, 0 for a row without At.</summary>
        public int PageOf(int row)
        {
            return placed != null && row >= 0 && row < placed.Count ? PageAt(placed[row].At) : 0;
        }

        private int PageAt(int[] at)
        {
            return at != null && at.Length >= 3 && at[0] < pages.Length ? at[0] : 0;
        }

        /// <summary>The file it is drawn from now, its look in its name.</summary>
        public string File => file;
    }
}
