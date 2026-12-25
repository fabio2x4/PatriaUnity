using System.Collections.Generic;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;

namespace PMGuanabo2x4.Services
{
    /// <summary>The box round what a picture actually draws, measured from its alpha once per texture, so a body's sides are its drawing's.</summary>
    public static class OpaqueBox
    {
        //--- Half opaque counts as drawn; a row or column with fewer drawn pixels than this is a stray stroke and does not widen the box.
        private const byte Solid = 128;
        private const int Stray = 3;

        private static readonly Dictionary<Texture2D, Rectangle> measured = new Dictionary<Texture2D, Rectangle>();

        /// <summary>The drawn part of the texture in its own pixels; the whole texture if nothing in it is drawn.</summary>
        public static Rectangle Of(Texture2D texture)
        {
            Rectangle box;

            if (measured.TryGetValue(texture, out box))
            {
                return box;
            }

            int w = texture.Width, h = texture.Height;
            Color[] pixels = new Color[w * h];
            texture.GetData(pixels);

            int[] columns = new int[w];
            int[] rows = new int[h];

            for (int y = 0; y < h; y++)
            {
                for (int x = 0; x < w; x++)
                {
                    if (pixels[(y * w) + x].A >= Solid)
                    {
                        columns[x]++;
                        rows[y]++;
                    }
                }
            }

            int left = First(columns, Stray), right = Last(columns, Stray), top = First(rows, Stray), bottom = Last(rows, Stray);
            box = left < 0 || top < 0 ? new Rectangle(0, 0, w, h) : new Rectangle(left, top, right - left + 1, bottom - top + 1);
            measured[texture] = box;
            return box;
        }

        private static int First(int[] counts, int least)
        {
            for (int i = 0; i < counts.Length; i++)
            {
                if (counts[i] >= least)
                {
                    return i;
                }
            }

            return -1;
        }

        private static int Last(int[] counts, int least)
        {
            for (int i = counts.Length - 1; i >= 0; i--)
            {
                if (counts[i] >= least)
                {
                    return i;
                }
            }

            return -1;
        }
    }
}
