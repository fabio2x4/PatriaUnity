using System;
using System.Collections.Generic;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;

namespace PMGuanabo2x4
{
    /// <summary>
    /// Where one piece of ground meets the next. Each piece is drawn on its own, so where they meet the hatching and
    /// the paper changed in one column: a hard line down the ground, the tread and the lip. Here the left piece is
    /// faded out over the first SeamWidth columns of the right one, the right piece's own depth plus a Part, so the
    /// eye crosses from one drawing to the other. Where the left piece runs under the right (a tread's ten pixels)
    /// its own columns are used; past its edge it is mirrored, which the ballpoint's level strokes do not show.
    /// </summary>
    public partial class Level
    {
        private readonly List<Seam> seams = new List<Seam>();
        private readonly List<Seam> lipSeams = new List<Seam>();

        /// <summary>How far into the right piece the left one fades.</summary>
        private const int SeamWidth = 24;

        /// <summary>A left piece starting this far before the right one's edge, or touching it, meets it.</summary>
        private const int SeamReach = 16;

        /// <summary>More rows than this where one edge is ink and the other is not, and the two are not one ground: a step, a cliff, a wall.</summary>
        private const int SeamMismatch = 12;

        private sealed class Seam
        {
            public Texture2D Picture;
            public Vector2 At;
            public int Join;
            public Func<bool> Shown;
            public Func<float> Depth;
            public Func<Color> Ink;
        }

        /// <summary>After SettleDepths: finds every pair of pieces of ground that meet, solid or tread, and their lips.</summary>
        private void FindSeams()
        {
            seams.Clear();
            lipSeams.Clear();

            for (int i = 0; i < StillObjects.Count; i++)
            {
                StillObject a = StillObjects[i];

                for (int j = 0; j < StillObjects.Count; j++)
                {
                    StillObject b = StillObjects[j];

                    if (i == j || !Flat(a) || !Flat(b) || !Meets(a.Texture, a.Position, b.Texture, b.Position))
                    {
                        continue;
                    }

                    int join = (int)b.Position.X;

                    if (OutsideCut(a.Cut, join) || OutsideCut(b.Cut, join))
                    {
                        continue;
                    }

                    StillObject left = a, right = b;
                    Func<bool> shown = () => Drawn(left) && Drawn(right);
                    seams.Add(new Seam
                    {
                        Picture = a.Texture, At = a.Position, Join = join, Shown = shown,
                        Depth = () => Math.Max(0.0f, Math.Min(left.DrawDepth, right.DrawDepth) - Depths.Part),
                        Ink = () => left.Tint * Math.Min(left.Presence, right.Presence),
                    });

                    //--- A lip goes with its piece: its grass leaves too little ink on its edges to test, and its piece has met the next.
                    if (a.FrontPlate != null && b.FrontPlate != null)
                    {
                        lipSeams.Add(new Seam { Picture = a.FrontPlate, At = a.Position, Join = join, Shown = shown, Depth = () => 0.0f, Ink = () => Color.White });
                    }
                }
            }

            for (int i = 0; i < depthProps.Count; i++)
            {
                DepthProp a = depthProps[i];

                for (int j = 0; j < depthProps.Count; j++)
                {
                    DepthProp b = depthProps[j];

                    if (i == j || !a.Fixed || !b.Fixed || a.Scale != 1.0f || b.Scale != 1.0f || !Meets(a.Picture, a.Position, b.Picture, b.Position))
                    {
                        continue;
                    }

                    DepthProp left = a, right = b;
                    Func<bool> shown = () => !left.SideGone && !right.SideGone && DepthPropOnScreen(right);
                    seams.Add(new Seam
                    {
                        Picture = a.Picture, At = a.Position, Join = (int)b.Position.X, Shown = shown,
                        Depth = () => Math.Max(0.0f, Math.Min(left.DrawAt, right.DrawAt) - Depths.Part),
                        Ink = () => Color.White,
                    });

                    //--- A lip goes with its tread, as above.
                    if (a.Front != null && b.Front != null)
                    {
                        lipSeams.Add(new Seam { Picture = a.Front, At = a.Position, Join = (int)b.Position.X, Shown = shown, Depth = () => 0.0f, Ink = () => Color.White });
                    }
                }
            }

            if (Game2x4.Trace != null)
            {
                Game2x4.Trace.WriteLine("    seams: " + seams.Count + " between pieces of ground, " + lipSeams.Count + " between their lips");
            }
        }

        /// <summary>A piece a seam can be laid against: drawn where it stands, unturned, at its own size.</summary>
        private static bool Flat(StillObject solid)
        {
            return solid.Texture != null && solid.DrawScale == 1.0f && solid.TurnId == null && solid.ShownSpan == null && solid.HiddenSpan == null && solid.Width >= 400;
        }

        private static bool Drawn(StillObject solid)
        {
            return solid.ActiveInScreen && solid.Visible && !solid.SideGone && solid.Presence > 0.0f;
        }

        private static bool OutsideCut(float[] cut, int join)
        {
            return cut != null && cut.Length >= 2 && (join < cut[0] || join >= cut[1]);
        }

        /// <summary>True when b starts at a's right edge, or up to SeamReach inside it, and their edges are ink on the same rows.</summary>
        private static bool Meets(Texture2D a, Vector2 aAt, Texture2D b, Vector2 bAt)
        {
            float right = aAt.X + a.Width;

            if (bAt.X > right || bAt.X < right - SeamReach || bAt.X <= aAt.X || b.Width < SeamWidth * 2)
            {
                return false;
            }

            //--- The column of a under b's first, and b's first, row by row in the world.
            int under = (int)(bAt.X - aAt.X);
            Color[] edgeA = new Color[a.Height];
            Color[] edgeB = new Color[b.Height];
            a.GetData(0, new Rectangle(Math.Min(under, a.Width - 1), 0, 1, a.Height), edgeA, 0, a.Height);
            b.GetData(0, new Rectangle(0, 0, 1, b.Height), edgeB, 0, b.Height);

            int top = (int)Math.Min(aAt.Y, bAt.Y);
            int bottom = (int)Math.Max(aAt.Y + a.Height, bAt.Y + b.Height);
            int mismatch = 0, shared = 0;

            for (int y = top; y < bottom; y++)
            {
                int ya = y - (int)aAt.Y, yb = y - (int)bAt.Y;
                bool inkA = ya >= 0 && ya < a.Height && edgeA[ya].A > 128;
                bool inkB = yb >= 0 && yb < b.Height && edgeB[yb].A > 128;

                if (inkA != inkB)
                {
                    mismatch++;
                }
                else if (inkA)
                {
                    shared++;
                }
            }

            return shared > 0 && mismatch <= SeamMismatch;
        }

        /// <summary>In the world batch, over the pieces they join.</summary>
        private void DrawSeams(SpriteBatch spriteBatch)
        {
            for (int i = 0; i < seams.Count; i++)
            {
                if (seams[i].Shown())
                {
                    DrawSeam(spriteBatch, seams[i]);
                }
            }
        }

        /// <summary>In the front pass, after every lip.</summary>
        private void DrawLipSeams(SpriteBatch spriteBatch)
        {
            for (int i = 0; i < lipSeams.Count; i++)
            {
                if (lipSeams[i].Shown())
                {
                    DrawSeam(spriteBatch, lipSeams[i]);
                }
            }
        }

        /// <summary>One column at a time, the left piece's weight falling from whole at the join to nothing SeamWidth on.</summary>
        private static void DrawSeam(SpriteBatch spriteBatch, Seam seam)
        {
            Texture2D picture = seam.Picture;
            int edge = (int)seam.At.X + picture.Width;
            float depth = seam.Depth();
            Color ink = seam.Ink();

            for (int k = 0; k < SeamWidth; k++)
            {
                int x = seam.Join + k;
                float weight = 1.0f - ((k + 0.5f) / SeamWidth);
                weight = weight * weight * (3.0f - (2.0f * weight));

                //--- Its own column while it runs under the right piece; past its edge, mirrored back into it.
                int column = x < edge ? x - (int)seam.At.X : picture.Width - 1 - (x - edge);

                if (column < 0 || column >= picture.Width)
                {
                    continue;
                }

                spriteBatch.Draw(picture, new Vector2(x, seam.At.Y), new Rectangle(column, 0, 1, picture.Height), ink * weight, 0.0f, Vector2.Zero, 1.0f, SpriteEffects.None, depth);
            }
        }
    }
}
