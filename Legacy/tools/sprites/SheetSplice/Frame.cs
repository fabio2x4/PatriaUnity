using System;
using System.Collections.Generic;

namespace SheetSplice
{
    /// <summary>A loose RGBA frame cut from, or pasted into, a sheet. Alpha 0 is empty.</summary>
    public sealed class Frame
    {
        public readonly int Width;
        public readonly int Height;
        public readonly byte[] Px;

        public Frame(int width, int height)
        {
            Width = width;
            Height = height;
            Px = new byte[width * height * 4];
        }

        public bool Solid(int x, int y) => Px[(y * Width + x) * 4 + 3] > 0;

        public void Clear(int x, int y) => Array.Clear(Px, (y * Width + x) * 4, 4);

        public static Frame Cut(PngFile sheet, int left, int top, int width, int height)
        {
            Frame f = new Frame(width, height);
            for (int y = 0; y < height; y++)
            {
                Buffer.BlockCopy(sheet.Pixels, ((top + y) * sheet.Width + left) * 4, f.Px, y * width * 4, width * 4);
            }
            return f;
        }

        /// <summary>Copies the solid pixels of src over this frame at (dx, dy). Off-frame pixels are an error, not a crop.</summary>
        public void Stamp(Frame src, int dx, int dy)
        {
            for (int y = 0; y < src.Height; y++)
            {
                for (int x = 0; x < src.Width; x++)
                {
                    if (!src.Solid(x, y))
                    {
                        continue;
                    }
                    int tx = x + dx, ty = y + dy;
                    if (tx < 0 || ty < 0 || tx >= Width || ty >= Height)
                    {
                        throw new InvalidOperationException($"part clipped at ({tx},{ty}); widen the cell or move the part");
                    }
                    Buffer.BlockCopy(src.Px, (y * src.Width + x) * 4, Px, (ty * Width + tx) * 4, 4);
                }
            }
        }

        /// <summary>Stamp, but whatever falls off the frame is left out.</summary>
        public void StampClipped(Frame src, int dx, int dy)
        {
            for (int y = 0; y < src.Height; y++)
            {
                for (int x = 0; x < src.Width; x++)
                {
                    int tx = x + dx, ty = y + dy;
                    if (src.Solid(x, y) && tx >= 0 && ty >= 0 && tx < Width && ty < Height)
                    {
                        Buffer.BlockCopy(src.Px, (y * src.Width + x) * 4, Px, (ty * Width + tx) * 4, 4);
                    }
                }
            }
        }

        public void StampInto(PngFile sheet, int left, int top)
        {
            for (int y = 0; y < Height; y++)
            {
                for (int x = 0; x < Width; x++)
                {
                    if (Solid(x, y))
                    {
                        Buffer.BlockCopy(Px, (y * Width + x) * 4, sheet.Pixels, ((top + y) * sheet.Width + left + x) * 4, 4);
                    }
                }
            }
        }

        public Frame Copy()
        {
            Frame f = new Frame(Width, Height);
            Buffer.BlockCopy(Px, 0, f.Px, 0, Px.Length);
            return f;
        }

        /// <summary>A copy with every pixel for which keep(x, y) is false made empty.</summary>
        public Frame Where(Func<int, int, bool> keep)
        {
            Frame f = Copy();
            for (int y = 0; y < Height; y++)
            {
                for (int x = 0; x < Width; x++)
                {
                    if (!keep(x, y))
                    {
                        f.Clear(x, y);
                    }
                }
            }
            return f;
        }

        /// <summary>Solid pixels of each layer over the ones before it, on an empty frame of the same size.</summary>
        public static Frame Over(params Frame[] layers)
        {
            Frame f = new Frame(layers[0].Width, layers[0].Height);
            foreach (Frame layer in layers)
            {
                f.Stamp(layer, 0, 0);
            }
            return f;
        }

        /// <summary>Solid pixels moved by (dx, dy). Whatever leaves the frame is dropped.</summary>
        public Frame Shift(int dx, int dy)
        {
            Frame f = new Frame(Width, Height);
            for (int y = 0; y < Height; y++)
            {
                for (int x = 0; x < Width; x++)
                {
                    int tx = x + dx, ty = y + dy;
                    if (Solid(x, y) && tx >= 0 && ty >= 0 && tx < Width && ty < Height)
                    {
                        Buffer.BlockCopy(Px, (y * Width + x) * 4, f.Px, (ty * Width + tx) * 4, 4);
                    }
                }
            }
            return f;
        }

        public Frame Flip()
        {
            Frame f = new Frame(Width, Height);
            for (int y = 0; y < Height; y++)
            {
                for (int x = 0; x < Width; x++)
                {
                    Buffer.BlockCopy(Px, (y * Width + x) * 4, f.Px, (y * Width + Width - 1 - x) * 4, 4);
                }
            }
            return f;
        }

        /// <summary>
        /// Takes the listed rows out and closes the gap from above, so the feet stay where they were.
        /// Used to shorten a limb or fit a tall pose into the row.
        /// </summary>
        public Frame DropRows(ISet<int> rows)
        {
            Frame f = new Frame(Width, Height);
            int ty = Height - 1;
            for (int y = Height - 1; y >= 0; y--)
            {
                if (!rows.Contains(y))
                {
                    Buffer.BlockCopy(Px, y * Width * 4, f.Px, ty * Width * 4, Width * 4);
                    ty--;
                }
            }
            return f;
        }

        /// <summary>A quarter turn clockwise into a frame Height wide and Width high: every pixel moved, none resampled. The top goes to the right.</summary>
        public Frame QuarterTurn()
        {
            Frame f = new Frame(Height, Width);
            for (int y = 0; y < Height; y++)
            {
                for (int x = 0; x < Width; x++)
                {
                    Buffer.BlockCopy(Px, (y * Width + x) * 4, f.Px, (x * f.Width + (Height - 1 - y)) * 4, 4);
                }
            }
            return f;
        }

        /// <summary>Nearest-neighbour rotation about (px, py); positive degrees turn clockwise on screen.</summary>
        public Frame Rotate(double degrees, double px, double py)
        {
            Frame f = new Frame(Width, Height);
            double t = degrees * (Math.PI / 180.0);
            double c = Math.Cos(t), s = Math.Sin(t);
            for (int y = 0; y < Height; y++)
            {
                for (int x = 0; x < Width; x++)
                {
                    double dx = x + 0.5 - px, dy = y + 0.5 - py;
                    int sx = (int)Math.Floor(c * dx + s * dy + px);
                    int sy = (int)Math.Floor(-s * dx + c * dy + py);
                    if (sx >= 0 && sy >= 0 && sx < Width && sy < Height)
                    {
                        Buffer.BlockCopy(Px, (sy * Width + sx) * 4, f.Px, (y * Width + x) * 4, 4);
                    }
                }
            }
            return f;
        }

        /// <summary>Keeps only the pixels 4-connected to a solid pixel at or below seedY. Drops loose arms and fists.</summary>
        public void KeepConnectedFrom(int seedY)
        {
            bool[] seen = new bool[Width * Height];
            Stack<int> open = new Stack<int>();
            for (int y = seedY; y < Height; y++)
            {
                for (int x = 0; x < Width; x++)
                {
                    if (Solid(x, y))
                    {
                        seen[y * Width + x] = true;
                        open.Push(y * Width + x);
                    }
                }
            }
            while (open.Count > 0)
            {
                int i = open.Pop();
                int x = i % Width, y = i / Width;
                Visit(x + 1, y); Visit(x - 1, y); Visit(x, y + 1); Visit(x, y - 1);
            }
            for (int i = 0; i < seen.Length; i++)
            {
                if (!seen[i])
                {
                    Array.Clear(Px, i * 4, 4);
                }
            }

            void Visit(int x, int y)
            {
                if (x >= 0 && y >= 0 && x < Width && y < Height && !seen[y * Width + x] && Solid(x, y))
                {
                    seen[y * Width + x] = true;
                    open.Push(y * Width + x);
                }
            }
        }

        /// <summary>Removes 8-connected islands of at most maxSize pixels, the specks a cut leaves behind.</summary>
        public void DropSpecks(int maxSize)
        {
            bool[] seen = new bool[Width * Height];
            List<int> island = new List<int>();
            Stack<int> open = new Stack<int>();
            for (int start = 0; start < seen.Length; start++)
            {
                if (seen[start] || !Solid(start % Width, start / Width))
                {
                    continue;
                }
                island.Clear();
                seen[start] = true;
                open.Push(start);
                while (open.Count > 0)
                {
                    int i = open.Pop();
                    island.Add(i);
                    int x = i % Width, y = i / Width;
                    for (int dy = -1; dy <= 1; dy++)
                    {
                        for (int dx = -1; dx <= 1; dx++)
                        {
                            int nx = x + dx, ny = y + dy;
                            if (nx >= 0 && ny >= 0 && nx < Width && ny < Height && !seen[ny * Width + nx] && Solid(nx, ny))
                            {
                                seen[ny * Width + nx] = true;
                                open.Push(ny * Width + nx);
                            }
                        }
                    }
                }
                if (island.Count <= maxSize)
                {
                    foreach (int i in island)
                    {
                        Array.Clear(Px, i * 4, 4);
                    }
                }
            }
        }
    }
}
