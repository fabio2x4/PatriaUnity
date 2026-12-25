using System;

namespace SheetSplice
{
    /// <summary>
    /// SS001SZ row 32, Slide: sitting on his seat with his legs out ahead, going down a chute feet first, as Inside's boy does.
    /// Walk frames seated and lying back about the hip by a few degrees each, so the legs and the lean shift as he goes. The
    /// hand strips under row 31 move down a row, and everything under them (loose frames no row uses, kept in
    /// tools/sprites/sources/SS001SZLoose.png) is cut off, so the sheet stops growing.
    /// </summary>
    public static class SlideRow
    {
        public const int FrameHeight = 160, Row = 31, Cell = 140, FeetY = 157;

        /// <summary>The hip he sits on in every frame; the game turns the frame about it to the chute's slope.</summary>
        public const int HipX = 44;

        /// <summary>The sheet as hold left it; the hand strips' first row and the first row past them.</summary>
        public const int SheetHeight = 6756, StripsTop = Row * FrameHeight, StripsBottom = 5408;

        /// <summary>Each frame: the walk frame seated, and how far it lies back. The first is the drop onto his seat.</summary>
        private static readonly (int Walk, int Degrees)[] Poses = { (6, 0), (6, 16), (5, 24), (7, 30), (6, 22), (4, 27) };

        public static int Frames { get { return Poses.Length; } }

        public static void Splice(PngFile sheet)
        {
            if (sheet.Height != SheetHeight)
            {
                throw new InvalidOperationException($"expected the {SheetHeight}px sheet hold leaves; this one is {sheet.Height}px");
            }

            if (Poses.Length * Cell > sheet.Width)
            {
                throw new InvalidOperationException($"{Poses.Length} cells of {Cell} are wider than the sheet's {sheet.Width}");
            }

            Frame[] frames = Array.ConvertAll(Poses, p => VerbRows.Recline(sheet, p.Walk, p.Degrees));
            (_, _, _, int floor) = VerbRows.Extent(VerbRows.Recline(sheet, 6, 90));

            sheet.InsertRows(StripsTop, FrameHeight);

            for (int k = 0; k < frames.Length; k++)
            {
                (int l, int t, _, _) = VerbRows.Extent(frames[k]);
                Frame part = VerbRows.Trim(frames[k]);
                Frame c = new Frame(Cell, FrameHeight);
                c.Stamp(part, HipX - (VerbRows.Pivot - l), FeetY - (floor - t));
                c.DropSpecks(2);
                c.StampInto(sheet, k * Cell, Row * FrameHeight);
            }

            sheet.Truncate(StripsBottom + FrameHeight);
        }

        /// <summary>True when the rows above Slide are as they were and the hand strips are there whole, a row lower, with nothing under them.</summary>
        public static bool KeptEverything(PngFile before, PngFile after)
        {
            int stride = before.Width * 4;
            int top = StripsTop * stride;
            int strips = (StripsBottom - StripsTop) * stride;
            int moved = FrameHeight * stride;

            return before.Width == after.Width
                && after.Height == StripsBottom + FrameHeight
                && before.Pixels.AsSpan(0, top).SequenceEqual(after.Pixels.AsSpan(0, top))
                && before.Pixels.AsSpan(top, strips).SequenceEqual(after.Pixels.AsSpan(top + moved, strips));
        }
    }
}
