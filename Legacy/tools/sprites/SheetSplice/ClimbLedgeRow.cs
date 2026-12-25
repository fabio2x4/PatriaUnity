using System.Collections.Generic;

namespace SheetSplice
{
    /// <summary>
    /// SS001SZ row 15, ClimbLedge, in profile: facing right with the cliff on his right. Hangs by
    /// his hands, pulls up, presses up with his legs against the wall, gets a knee over, crawls on
    /// all fours, rises and stands. The crawl frames among the loose ones under row 14 face left
    /// and are mirrored; the rest are the sheet's own profile frames.
    /// </summary>
    public static class ClimbLedgeRow
    {
        public const int FrameHeight = 160;
        public const int Row = 14;          // zero-based
        public const int CellWidth = 126;

        /// <summary>The ledge corner is at this x in every frame, so the climb needs no sideways move.</summary>
        public const int LedgeX = 60;

        /// <summary>
        /// The ledge's top edge in each frame. The game moves the sprite up by the difference
        /// between frames so the cliff stays put: 151px over the whole climb.
        /// </summary>
        public static readonly int[] LedgeY = { 7, 10, 67, 157, 156, 158, 158 };

        //--- Source frames, where they sit on the original sheet before the loose frames move down.
        private const int CrawlTop = 2642, CrawlHeight = 109;
        private static readonly (int X0, int X1)[] Crawl = { (24, 73), (129, 188), (239, 299), (333, 424), (436, 541), (569, 628), (678, 739) };

        public static void Splice(PngFile sheet, PngFile source)
        {
            Frame reach = Frame.Cut(source, 114, 2779, 78, 162);     // both hands up and forward
            Frame kneel = Frame.Cut(source, 73, 2969, 73, 122);      // kneeling, arms forward and bent
            Frame stand = Frame.Cut(source, 0, 8 * FrameHeight, 70, FrameHeight);    // Spit 1, arms down

            Frame dangle = reach.Where((x, y) => y >= 80);

            //--- Each pose: the parts and where they go, relative to the ledge corner.
            var poses = new List<(Frame Part, int Dx, int Dy)[]>
            {
                new[] { (reach.DropRows(new HashSet<int> { 128, 129, 130 }), -52, -9) },
                new[] { (dangle, -58, -35), (kneel.Where((x, y) => y < 75), -58, -30) },
                new[] { (dangle, -36, -81), (stand.Where((x, y) => y < 92), -48, -95) },
                new[] { (CrawlFrame(source, 3), -30, -106) },    // knee over, trailing leg on the edge
                new[] { (CrawlFrame(source, 2), 0, -105) },      // all fours
                new[] { (CrawlFrame(source, 5), 0, -108) },      // rising
                new[] { (stand, 0, -157) },
            };

            for (int k = 0; k < poses.Count; k++)
            {
                Frame cell = new Frame(CellWidth, FrameHeight);
                foreach ((Frame part, int dx, int dy) in poses[k])
                {
                    cell.Stamp(part, LedgeX + dx, LedgeY[k] + dy);
                }
                cell.StampInto(sheet, k * CellWidth, Row * FrameHeight);
            }
        }

        private static Frame CrawlFrame(PngFile source, int i)
        {
            return Frame.Cut(source, Crawl[i].X0, CrawlTop, Crawl[i].X1 - Crawl[i].X0, CrawlHeight).Flip();
        }
    }
}
