using System;
using System.Collections.Generic;

namespace SheetSplice
{
    /// <summary>
    /// SS001SZ rows 24 to 31: Stand, Walk, Run and Jump again with something in his hands, built from the sheet's own
    /// pixels. High holds a fist up ahead of him (a torch); Arms hugs a load to his belly (an armful of leaves). Each
    /// frame keeps its own legs and takes a holding body cut at the belt. Under them go strips of small cells, the
    /// fist or forearms alone, which the game draws over what he holds so it sits in the hand. The four plain rows
    /// get a hand point a frame too, for small things carried low in the fist as it is.
    /// </summary>
    public static class HoldRows
    {
        public const int FrameHeight = 160;

        /// <summary>The sheet as verbs left it, and the first row opened under Throw.</summary>
        public const int SheetHeight = 5028, FirstRow = 23;
        public const int LooseFramesTop = FirstRow * FrameHeight;

        /// <summary>The side of a fist's cell and of a pair of forearms'.</summary>
        public const int FistCell = 24, ArmsCell = 64;

        /// <summary>One row the game reads: the plain row's state, the carry it is for, and where the hand is in each frame.</summary>
        public sealed class Row
        {
            public string State, Carry;
            public int SheetRow, Cell, Length;
            public int[][] Grip;
            public int OverY, OverSize;
            public Frame[] Over;
        }

        private sealed class Plain
        {
            public string State;
            public int SheetRow, Cell, Length;

            /// <summary>The rows and columns the belt is looked for in, and the rows the leading fist is.</summary>
            public int BeltFrom, BeltTo, BeltLeft, BeltRight = 999, FistFrom, FistTo;
            public Frame[] Frames;
        }

        private static readonly Plain[] Plains =
        {
            new Plain { State = "Stand", SheetRow = 1, Cell = 70, Length = 10, BeltFrom = 74, BeltTo = 92, BeltRight = 40, FistFrom = 64, FistTo = 95 },
            new Plain { State = "Walk", SheetRow = 0, Cell = 70, Length = 9, BeltFrom = 74, BeltTo = 92, BeltRight = 50, FistFrom = 62, FistTo = 82 },
            new Plain { State = "Run", SheetRow = 3, Cell = 90, Length = 10, BeltFrom = 66, BeltTo = 88, BeltLeft = 36, BeltRight = 68, FistFrom = 25, FistTo = 84 },
            new Plain { State = "Jump", SheetRow = 7, Cell = 80, Length = 10, BeltFrom = 62, BeltTo = 82, FistFrom = 66, FistTo = 96 },
        };

        /// <summary>The walking body every three-quarter row holds with: Walk's first frame.</summary>
        private const int WalkElbowX = 51, WalkElbowY = 67;

        /// <summary>His leading forearm in that frame: everything from the elbow out.</summary>
        private static bool WalkForearm(int x, int y) { return x >= 49 && y >= 66 && y <= 78; }

        /// <summary>How far the forearm is lifted about the elbow to hold a torch up.</summary>
        private const double HighDegrees = -80.0;

        /// <summary>Where the armful rests in the walking body, between the fist on his belly and the forearm ahead.</summary>
        private const int ArmsGripX = 45, ArmsGripY = 79;

        /// <summary>The running bodies with the fist up ahead, and the ones with the forearm across the belt, for each frame's legs.</summary>
        private static readonly int[] RunHigh = { 0, 0, 0, 0, 0, 5, 5, 5, 5, 5 };
        private static readonly int[] RunArms = { 3, 3, 3, 3, 3, 8, 8, 8, 8, 8 };

        public static List<Row> Rows;

        public static void Splice(PngFile sheet)
        {
            if (sheet.Height != SheetHeight)
            {
                throw new InvalidOperationException($"expected the {SheetHeight}px sheet verbs leaves; this one is {sheet.Height}px");
            }

            foreach (Plain p in Plains)
            {
                p.Frames = new Frame[p.Length];
                for (int k = 0; k < p.Length; k++)
                {
                    p.Frames[k] = Frame.Cut(sheet, k * p.Cell, p.SheetRow * FrameHeight, p.Cell, FrameHeight);
                }
            }

            Rows = new List<Row>();
            List<(Row Row, Frame[] Cells)> built = new List<(Row, Frame[])>();

            //--- The plain rows: the fist where it already is.
            foreach (Plain p in Plains)
            {
                Row low = new Row { State = p.State, SheetRow = p.SheetRow, Cell = p.Cell, Length = p.Length, Grip = new int[p.Length][], OverSize = FistCell, Over = new Frame[p.Length] };
                for (int k = 0; k < p.Length; k++)
                {
                    (int x, int y) = Fist(p.Frames[k], p.FistFrom, p.FistTo);
                    low.Grip[k] = new[] { x, y };
                    low.Over[k] = Patch(Arm(p.Frames[k], 0, 0, p.Cell, FrameHeight, 1), x, y, FistCell, 7);
                }
                Rows.Add(low);
            }

            Plain walk = Plains[1], run = Plains[2];
            Frame body = walk.Frames[0];
            (int bodyBeltX, int bodyBeltY) = Belt(body, walk);

            //--- The walking body with its forearm lifted, and the fist where the turn takes it.
            (int fx, int fy) = Fist(body, walk.FistFrom, walk.FistTo);
            Frame lifted = Frame.Over(body.Where((x, y) => !WalkForearm(x, y)), body.Where(WalkForearm).Rotate(HighDegrees, WalkElbowX + 0.5, WalkElbowY + 0.5));
            (int hx, int hy) = Turn(fx, fy, WalkElbowX, WalkElbowY, HighDegrees);
            Frame liftedFist = Patch(Arm(lifted, 0, 0, walk.Cell, FrameHeight, 1), hx, hy, FistCell, 7);

            //--- Both forearms of the walking body as it is, to lie over an armful.
            Frame hug = Frame.Over(Arm(body, 49, 62, walk.Cell, 80, 2), Arm(body, 0, 68, 40, 86, 2));
            Frame hugArms = Patch(hug, ArmsGripX, ArmsGripY, ArmsCell, ArmsCell);

            int next = FirstRow;
            foreach (string carry in new[] { "High", "Arms" })
            {
                foreach (Plain p in Plains)
                {
                    Row row = new Row { State = p.State, Carry = carry, SheetRow = next++, Cell = p.Cell, Length = p.Length, Grip = new int[p.Length][], Over = new Frame[p.Length] };
                    row.OverSize = carry == "High" ? FistCell : ArmsCell;
                    Frame[] cells = new Frame[p.Length];

                    for (int k = 0; k < p.Length; k++)
                    {
                        (int beltX, int beltY) = Belt(p.Frames[k], p);
                        Frame cell = new Frame(p.Cell, FrameHeight);
                        cell.StampClipped(Legs(p.Frames[k], beltY), 0, 0);

                        if (p == run)
                        {
                            Frame hero = run.Frames[carry == "High" ? RunHigh[k] : RunArms[k]];
                            (_, int heroY) = Belt(hero, run);
                            int dx = 0, dy = beltY - heroY;
                            cell.StampClipped(carry == "High" ? Torso(hero, heroY, 0, 44) : Torso(hero, heroY, 50, run.Cell), dx, dy);

                            if (carry == "High")
                            {
                                (int x, int y) = Fist(hero, 25, 45);
                                row.Grip[k] = new[] { x + dx, y + dy };
                                row.Over[k] = Patch(Arm(hero, 60, 20, run.Cell, 50, 1), x, y, FistCell, 7);
                            }
                            else
                            {
                                (int x, int y) = Fist(hero, 62, 84);
                                row.Grip[k] = new[] { x - 10 + dx, y - 3 + dy };
                                row.Over[k] = Patch(Arm(hero, 50, 60, run.Cell, 86, 2), x - 10, y - 3, ArmsCell, ArmsCell);
                            }
                        }
                        else
                        {
                            int dx = beltX - bodyBeltX, dy = beltY - bodyBeltY;
                            cell.StampClipped(Torso(carry == "High" ? lifted : body, bodyBeltY, 18, 42), dx, dy);
                            row.Grip[k] = carry == "High" ? new[] { hx + dx, hy + dy } : new[] { ArmsGripX + dx, ArmsGripY + dy };
                            row.Over[k] = carry == "High" ? liftedFist : hugArms;
                        }

                        cell.DropSpecks(2);
                        cells[k] = cell;
                    }

                    Rows.Add(row);
                    built.Add((row, cells));
                }
            }

            //--- The new rows, then a strip of hand cells for every row that has them.
            int strips = 0;
            foreach (Row row in Rows)
            {
                strips += row.OverSize;
            }

            sheet.InsertRows(LooseFramesTop, (built.Count * FrameHeight) + strips);

            foreach ((Row row, Frame[] cells) in built)
            {
                for (int k = 0; k < cells.Length; k++)
                {
                    cells[k].StampInto(sheet, k * row.Cell, row.SheetRow * FrameHeight);
                }
            }

            int top = (FirstRow + built.Count) * FrameHeight;
            foreach (Row row in Rows)
            {
                row.OverY = top;
                for (int k = 0; k < row.Over.Length; k++)
                {
                    row.Over[k].StampInto(sheet, k * row.OverSize, top);
                }
                top += row.OverSize;
            }

            Inserted = (built.Count * FrameHeight) + strips;
        }

        /// <summary>How many pixel rows the sheet grew by.</summary>
        public static int Inserted;

        //--- Parts.

        /// <summary>The frame under the belt, with no arm hanging across it: skin goes, and whatever then hangs loose of the legs.</summary>
        private static Frame Legs(Frame f, int beltY)
        {
            Frame legs = f.Where((x, y) => y > beltY && !Skin(f, x, y));
            legs.KeepConnectedFrom(beltY + 22);
            return legs;
        }

        /// <summary>The frame down to the belt, and any arm of it that hangs lower between two columns.</summary>
        private static Frame Torso(Frame f, int beltY, int armFrom, int armTo)
        {
            Frame arm = Arm(f, armFrom, beltY - 6, armTo, beltY + 12, 2);
            return f.Where((x, y) => y <= beltY || arm.Solid(x, y));
        }

        /// <summary>Skin inside a box, grown by a few pixels of the dark and grey beside it: the straps and the wristband.</summary>
        private static Frame Arm(Frame f, int left, int top, int right, int bottom, int grow)
        {
            bool[] arm = new bool[f.Width * f.Height];
            for (int y = Math.Max(0, top); y < Math.Min(f.Height, bottom); y++)
            {
                for (int x = Math.Max(0, left); x < Math.Min(f.Width, right); x++)
                {
                    arm[y * f.Width + x] = Skin(f, x, y);
                }
            }

            for (int pass = 0; pass < grow; pass++)
            {
                bool[] more = (bool[])arm.Clone();
                for (int y = Math.Max(1, top); y < Math.Min(f.Height - 1, bottom); y++)
                {
                    for (int x = Math.Max(1, left); x < Math.Min(f.Width - 1, right); x++)
                    {
                        int i = y * f.Width + x;
                        if (!arm[i] && f.Solid(x, y) && !Blue(f, x, y) && (arm[i - 1] || arm[i + 1] || arm[i - f.Width] || arm[i + f.Width]))
                        {
                            more[i] = true;
                        }
                    }
                }
                arm = more;
            }

            return f.Where((x, y) => arm[y * f.Width + x]);
        }

        /// <summary>A square cell about a point, holding what lies within reach of it.</summary>
        private static Frame Patch(Frame part, int cx, int cy, int size, int reach)
        {
            Frame cell = new Frame(size, size);
            int half = size / 2;
            for (int y = 0; y < size; y++)
            {
                for (int x = 0; x < size; x++)
                {
                    int sx = cx - half + x, sy = cy - half + y;
                    bool near = ((sx - cx) * (sx - cx)) + ((sy - cy) * (sy - cy)) <= reach * reach || reach >= size;
                    if (near && sx >= 0 && sy >= 0 && sx < part.Width && sy < part.Height && part.Solid(sx, sy))
                    {
                        Buffer.BlockCopy(part.Px, (sy * part.Width + sx) * 4, cell.Px, (y * size + x) * 4, 4);
                    }
                }
            }
            return cell;
        }

        //--- Measures.

        private static bool Skin(Frame f, int x, int y)
        {
            if (!f.Solid(x, y))
            {
                return false;
            }
            int i = (y * f.Width + x) * 4;
            int r = f.Px[i], g = f.Px[i + 1], b = f.Px[i + 2];
            return r > 95 && r - b > 24 && r >= g;
        }

        private static bool Blue(Frame f, int x, int y)
        {
            int i = (y * f.Width + x) * 4;
            return f.Px[i + 2] - f.Px[i] > 40;
        }

        private static bool Grey(Frame f, int x, int y)
        {
            if (!f.Solid(x, y))
            {
                return false;
            }
            int i = (y * f.Width + x) * 4;
            int r = f.Px[i], g = f.Px[i + 1], b = f.Px[i + 2];
            return r > 55 && r < 215 && Math.Abs(r - g) < 18 && Math.Abs(g - b) < 18;
        }

        /// <summary>The belt's lowest row between two columns, and the middle of its grey: down from the greyest row to where the grey runs out.</summary>
        private static (int X, int Bottom) Belt(Frame f, Plain p)
        {
            int[] grey = new int[f.Height];
            int most = p.BeltFrom;
            for (int y = p.BeltFrom; y < p.BeltTo; y++)
            {
                for (int x = p.BeltLeft; x < Math.Min(f.Width, p.BeltRight); x++)
                {
                    grey[y] += Grey(f, x, y) ? 1 : 0;
                }
                most = grey[y] > grey[most] ? y : most;
            }

            if (grey[most] < 5)
            {
                throw new InvalidOperationException("no belt found");
            }

            int bottom = most;
            while (bottom + 1 < p.BeltTo && grey[bottom + 1] >= Math.Max(3, 0.4 * grey[most]))
            {
                bottom++;
            }

            long sum = 0, n = 0;
            for (int y = bottom - 4; y <= bottom; y++)
            {
                for (int x = p.BeltLeft; x < Math.Min(f.Width, p.BeltRight); x++)
                {
                    if (Grey(f, x, y))
                    {
                        sum += x;
                        n++;
                    }
                }
            }
            return ((int)Math.Round(sum / (double)n), bottom);
        }

        /// <summary>The fist farthest ahead between two rows: the middle of the skin within eight columns of its knuckles.</summary>
        private static (int X, int Y) Fist(Frame f, int from, int to)
        {
            int tip = -1, tipY = 0;
            for (int y = from; y < to; y++)
            {
                for (int x = f.Width - 1; x > tip; x--)
                {
                    if (Skin(f, x, y))
                    {
                        tip = x;
                        tipY = y;
                        break;
                    }
                }
            }

            if (tip < 0)
            {
                throw new InvalidOperationException("no fist found");
            }

            long sx = 0, sy = 0, n = 0;
            for (int y = Math.Max(from, tipY - 7); y < Math.Min(to, tipY + 8); y++)
            {
                for (int x = tip - 7; x <= tip; x++)
                {
                    if (x >= 0 && Skin(f, x, y))
                    {
                        sx += x;
                        sy += y;
                        n++;
                    }
                }
            }
            return ((int)Math.Round(sx / (double)n), (int)Math.Round(sy / (double)n));
        }

        /// <summary>Where Frame.Rotate takes a point.</summary>
        private static (int X, int Y) Turn(int x, int y, int px, int py, double degrees)
        {
            double t = degrees * (Math.PI / 180.0), c = Math.Cos(t), s = Math.Sin(t);
            double dx = x - px, dy = y - py;
            return ((int)Math.Round(px + (c * dx) - (s * dy)), (int)Math.Round(py + (s * dx) + (c * dy)));
        }

        /// <summary>True when every pixel above the new rows is as it was and every pixel from the loose frames down is there, lower.</summary>
        public static bool KeptEverything(PngFile before, PngFile after)
        {
            int stride = before.Width * 4;
            int split = LooseFramesTop * stride;
            int moved = Inserted * stride;

            return before.Width == after.Width
                && after.Height == before.Height + Inserted
                && before.Pixels.AsSpan(0, split).SequenceEqual(after.Pixels.AsSpan(0, split))
                && before.Pixels.AsSpan(split).SequenceEqual(after.Pixels.AsSpan(split + moved));
        }
    }
}
