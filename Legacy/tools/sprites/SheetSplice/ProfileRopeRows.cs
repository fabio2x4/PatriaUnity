using System.Collections.Generic;
using System.Linq;

namespace SheetSplice
{
    /// <summary>
    /// SS001SZ rows 16 and 17 in profile, facing right with the rope in front of him: ClimbRope and
    /// SwingRope. Two poses do the work:
    ///   reach - the loose frame of him reaching up with both hands, its near arm turned 25 degrees
    ///           so both fists sit on one vertical line, then the whole body turned so he hangs
    ///           straight under them;
    ///   pull  - a ClimbBack-row upper body, fists stacked in front of the face, on the knees-up legs of
    ///           the loose kneeling frame.
    /// Poses are built on a 160x200 canvas with the source frame's corner at (40, 20).
    /// </summary>
    public static class ProfileRopeRows
    {
        public const int FrameHeight = 160;
        public const int RopeRow = 15, SwingRow = 16;    // zero-based
        public const int RopeWidth = 80, SwingWidth = 116;

        /// <summary>Rope x in every ClimbRope frame. His head stays at one height; the game moves the sprite up.</summary>
        public const int RopeX = 44;

        /// <summary>Where his hands hold the rope in every SwingRope frame.</summary>
        public const int GripX = 58, GripY = 4;

        /// <summary>Rope angle in each SwingRope frame, degrees; positive swings his feet back (left).</summary>
        public static readonly int[] SwingDegrees = { 0, 8, 12, 8, 0, -8, -12, -8 };

        private const int OX = 40, OY = 20;
        private const int CanvasW = 160, CanvasH = 200;

        /// <summary>Rows taken out between the fists and out of thighs and shins so the reach fits the 160px row.</summary>
        private static readonly HashSet<int> Squeeze = new HashSet<int>(
            Enumerable.Range(29, 5).Concat(Enumerable.Range(118, 6)).Concat(Enumerable.Range(155, 5)));

        /// <summary>The fist column of the reach on the canvas, and the grip the swing turns about.</summary>
        private const int ReachRopeX = 105, ReachGripY = 38;

        public static void Splice(PngFile sheet, PngFile source)
        {
            Frame reach = Reach(source);
            Frame pullA = Pull(source, 1);
            Frame pullB = Pull(source, 3);

            //--- Same height for the head in every frame, the fists on the rope.
            var climb = new List<Frame>
            {
                Cell(reach, RopeWidth, RopeX - ReachRopeX, -34),
                Cell(pullA, RopeWidth, RopeX - 86, -34),
                Cell(reach, RopeWidth, RopeX - ReachRopeX, -34),
                Cell(pullB, RopeWidth, RopeX - 82, -34),
            };
            Paste(sheet, RopeRow, RopeWidth, climb);

            var swing = SwingDegrees
                .Select(deg => Cell(reach.Rotate(deg, ReachRopeX, ReachGripY), SwingWidth, GripX - ReachRopeX, GripY - ReachGripY))
                .ToList();
            Paste(sheet, SwingRow, SwingWidth, swing);
        }

        private static Frame Reach(PngFile source)
        {
            Frame d = OnCanvas(Frame.Cut(source, 114, 2779, 78, 162), OX, OY);

            //--- The near arm: across the chest from the shoulder, then up to the lower fist.
            bool NearArm(int x, int y) => y >= OY + 24 && y < OY + 58 && (x >= OX + 54 || (x >= OX + 47 && y >= OY + 40));

            Frame arm = d.Where(NearArm).Rotate(-25, OX + 44, OY + 48);
            Frame body = d.Where((x, y) => !NearArm(x, y));
            return Frame.Over(body, arm).Rotate(-15, OX + 64, OY + 4).DropRows(Squeeze);
        }

        private static Frame Pull(PngFile source, int climbBackFrame)
        {
            Frame upper = OnCanvas(Frame.Cut(source, climbBackFrame * 70, 5 * FrameHeight, 70, FrameHeight), OX, OY)
                .Where((x, y) => y < OY + 84);
            Frame legs = OnCanvas(Frame.Cut(source, 73, 2969, 73, 122), OX + 10, OY + 8)
                .Where((x, y) => y >= OY + 80);
            return Frame.Over(legs, upper);
        }

        private static Frame OnCanvas(Frame part, int x, int y)
        {
            Frame f = new Frame(CanvasW, CanvasH);
            f.Stamp(part, x, y);
            return f;
        }

        private static Frame Cell(Frame pose, int width, int dx, int dy)
        {
            Frame cell = new Frame(width, FrameHeight);
            cell.Stamp(pose, dx, dy);
            return cell;
        }

        private static void Paste(PngFile sheet, int row, int width, List<Frame> cells)
        {
            for (int k = 0; k < cells.Count; k++)
            {
                cells[k].StampInto(sheet, k * width, row * FrameHeight);
            }
        }
    }
}
