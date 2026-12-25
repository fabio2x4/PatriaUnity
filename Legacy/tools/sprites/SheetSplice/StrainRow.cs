using System;

namespace SheetSplice
{
    /// <summary>
    /// SS001SZ row 18, Strain: leaning on something that will not move. Two poses on the planted
    /// stance of Push frame 1, the hands pinned where Push pins them: the push lean, fists on the load,
    /// and the ExertForce row's locked arms and flat palms. Rocking between them, the lock drives his
    /// body back and he leans in again.
    /// </summary>
    public static class StrainRow
    {
        public const int FrameHeight = 160;
        public const int Row = 17;          // zero-based, row 18 on the sheet
        public const int CellWidth = PushRow.CellWidth;

        /// <summary>The sheet as rows 14 to 17 leave it; the loose frames start under row 17.</summary>
        public const int SheetHeight = 4228;
        public const int LooseFramesTop = Row * FrameHeight;

        /// <summary>Run frame both feet are down in, back leg straight: Push frame 1.</summary>
        private const int StanceFrame = 0;

        private const int PalmsRow = 2, PalmsWidth = 90, PalmsFrame = 2;

        /// <summary>The ExertForce torso is cut above this row, the top of his belt, clear of the kneeling thigh.</summary>
        private const int PalmsBelt = 107;

        /// <summary>The middle of his waist in the ExertForce frame.</summary>
        private const int PalmsWaistX = 33;

        /// <summary>First column past his hands, the same as every Push frame, so the two rows hold the load at one place.</summary>
        private const int HandsX = 109;

        /// <summary>Each frame: palms or the lean, and how far the torso sinks onto the hands.</summary>
        private static readonly (bool Palms, int Sink)[] Poses =
        {
            (false, 0), (false, 1), (true, 0), (true, 1), (true, 2), (false, 1),
        };

        public static int FrameCount { get { return Poses.Length; } }

        /// <summary>Opens a row under row 17 and draws the Strain cycle in it. Every existing pixel keeps its place or moves down with the loose frames.</summary>
        public static void Splice(PngFile sheet)
        {
            if (sheet.Height != SheetHeight)
            {
                throw new InvalidOperationException($"expected the {SheetHeight}px sheet rows 14 to 17 leave; this one is {sheet.Height}px, so row 18 is there already or rows 14 to 17 are not");
            }

            sheet.InsertRows(LooseFramesTop, FrameHeight);

            Frame lean = PushRow.Torso(sheet);
            Frame legs = PushRow.Legs(sheet, StanceFrame);
            Frame palms = Frame.Cut(sheet, PalmsFrame * PalmsWidth, PalmsRow * FrameHeight, PalmsWidth, FrameHeight).Where((x, y) => y < PalmsBelt);
            int waistY = PushRow.RunWaist[StanceFrame].Y;
            int waistX = PushRow.RunWaist[StanceFrame].X;

            for (int k = 0; k < Poses.Length; k++)
            {
                Frame cell = new Frame(CellWidth, FrameHeight);

                if (Poses[k].Palms)
                {
                    int dx = HandsX - Reach(palms);
                    cell.Stamp(legs, dx + PalmsWaistX - waistX, 0);
                    cell.Stamp(palms, dx, waistY - PalmsBelt + Poses[k].Sink);
                }
                else
                {
                    cell.Stamp(legs, PushRow.Margin, 0);
                    cell.Stamp(lean, PushRow.TorsoX + PushRow.Margin, waistY - PushRow.WinWaistY + Poses[k].Sink);
                }

                cell.DropSpecks(2);
                cell.StampInto(sheet, k * CellWidth, Row * FrameHeight);
            }
        }

        /// <summary>First column past the rightmost solid pixel: where the palms end.</summary>
        private static int Reach(Frame f)
        {
            for (int x = f.Width - 1; x >= 0; x--)
            {
                for (int y = 0; y < f.Height; y++)
                {
                    if (f.Solid(x, y))
                    {
                        return x + 1;
                    }
                }
            }
            return 0;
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
