using System;
using System.Collections.Generic;

namespace SheetSplice
{
    /// <summary>
    /// SS001SZ rows 20 to 23, the verbs drawn out longer from the sheet's own pixels: Crouch (seven frames down to
    /// all fours), LieDown (seven: a knee, kneeling, sitting, lying back, and MK3's own fall onto his back), Crawl (eight,
    /// the near leg pushing out and drawn in on hands and knees) and Throw (eight, an overhand throw). Rows 20 and 21
    /// are wiped and redrawn; 22 and 23 open under them, and the loose frames move down two rows.
    /// </summary>
    public static class VerbRows
    {
        public const int FrameHeight = 160;
        public const int CrouchRow = 19, LieRow = 20, CrawlRow = 21, ThrowRow = 22;   // zero-based
        public const int CrouchCell = 110, LieCell = 135, CrawlCell = 110, ThrowCell = 110;

        /// <summary>The sheet as the first Crouch and LieDown left it.</summary>
        public const int SheetHeight = 4708;
        public const int RedrawTop = CrouchRow * FrameHeight;
        public const int LooseFramesTop = CrawlRow * FrameHeight;

        public const int FeetY = 157;

        /// <summary>Where each row is anchored in its cells, for the game to place them by: all fours' hands, the crawl's hands, the hip lying, the throwing feet.</summary>
        public const int CrouchAt = 48, CrawlHandsX = 107, LieHipX = 62, ThrowFeetX = 41;

        //--- The loose frames, in the sheet before the rows open.
        private const int GoingDownTop = 3590, GoingDownHeight = 130;
        private static readonly (int Left, int Right)[] GoingDown = { (24, 73), (129, 188), (239, 299), (333, 424), (436, 541), (569, 628), (678, 739) };
        private const int ThrowingTop = 3729, ThrowingHeight = 180;
        private static readonly (int Left, int Right)[] Throwing = { (9, 85), (114, 191), (220, 297), (329, 400), (442, 500) };

        private const int WalkWidth = 70, ExertForceRow = 2, ExertForceWidth = 90, MorphRow = 6, MorphWidth = 105;

        /// <summary>Where ExertForce frame 3's belt is, and the hip its torso leans about.</summary>
        private const int KneelBeltY = 112, KneelHipX = 32;

        /// <summary>Where all fours' near leg leaves the hip in the leg-back frame.</summary>
        private const int LegCutX = 38, LegHipX = 40, LegHipY = 80;

        /// <summary>The walking hip, where the lying figure bends.</summary>
        private const int WalkHipX = 35, WalkBeltY = 85;

        public static int CrouchFrames, LieFrames, CrawlFrames, ThrowFrames;

        public static void Splice(PngFile sheet, PngFile falling)
        {
            if (sheet.Height != SheetHeight)
            {
                throw new InvalidOperationException($"expected the {SheetHeight}px sheet the first Crouch and LieDown leave; this one is {sheet.Height}px");
            }

            Frame[] crouch = Crouch(sheet, out int[] crouchX);
            Frame[] crawl = Crawl(sheet);
            Frame[] lie = Lie(sheet, falling);
            Frame[] throwing = Throw(sheet, out int[] throwX);

            //--- Transparent white over the two old rows, the same empty pixel as the rest of the sheet.
            for (int i = RedrawTop * sheet.Width * 4; i < LooseFramesTop * sheet.Width * 4; i += 4)
            {
                sheet.Pixels[i] = 255;
                sheet.Pixels[i + 1] = 255;
                sheet.Pixels[i + 2] = 255;
                sheet.Pixels[i + 3] = 0;
            }

            sheet.InsertRows(LooseFramesTop, 2 * FrameHeight);

            Lay(sheet, CrouchRow, CrouchCell, crouch, k => crouchX[k]);
            Lay(sheet, CrawlRow, CrawlCell, crawl, k => CrawlHandsX - crawl[k].Width);
            Lay(sheet, ThrowRow, ThrowCell, throwing, k => throwX[k]);
            LayLie(sheet, lie);

            CrouchFrames = crouch.Length;
            LieFrames = lie.Length - 1;
            CrawlFrames = crawl.Length;
            ThrowFrames = throwing.Length;
        }

        /// <summary>Trimmed frames along a row, each at the x given, feet on the line.</summary>
        private static void Lay(PngFile sheet, int row, int cell, Frame[] frames, Func<int, int> left)
        {
            if (frames.Length * cell > sheet.Width)
            {
                throw new InvalidOperationException($"row {row + 1} is wider than the sheet");
            }

            for (int k = 0; k < frames.Length; k++)
            {
                Frame c = new Frame(cell, FrameHeight);
                c.Stamp(frames[k], left(k), FeetY - frames[k].Height);
                c.DropSpecks(2);
                c.StampInto(sheet, k * cell, row * FrameHeight);
            }
        }

        /// <summary>Stance, down to one knee, kneeling, leaning twice to put the hands down, a hand down, and all fours; placed by the middle of the body.</summary>
        private static Frame[] Crouch(PngFile sheet, out int[] left)
        {
            Frame kneel = ExertForce(sheet, 2);
            Frame[] raw = { ExertForce(sheet, 0), ExertForce(sheet, 1), kneel, Lean(kneel, 22), Lean(kneel, 45),
                            GoingDownFrame(sheet, 5).Flip(), GoingDownFrame(sheet, 2).Flip() };

            int[] anchor = new int[raw.Length];
            for (int k = 0; k < raw.Length; k++)
            {
                anchor[k] = k == 3 || k == 4 ? LeanPad + Middle(kneel) : Middle(raw[k]);
            }

            Frame[] frames = new Frame[raw.Length];
            left = new int[raw.Length];
            for (int k = 0; k < raw.Length; k++)
            {
                (int l, _, _, _) = Extent(raw[k]);
                frames[k] = Trim(raw[k]);
                left[k] = CrouchAt - (anchor[k] - l);
            }

            return frames;
        }

        /// <summary>Hands and knees, the hands kept: all fours, the near leg out by degrees, stretched, and drawn in again.</summary>
        private static Frame[] Crawl(PngFile sheet)
        {
            Frame back = GoingDownFrame(sheet, 3).Flip();
            Frame[] raw = { GoingDownFrame(sheet, 2).Flip(), Leg(back, -24), Leg(back, -12), back, GoingDownFrame(sheet, 4).Flip(), Leg(back, 6), Leg(back, -6), Leg(back, -18) };
            return Array.ConvertAll(raw, Trim);
        }

        /// <summary>
        /// The last three frames of MK3's Falling, in tools/sprites/sources/MK3Falling.png: cut unchanged from
        /// E:\DVLPMNT\XNA\MK3_SubZero.gif (x 345, y 3880, 400 by 80), its orange made clear. Reclining, flat, settled.
        /// </summary>
        private static readonly (int Left, int Right)[] Falling = { (0, 121), (131, 257), (267, 399) };
        private const int FallingHeight = 80;

        /// <summary>Where the feet come to in the cell once he is down, as far as the sitting figure's reach.</summary>
        private const int LyingFeetX = 134;

        /// <summary>
        /// Down to one knee, kneeling, Walk frame 7 sitting with its legs out ahead and lying back 30 degrees about its
        /// hip, then MK3's own fall: reclining, flat on his back, settled. The last entry is the turned lying frame the
        /// floor of the sitting ones is read from.
        /// </summary>
        private static Frame[] Lie(PngFile sheet, PngFile falling)
        {
            Frame[] fall = Array.ConvertAll(Falling, f => Frame.Cut(falling, f.Left, 0, f.Right - f.Left, FallingHeight));
            return new[] { ExertForce(sheet, 1), ExertForce(sheet, 2), Recline(sheet, 6, 0), Recline(sheet, 6, 30), fall[0], fall[1], fall[2], Recline(sheet, 6, 90) };
        }

        private static void LayLie(PngFile sheet, Frame[] lie)
        {
            int count = lie.Length - 1;
            if (count * LieCell > sheet.Width)
            {
                throw new InvalidOperationException("the LieDown row is wider than the sheet");
            }

            (_, _, _, int floor) = Extent(lie[count]);

            for (int k = 0; k < count; k++)
            {
                (int l, int t, _, int b) = Extent(lie[k]);
                Frame part = Trim(lie[k]);
                Frame c = new Frame(LieCell, FrameHeight);

                if (k < 2)
                {
                    c.Stamp(part, LieHipX - (Middle(lie[k]) - l), FeetY - (b - t));
                }
                else if (k < 4)
                {
                    c.Stamp(part, LieHipX - (Pivot - l), FeetY - (floor - t));
                }
                else
                {
                    c.Stamp(part, LyingFeetX - part.Width, FeetY - part.Height);
                }

                c.DropSpecks(2);
                c.StampInto(sheet, k * LieCell, LieRow * FrameHeight);
            }
        }

        /// <summary>Stance, arms up before him, the wind-up overhead, the arm coming over, the release, follow-through, bent over, and recovering.</summary>
        private static Frame[] Throw(PngFile sheet, out int[] left)
        {
            //--- The wind-up stands two pixels taller than the row; five rows out of the raised arms bring it in.
            Frame windup = Trim(ThrowingFrame(sheet, 1)).DropRows(new HashSet<int> { 6, 12, 18, 24, 30 });

            Frame[] raw = { Morph(sheet, 0), ThrowingFrame(sheet, 0), windup, ThrowingFrame(sheet, 2), Morph(sheet, 2),
                            ThrowingFrame(sheet, 3), ThrowingFrame(sheet, 4), Morph(sheet, 1) };

            Frame[] frames = new Frame[raw.Length];
            left = new int[raw.Length];
            for (int k = 0; k < raw.Length; k++)
            {
                (int l, _, _, _) = Extent(raw[k]);
                frames[k] = Trim(raw[k]);
                left[k] = ThrowFeetX - (Feet(raw[k]) - l);
            }

            return frames;
        }

        //--- Sources.

        private static Frame ExertForce(PngFile sheet, int k) { return Frame.Cut(sheet, k * ExertForceWidth, ExertForceRow * FrameHeight, ExertForceWidth, FrameHeight); }

        private static Frame Morph(PngFile sheet, int k) { return Frame.Cut(sheet, k * MorphWidth, MorphRow * FrameHeight, MorphWidth, FrameHeight); }

        private static Frame Walk(PngFile sheet, int k) { return Frame.Cut(sheet, k * WalkWidth, 0, WalkWidth, FrameHeight); }

        private static Frame GoingDownFrame(PngFile sheet, int k)
        {
            return Frame.Cut(sheet, GoingDown[k].Left, GoingDownTop, GoingDown[k].Right - GoingDown[k].Left, GoingDownHeight);
        }

        private static Frame ThrowingFrame(PngFile sheet, int k)
        {
            return Frame.Cut(sheet, Throwing[k].Left, ThrowingTop, Throwing[k].Right - Throwing[k].Left, ThrowingHeight);
        }

        //--- Bodies bent at a joint: the part above it turned about it, the part below left where it was.

        private const int LeanPad = 50, LeanTop = 20;

        /// <summary>The kneeling figure leaning forward from the hip by degrees, on its own legs.</summary>
        private static Frame Lean(Frame kneel, double degrees)
        {
            Frame body = new Frame(200, 200);
            body.Stamp(kneel.Where((x, y) => y >= KneelBeltY), LeanPad, LeanTop);
            Frame torso = new Frame(200, 200);
            torso.Stamp(kneel.Where((x, y) => y < KneelBeltY), LeanPad, LeanTop);
            body.Stamp(torso.Rotate(degrees, LeanPad + KneelHipX + 0.5, LeanTop + KneelBeltY + 0.5), 0, 0);
            return body;
        }

        /// <summary>All fours with the near leg turned about the hip by degrees; positive lifts it.</summary>
        private static Frame Leg(Frame back, double degrees)
        {
            const int padX = 40, padY = 15;
            Frame body = new Frame(160, 160);
            body.Stamp(back.Where((x, y) => x >= LegCutX), padX, padY);
            Frame leg = new Frame(160, 160);
            leg.Stamp(back.Where((x, y) => x < LegCutX), padX, padY);
            body.Stamp(leg.Rotate(degrees, padX + LegHipX + 0.5, padY + LegHipY + 0.5), 0, 0);
            return body;
        }

        /// <summary>The middle of the square a figure is laid on to be turned whole.</summary>
        internal const int Pivot = 150;

        /// <summary>
        /// A walk frame sitting on the floor with its legs out ahead (0), its body lying back about the hip by degrees,
        /// flat at 90. The legs are turned an exact quarter, as is the body at 90; between, the body is turned nearest.
        /// </summary>
        internal static Frame Recline(PngFile sheet, int walkFrame, int degrees)
        {
            Frame upright = Walk(sheet, walkFrame);
            Frame legs = Square(upright.Where((x, y) => y >= WalkBeltY));
            Frame torso = Square(upright.Where((x, y) => y < WalkBeltY));

            Frame c = Anticlockwise(legs);
            c.Stamp(degrees == 90 ? Anticlockwise(torso) : torso.Rotate(-degrees, Pivot + 0.5, Pivot + 0.5), 0, 0);
            return c;
        }

        private static Frame Square(Frame part)
        {
            Frame s = new Frame(2 * Pivot + 1, 2 * Pivot + 1);
            s.Stamp(part, Pivot - WalkHipX, Pivot - WalkBeltY);
            return s;
        }

        private static Frame Anticlockwise(Frame f)
        {
            return f.QuarterTurn().QuarterTurn().QuarterTurn();
        }

        //--- Measures.

        /// <summary>Left, top, and the first column and row past the solid pixels.</summary>
        internal static (int Left, int Top, int Right, int Bottom) Extent(Frame f)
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
            return (left, top, right, bottom);
        }

        internal static Frame Trim(Frame f)
        {
            (int l, int t, int r, int b) = Extent(f);
            Frame trimmed = new Frame(r - l, b - t);
            for (int y = 0; y < trimmed.Height; y++)
            {
                Buffer.BlockCopy(f.Px, ((t + y) * f.Width + l) * 4, trimmed.Px, y * trimmed.Width * 4, trimmed.Width * 4);
            }
            return trimmed;
        }

        /// <summary>The mean column of the solid pixels, rounded: where the body's weight is.</summary>
        private static int Middle(Frame f)
        {
            long sum = 0, n = 0;
            for (int y = 0; y < f.Height; y++)
            {
                for (int x = 0; x < f.Width; x++)
                {
                    if (f.Solid(x, y))
                    {
                        sum += x;
                        n++;
                    }
                }
            }
            return (int)Math.Round(sum / (double)n);
        }

        /// <summary>The mean column of the lowest six rows: where he stands.</summary>
        private static int Feet(Frame f)
        {
            (_, _, _, int b) = Extent(f);
            long sum = 0, n = 0;
            for (int y = b - 6; y < b; y++)
            {
                for (int x = 0; x < f.Width; x++)
                {
                    if (f.Solid(x, y))
                    {
                        sum += x;
                        n++;
                    }
                }
            }
            return (int)Math.Round(sum / (double)n);
        }

        /// <summary>True when every pixel above row 20 is as it was and every pixel from the loose frames down is there, two rows lower.</summary>
        public static bool KeptEverything(PngFile before, PngFile after)
        {
            int stride = before.Width * 4;
            int top = RedrawTop * stride;
            int split = LooseFramesTop * stride;
            int moved = 2 * FrameHeight * stride;

            return before.Width == after.Width
                && after.Height == before.Height + 2 * FrameHeight
                && before.Pixels.AsSpan(0, top).SequenceEqual(after.Pixels.AsSpan(0, top))
                && before.Pixels.AsSpan(split).SequenceEqual(after.Pixels.AsSpan(split + moved));
        }
    }
}
