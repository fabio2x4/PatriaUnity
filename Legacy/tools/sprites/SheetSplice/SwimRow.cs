using System;

namespace SheetSplice
{
    /// <summary>
    /// SS001SZ row 19, Swim: a front crawl seen from the side, face down and head forward. Each frame is
    /// a Run torso on Walk legs, turned a quarter clockwise without resampling: the run's swinging
    /// arms become one arm pulling under him and the other coming over, and the walk's legs a small
    /// flutter kick. Replaces the four loose frames that row held.
    /// </summary>
    public static class SwimRow
    {
        public const int FrameHeight = 160;
        public const int Row = 18;          // zero-based, row 19 on the sheet
        public const int CellWidth = 158;   // six to the 948px sheet

        /// <summary>The sheet as Strain leaves it.</summary>
        public const int SheetHeight = 4388;

        /// <summary>The strip cleared: row 19 and the feet of its old frames, which hung to y 3053. Row 20's frames start at 3082.</summary>
        public const int ClearTop = Row * FrameHeight;
        public const int ClearBottom = 3054;

        private const int RunRow = 3, RunWidth = 90;
        private const int WalkRow = 0, WalkWidth = 70;

        /// <summary>Top of the dark trousers under the belt in the Walk frames, and the middle of his hips.</summary>
        private const int WalkTrousersY = 85;
        private const int WalkHipX = 35;

        /// <summary>Where the upright figure lands in the cell once turned: his feet near the left, his back near the top.</summary>
        public const int OffsetX = 8, OffsetY = 38;

        /// <summary>Each frame: the Run frame its arms come from and the Walk frame its legs come from. Two kicks to a stroke.</summary>
        private static readonly (int Run, int Walk)[] Poses =
        {
            (0, 1), (1, 4), (3, 5), (5, 1), (6, 4), (8, 5),
        };

        public static int FrameCount { get { return Poses.Length; } }

        public static void Splice(PngFile sheet)
        {
            if (sheet.Height != SheetHeight)
            {
                throw new InvalidOperationException($"expected the {SheetHeight}px sheet Strain leaves; this one is {sheet.Height}px");
            }

            if (Poses.Length * CellWidth > sheet.Width)
            {
                throw new InvalidOperationException("swim row is wider than the sheet");
            }

            //--- Transparent white, the same empty pixel the rest of the sheet uses.
            for (int i = ClearTop * sheet.Width * 4; i < ClearBottom * sheet.Width * 4; i += 4)
            {
                sheet.Pixels[i] = 255;
                sheet.Pixels[i + 1] = 255;
                sheet.Pixels[i + 2] = 255;
                sheet.Pixels[i + 3] = 0;
            }

            for (int k = 0; k < Poses.Length; k++)
            {
                Frame upright = Upright(sheet, Poses[k].Run, Poses[k].Walk);
                Frame cell = new Frame(CellWidth, FrameHeight);
                cell.Stamp(upright.QuarterTurn(), OffsetX, OffsetY);
                cell.StampInto(sheet, k * CellWidth, ClearTop);
            }
        }

        /// <summary>Run frame r above its trousers, on Walk frame w's legs from the belt down, hips on the run's waist.</summary>
        private static Frame Upright(PngFile sheet, int r, int w)
        {
            (int waistX, int waistY) = PushRow.RunWaist[r];

            Frame torso = Frame.Cut(sheet, r * RunWidth, RunRow * FrameHeight, RunWidth, FrameHeight).Where((x, y) => y < waistY);
            Frame legs = Frame.Cut(sheet, w * WalkWidth, WalkRow * FrameHeight, WalkWidth, FrameHeight).Where((x, y) => y >= WalkTrousersY);
            legs.KeepConnectedFrom(130);

            Frame upright = new Frame(RunWidth, FrameHeight);
            upright.Stamp(legs.Shift(0, waistY - WalkTrousersY), waistX - WalkHipX, 0);
            upright.Stamp(torso, 0, 0);
            upright.DropSpecks(2);
            return upright;
        }

        /// <summary>True when every pixel outside the cleared strip is as it was.</summary>
        public static bool KeptEverything(PngFile before, PngFile after)
        {
            int stride = before.Width * 4;
            int top = ClearTop * stride;
            int bottom = ClearBottom * stride;

            return before.Width == after.Width
                && before.Height == after.Height
                && before.Pixels.AsSpan(0, top).SequenceEqual(after.Pixels.AsSpan(0, top))
                && before.Pixels.AsSpan(bottom).SequenceEqual(after.Pixels.AsSpan(bottom));
        }
    }
}
