using System;

namespace SheetSplice
{
    /// <summary>
    /// SS001SZ row 14, Push: Sub-Zero walking and shoving something heavy. Built only from the sheet's
    /// own frames: the bent-over, arms-out torso of Win frame 1 on the striding legs of the Run row.
    /// The hands hold one x, as if pressed on the load; the torso rides the hips up and down.
    /// </summary>
    public static class PushRow
    {
        public const int FrameHeight = 160;
        public const int Row = 13;           // zero-based, row 14 on the sheet
        public const int CellWidth = 110;

        /// <summary>Bottom of the strip that gets wiped first. The old placeholder's feet hung 10px past its row.</summary>
        private const int ClearBottom = 2250;

        private const int RunRow = 3, RunWidth = 90;
        private const int WinRow = 12, WinWidth = 90, WinFrame = 0;

        /// <summary>Run frames used, in play order. Frames 2 and 9 are left out: a fist sits on the thigh.</summary>
        private static readonly int[] Sequence = { 0, 1, 3, 4, 5, 6, 7, 8 };

        /// <summary>Top centre of the dark trousers in each Run frame, picked by eye. Only y is used.</summary>
        internal static readonly (int X, int Y)[] RunWaist =
        {
            (48, 78), (50, 77), (50, 82), (50, 80), (48, 78), (48, 80), (52, 80), (52, 80), (50, 82), (48, 78),
        };

        /// <summary>Where the Win torso's trousers start; lands on the Run waist.</summary>
        internal const int WinWaistY = 86;

        /// <summary>Torso x in the cell, the same every frame so the hands stay put.</summary>
        internal const int TorsoX = 19;

        /// <summary>Left gutter so the trailing foot never touches the cell edge.</summary>
        internal const int Margin = 1;

        /// <summary>Wipes row 14 and draws the Push cycle in its place. Every other row is left alone.</summary>
        public static void Splice(PngFile sheet)
        {
            int top = Row * FrameHeight;
            if (Sequence.Length * CellWidth > sheet.Width)
            {
                throw new InvalidOperationException("push row is wider than the sheet");
            }

            //--- Transparent white, the same empty pixel the rest of the sheet uses.
            for (int i = top * sheet.Width * 4; i < ClearBottom * sheet.Width * 4; i += 4)
            {
                sheet.Pixels[i] = 255;
                sheet.Pixels[i + 1] = 255;
                sheet.Pixels[i + 2] = 255;
                sheet.Pixels[i + 3] = 0;
            }

            Frame torso = Torso(sheet);
            for (int k = 0; k < Sequence.Length; k++)
            {
                Compose(sheet, torso, Sequence[k]).StampInto(sheet, k * CellWidth, top);
            }
        }

        /// <summary>Win frame 1 above the belt. The trousers' back corner is dropped so it doesn't stick out past the Run hips.</summary>
        internal static Frame Torso(PngFile sheet)
        {
            Frame f = Frame.Cut(sheet, WinFrame * WinWidth, WinRow * FrameHeight, WinWidth, FrameHeight);
            for (int y = 0; y < f.Height; y++)
            {
                for (int x = 0; x < f.Width; x++)
                {
                    if (y >= 92 || (y >= WinWaistY && x < 24))
                    {
                        f.Clear(x, y);
                    }
                }
            }
            return f;
        }

        /// <summary>Run frame i from the waist down, with its swinging arms and fists taken out.</summary>
        internal static Frame Legs(PngFile sheet, int i)
        {
            Frame f = Frame.Cut(sheet, i * RunWidth, RunRow * FrameHeight, RunWidth, FrameHeight);
            int wy = RunWaist[i].Y;

            for (int y = 0; y < f.Height; y++)
            {
                for (int x = 0; x < f.Width; x++)
                {
                    int p = (y * f.Width + x) * 4;
                    int r = f.Px[p], g = f.Px[p + 1], b = f.Px[p + 2];
                    bool skin = r > 120 && r > g + 25 && g > b;
                    if (y < wy - 1 || skin)
                    {
                        f.Clear(x, y);
                    }
                }
            }

            //--- Whatever is not joined to the feet is a hand or a strap.
            f.KeepConnectedFrom(120);

            //--- The waist cut leaves a square corner at the back; bevel it into the torso's slope.
            int left = -1;
            for (int x = 0; x < f.Width && left < 0; x++)
            {
                if (f.Solid(x, wy + 6))
                {
                    left = x;
                }
            }
            if (left >= 0)
            {
                for (int y = wy - 1; y < wy + 6; y++)
                {
                    for (int x = 0; x < Math.Max(0, left + (wy + 6 - y) - 3); x++)
                    {
                        f.Clear(x, y);
                    }
                }
            }
            return f;
        }

        private static Frame Compose(PngFile sheet, Frame torso, int i)
        {
            Frame cell = new Frame(CellWidth, FrameHeight);
            cell.Stamp(Legs(sheet, i), Margin, 0);
            cell.Stamp(torso, TorsoX + Margin, RunWaist[i].Y - WinWaistY);
            cell.DropSpecks(2);
            return cell;
        }
    }
}
