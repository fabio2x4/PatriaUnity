using System;
using System.Collections.Generic;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Sprites;

namespace PMGuanabo2x4
{
    public partial class PushableObject
    {
        /// <summary>A picture's drawn edge: each row's first and last drawn column and each column's top row, -1 where nothing is drawn.</summary>
        private sealed class Outline
        {
            public short[] RowLeft, RowRight, ColumnTop;
        }

        private static readonly Dictionary<Texture2D, Outline> outlines = new Dictionary<Texture2D, Outline>();

        //--- Half opaque counts as drawn; a row with fewer drawn pixels than this is a stray stroke.
        private const byte Opaque = 128;
        private const int StrayRow = 3;

        /// <summary>True when the level gave its box by hand (a cart's bed, not its handles): then the box is what he meets.</summary>
        private bool boxAuthored;

        private static Outline OutlineOf(Texture2D texture)
        {
            if (outlines.TryGetValue(texture, out Outline o))
            {
                return o;
            }

            int w = texture.Width, h = texture.Height;
            Color[] pixels = new Color[w * h];
            texture.GetData(pixels);
            o = new Outline { RowLeft = new short[h], RowRight = new short[h], ColumnTop = new short[w] };

            for (int x = 0; x < w; x++)
            {
                o.ColumnTop[x] = -1;
            }

            for (int y = 0; y < h; y++)
            {
                int first = -1, last = -1, count = 0;

                for (int x = 0; x < w; x++)
                {
                    if (pixels[(y * w) + x].A < Opaque)
                    {
                        continue;
                    }

                    count++;
                    last = x;
                    first = first < 0 ? x : first;
                    if (o.ColumnTop[x] < 0)
                    {
                        o.ColumnTop[x] = (short)y;
                    }
                }

                bool kept = count >= StrayRow;
                o.RowLeft[y] = (short)(kept ? first : -1);
                o.RowRight[y] = (short)(kept ? last + 1 : -1);
            }

            outlines[texture] = o;
            return o;
        }

        /// <summary>Where a point of the picture is drawn: a leaning body turns about its foot (PushableObject.Rolling.cs Draw).</summary>
        private Vector2 Drawn(float x, float y, Vector2 foot, float cos, float sin)
        {
            float dx = (x - foot.X) * scale, dy = (y - foot.Y) * scale;
            return position + (foot * scale) + new Vector2((dx * cos) - (dy * sin), (dx * sin) + (dy * cos));
        }

        /// <summary>The player's drawing, not his whole cell.</summary>
        protected override Rectangle HisBox(Sprite sprite)
        {
            return sprite is UserControlledSprite ? sprite.ContactRectangle : sprite.CollisionRectangle;
        }

        /// <summary>
        /// To the player, its drawn faces across his height and, leaning, its drawn top under him (Fabio, 2026-12-15: the log in L1 stopped
        /// him a hand short, its box upright under a slanting log); empty where his height crosses none of it. Anything else meets its box.
        /// </summary>
        protected override Rectangle MeetBox(Sprite sprite, Rectangle his)
        {
            Rectangle box = CollisionRectangle;

            if (!(sprite is UserControlledSprite) || boxAuthored || hanging || Hidden || isRoller || wheel != null || skin != null)
            {
                return box;
            }

            Outline o = OutlineOf(Texture);
            Vector2 foot = new Vector2(Texture.Width / 2.0f, Texture.Height);
            float cos = (float)Math.Cos(rotation), sin = (float)Math.Sin(rotation);

            //--- On it, he stands on its box's top edge turned with the picture: a floor his width under his feet, so only the vertical pass meets him.
            if (OnTop(sprite, his, box, foot, cos, sin, out int floor))
            {
                return new Rectangle(his.Left, floor, his.Width, Math.Max(1, Math.Max(box.Bottom, floor + his.Height) - floor));
            }
            float left = float.MaxValue, right = float.MinValue, top = float.MaxValue, highest = float.MaxValue;
            float bandTop = his.Top, bandBottom = his.Bottom + 2;

            for (int y = 0; y < o.RowLeft.Length; y += 2)
            {
                if (o.RowLeft[y] < 0)
                {
                    continue;
                }

                Vector2 a = Drawn(o.RowLeft[y], y, foot, cos, sin);
                Vector2 b = Drawn(o.RowRight[y], y, foot, cos, sin);

                if (a.Y >= bandTop && a.Y <= bandBottom)
                {
                    left = Math.Min(left, a.X);
                    right = Math.Max(right, a.X);
                }

                if (b.Y >= bandTop && b.Y <= bandBottom)
                {
                    left = Math.Min(left, b.X);
                    right = Math.Max(right, b.X);
                }
            }

            if (left > right)
            {
                return Rectangle.Empty;
            }

            if (rotation == 0.0f)
            {
                //--- Level, it is never met wider than its box was: only the empty corners of a round end give way.
                left = Math.Max(left, box.Left);
                right = Math.Min(right, box.Right);
                top = box.Top;
            }
            else
            {
                for (int x = 0; x < o.ColumnTop.Length; x += 2)
                {
                    if (o.ColumnTop[x] < 0)
                    {
                        continue;
                    }

                    Vector2 p = Drawn(x, o.ColumnTop[x], foot, cos, sin);
                    highest = Math.Min(highest, p.Y);
                    if (p.X >= his.Left && p.X <= his.Right)
                    {
                        top = Math.Min(top, p.Y);
                    }
                }

                top = top == float.MaxValue ? highest : top;
            }

            int l = (int)Math.Round(left), r = (int)Math.Round(right), t = (int)Math.Round(top);

            //--- Coming down beside its top, not over it: no ledge to catch on, its face meets him once he is below its top.
            if (sprite.previousBottom <= t + 1)
            {
                return Rectangle.Empty;
            }

            return r <= l || box.Bottom <= t ? Rectangle.Empty : new Rectangle(l, t, r - l, box.Bottom - t);
        }

        /// <summary>
        /// True when he is on its top (Fabio, 2026-12-15: Martí shook on the leaning log, the box under him narrowing to its high end): his middle over the
        /// box's top edge, turned about the foot as the picture is, and his feet at or above it, give or take a step. floor is the edge's height under his middle.
        /// </summary>
        private bool OnTop(Sprite sprite, Rectangle his, Rectangle box, Vector2 foot, float cos, float sin, out int floor)
        {
            floor = 0;
            Vector2 local = (new Vector2(box.Left, box.Top) - position) / scale;
            Vector2 a = Drawn(local.X, local.Y, foot, cos, sin);
            Vector2 b = Drawn(local.X + (box.Width / scale), local.Y, foot, cos, sin);
            float lo = Math.Min(a.X, b.X), hi = Math.Max(a.X, b.X), overhang = his.Width * 0.25f;

            //--- His middle over it, or a quarter of him past its end; further out he goes over the end.
            if (his.Center.X < lo - overhang || his.Center.X > hi + overhang || hi - lo < 1.0f)
            {
                return false;
            }

            float middle = MathHelper.Clamp(his.Center.X, lo, hi);
            float y = a.Y + ((b.Y - a.Y) * (middle - a.X) / (b.X - a.X));
            floor = (int)Math.Round(y);
            return sprite.previousBottom <= floor + sprite.StepHeight && his.Bottom >= floor - sprite.StepHeight;
        }

        /// <summary>The face and top he meets it by, for his hands on it; its box when he meets none of it.</summary>
        public Rectangle FaceFor(UserControlledSprite him)
        {
            Rectangle face = MeetBox(him, him.ContactRectangle);
            return face.IsEmpty ? CollisionRectangle : face;
        }
    }
}
