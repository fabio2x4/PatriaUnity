using System;

namespace SheetSplice
{
    /// <summary>
    /// SS001SZ row 20, Crouch: down on his hands and feet, for going under things and keeping low. Three
    /// frames from the loose figure under the Swim row that bends to the ground, turned to face right:
    /// bent over, down on all fours, and one leg stretched back. The hands keep one place in every cell,
    /// so the last two rock into a crawl.
    /// </summary>
    public static class CrouchRow
    {
        public const int FrameHeight = 160;
        public const int Row = 19;          // zero-based, row 20 on the sheet
        public const int CellWidth = 100;

        /// <summary>The sheet as Swim leaves it.</summary>
        public const int SheetHeight = 4388;
        public const int LooseFramesTop = Row * FrameHeight;

        /// <summary>The loose figure going down, facing left, in the sheet before the row opens: its band and each frame's columns.</summary>
        private const int BandTop = 3270, BandHeight = 130;
        private static readonly (int Left, int Right)[] Sources = { (129, 188), (239, 299), (333, 424) };

        /// <summary>First column past his hands in every cell, and the row his feet stand on, as in Push.</summary>
        public const int HandsX = 96;
        public const int FeetY = 157;

        public static int FrameCount { get { return Sources.Length; } }

        public static void Splice(PngFile sheet)
        {
            if (sheet.Height != SheetHeight)
            {
                throw new InvalidOperationException($"expected the {SheetHeight}px sheet Swim leaves; this one is {sheet.Height}px");
            }

            Frame[] poses = new Frame[Sources.Length];
            for (int k = 0; k < Sources.Length; k++)
            {
                poses[k] = Frame.Cut(sheet, Sources[k].Left, BandTop, Sources[k].Right - Sources[k].Left, BandHeight).Flip();
            }

            sheet.InsertRows(LooseFramesTop, FrameHeight);

            for (int k = 0; k < poses.Length; k++)
            {
                (int right, int bottom) = Extent(poses[k]);
                Frame cell = new Frame(CellWidth, FrameHeight);
                cell.Stamp(poses[k], HandsX - right, FeetY - bottom);
                cell.DropSpecks(2);
                cell.StampInto(sheet, k * CellWidth, LooseFramesTop);
            }
        }

        /// <summary>First column past the rightmost solid pixel and first row under the lowest.</summary>
        private static (int Right, int Bottom) Extent(Frame f)
        {
            int right = 0, bottom = 0;
            for (int y = 0; y < f.Height; y++)
            {
                for (int x = 0; x < f.Width; x++)
                {
                    if (f.Solid(x, y))
                    {
                        right = Math.Max(right, x + 1);
                        bottom = Math.Max(bottom, y + 1);
                    }
                }
            }
            return (right, bottom);
        }

        /// <summary>True when every pixel of the old sheet is in the new one, the rows from the loose frames down one row lower.</summary>
        public static bool KeptEverything(PngFile before, PngFile after)
        {
            int stride = before.Width * 4;
            int split = LooseFramesTop * stride;
            int moved = FrameHeight * stride;

            return before.Width == after.Width
                && after.Height == before.Height + FrameHeight
                && before.Pixels.AsSpan(0, split).SequenceEqual(after.Pixels.AsSpan(0, split))
                && before.Pixels.AsSpan(split).SequenceEqual(after.Pixels.AsSpan(split + moved));
        }
    }
}
