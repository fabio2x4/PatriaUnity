using System;

namespace SheetSplice
{
    /// <summary>
    /// SS001SZ row 21, LieDown: down on one knee, onto his hands, and lying on his back with a knee up, for
    /// "Dormimos por el suelo." The knee is the loose kneeling figure under the new rows, the hands are
    /// Crouch frame 2, and the lying figure is Walk frame 7 turned onto its back, head where his hands went down.
    /// </summary>
    public static class LieRow
    {
        public const int FrameHeight = 160;
        public const int Row = 20;          // zero-based, row 21 on the sheet
        public const int CellWidth = 160;

        /// <summary>The sheet as Crouch leaves it.</summary>
        public const int SheetHeight = 4548;
        public const int LooseFramesTop = Row * FrameHeight;

        /// <summary>The loose kneeling figure, in the sheet before this row opens.</summary>
        private const int KneelLeft = 10, KneelTop = 3242, KneelWidth = 49, KneelHeight = 172;

        private const int WalkWidth = 70, LyingWalkFrame = 6;

        /// <summary>The row his feet and back rest on, and where in the cell his front comes to in each frame.</summary>
        public const int FeetY = 157;
        private static readonly int[] FrontX = { 110, CrouchRow.HandsX + 34, 154 };

        public static int FrameCount { get { return FrontX.Length; } }

        public static void Splice(PngFile sheet)
        {
            if (sheet.Height != SheetHeight)
            {
                throw new InvalidOperationException($"expected the {SheetHeight}px sheet Crouch leaves; this one is {sheet.Height}px");
            }

            Frame kneel = Trim(Frame.Cut(sheet, KneelLeft, KneelTop, KneelWidth, KneelHeight));
            Frame hands = Trim(Frame.Cut(sheet, CrouchRow.CellWidth, CrouchRow.Row * FrameHeight, CrouchRow.CellWidth, FrameHeight));
            Frame upright = Trim(Frame.Cut(sheet, LyingWalkFrame * WalkWidth, 0, WalkWidth, FrameHeight));
            Frame lying = upright.QuarterTurn().QuarterTurn().QuarterTurn().Flip();

            sheet.InsertRows(LooseFramesTop, FrameHeight);

            Frame[] poses = { kneel, hands, lying };
            for (int k = 0; k < poses.Length; k++)
            {
                Frame cell = new Frame(CellWidth, FrameHeight);
                cell.Stamp(poses[k], FrontX[k] - poses[k].Width, FeetY - poses[k].Height);
                cell.DropSpecks(2);
                cell.StampInto(sheet, k * CellWidth, LooseFramesTop);
            }
        }

        /// <summary>The frame cut down to its solid pixels.</summary>
        private static Frame Trim(Frame f)
        {
            int left = f.Width, top = f.Height, right = 0, bottom = 0;
            for (int y = 0; y < f.Height; y++)
            {
                for (int x = 0; x < f.Width; x++)
                {
                    if (f.Solid(x, y))
                    {
                        left = Math.Min(left, x);
                        top = Math.Min(top, y);
                        right = Math.Max(right, x + 1);
                        bottom = Math.Max(bottom, y + 1);
                    }
                }
            }

            Frame t = new Frame(right - left, bottom - top);
            t.Stamp(f.Shift(-left, -top).Where((x, y) => x < t.Width && y < t.Height), 0, 0);
            return t;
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
