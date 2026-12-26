using System;
using System.Buffers;
using System.IO;
using System.Runtime.InteropServices;
using Microsoft.Xna.Framework;

namespace Patria.Xna
{
    /// <summary>
    /// Pictures already decoded and processed, as MonoGame's build left its .xnb: under Mono the PNG decode is most of a chapter's load.
    /// A .pix is a header, then tokens of (count * 2 + 1) and one pixel repeated, or (count * 2) and that many pixels as they are.
    /// </summary>
    public static class PictureCache
    {
        private const int Magic = 0x31584950; // PIX1
        private const int HeaderSize = 36;
        private const int ShortestRun = 16;
        private const int BufferSize = 1 << 18;

        /// <summary>The cached picture, or null when there is none or it was made from another PNG.</summary>
        public static Stored Open(string pix, string png, bool processed, bool checkTime)
        {
            if (!File.Exists(pix))
            {
                return null;
            }

            var bytes = new byte[HeaderSize];
            long length;

            using (FileStream file = File.OpenRead(pix))
            {
                length = file.Length;

                if (length < HeaderSize || file.Read(bytes, 0, HeaderSize) != HeaderSize)
                {
                    return null;
                }
            }

            ReadOnlySpan<int> header = MemoryMarshal.Cast<byte, int>(new ReadOnlySpan<byte>(bytes));
            var source = new FileInfo(png);

            if (header[0] != Magic || header[3] != (processed ? 1 : 0) || Join(header[4], header[5]) != source.Length || header[8] != length
                || (checkTime && Join(header[6], header[7]) != source.LastWriteTimeUtc.Ticks))
            {
                return null;
            }

            return new Stored(pix, header[1], header[2]);
        }

        /// <summary>A picture left on the disk: its size is known, its pixels are read into whatever asks for them and never kept.</summary>
        public sealed class Stored
        {
            private readonly string path;

            internal Stored(string path, int width, int height)
            {
                this.path = path;
                Width = width;
                Height = height;
            }

            public int Width { get; }
            public int Height { get; }

            /// <summary>The pixels of a rectangle inside the picture, row after row; reading stops once its last row is in.</summary>
            public void Read(Rectangle rect, Span<Color> to)
            {
                byte[] buffer = ArrayPool<byte>.Shared.Rent(BufferSize);

                try
                {
                    using (var file = new FileStream(path, FileMode.Open, FileAccess.Read, FileShare.Read, 1))
                    {
                        file.Seek(HeaderSize, SeekOrigin.Begin);
                        Read(file, buffer, rect, to);
                    }
                }
                finally
                {
                    ArrayPool<byte>.Shared.Return(buffer);
                }
            }

            private void Read(FileStream file, byte[] buffer, Rectangle rect, Span<Color> to)
            {
                int end = rect.Bottom * Width;
                int at = 0;
                int next = 0;
                int have = 0;
                int plain = 0;
                Span<int> words = MemoryMarshal.Cast<byte, int>(new Span<byte>(buffer, 0, BufferSize));

                while (at < end)
                {
                    //--- A run's two words must both be in; a plain stretch is taken as far as it has come.
                    if (have - next < 2)
                    {
                        int left = have - next;

                        if (left == 1)
                        {
                            words[0] = words[next];
                        }

                        have = left + Fill(file, buffer, left * 4);
                        next = 0;

                        if (have == left && (left == 0 || plain == 0))
                        {
                            throw new InvalidDataException("Cut short: " + path);
                        }
                    }

                    if (plain == 0)
                    {
                        int count = words[next] >> 1;
                        bool run = (words[next++] & 1) != 0;

                        if (run)
                        {
                            Put(at, count, MemoryMarshal.Cast<int, Color>(words.Slice(next++, 1)), true, rect, to);
                            at += count;
                        }
                        else
                        {
                            plain = count;
                        }

                        continue;
                    }

                    int taken = Math.Min(plain, have - next);
                    Put(at, taken, MemoryMarshal.Cast<int, Color>(words.Slice(next, taken)), false, rect, to);
                    next += taken;
                    at += taken;
                    plain -= taken;
                }
            }

            /// <summary>Fills the buffer from an offset with whole words; how many came.</summary>
            private static int Fill(FileStream file, byte[] buffer, int from)
            {
                int at = from;

                while (at < BufferSize)
                {
                    int came = file.Read(buffer, at, BufferSize - at);

                    if (came == 0)
                    {
                        break;
                    }

                    at += came;
                }

                return (at - from) / 4;
            }

            /// <summary>What of these pixels, counted from the picture's first, falls inside the rectangle.</summary>
            private void Put(int at, int count, ReadOnlySpan<Color> colours, bool run, Rectangle rect, Span<Color> to)
            {
                bool whole = rect.Width == Width;
                int row = whole ? 0 : Math.Max(rect.Y, at / Width);
                int last = whole ? 0 : Math.Min(rect.Bottom - 1, (at + count - 1) / Width);

                for (; row <= last; row++)
                {
                    //--- A full-width rectangle is one stretch; otherwise a stretch a row.
                    int start = whole ? rect.Y * Width : (row * Width) + rect.X;
                    int stop = whole ? rect.Bottom * Width : start + rect.Width;
                    int from = Math.Max(at, start);
                    int until = Math.Min(at + count, stop);

                    if (until <= from)
                    {
                        continue;
                    }

                    Span<Color> into = to.Slice((whole ? 0 : (row - rect.Y) * rect.Width) + from - start, until - from);

                    if (run)
                    {
                        into.Fill(colours[0]);
                    }
                    else
                    {
                        colours.Slice(from - at, until - from).CopyTo(into);
                    }
                }
            }
        }

        /// <summary>Written beside and moved into place, so a run cut short never leaves half a picture.</summary>
        public static void Write(string pix, string png, bool processed, Png.Image image)
        {
            Directory.CreateDirectory(Path.GetDirectoryName(pix));
            var source = new FileInfo(png);
            ReadOnlySpan<int> pixels = MemoryMarshal.Cast<Color, int>(image.Pixels);
            var body = new int[pixels.Length + (pixels.Length / ShortestRun) + 16];
            int used = 0;
            int plain = 0;
            int i = 0;

            while (i < pixels.Length)
            {
                int end = i + 1;

                while (end < pixels.Length && pixels[end] == pixels[i])
                {
                    end++;
                }

                if (end - i >= ShortestRun)
                {
                    used = Plain(pixels, plain, i, body, used);
                    body[used++] = ((end - i) << 1) | 1;
                    body[used++] = pixels[i];
                    plain = end;
                }

                i = end;
            }

            used = Plain(pixels, plain, pixels.Length, body, used);
            long time = source.LastWriteTimeUtc.Ticks;
            int[] header =
            {
                Magic, image.Width, image.Height, processed ? 1 : 0, (int)source.Length, (int)(source.Length >> 32), (int)time, (int)(time >> 32),
                HeaderSize + (used * 4),
            };
            string temporary = pix + ".tmp";

            using (FileStream file = File.Create(temporary))
            {
                file.Write(MemoryMarshal.AsBytes(new ReadOnlySpan<int>(header)));
                file.Write(MemoryMarshal.AsBytes(new ReadOnlySpan<int>(body, 0, used)));
            }

            Polyfills.Move(temporary, pix, true);
        }

        private static int Plain(ReadOnlySpan<int> pixels, int from, int to, int[] body, int used)
        {
            if (to > from)
            {
                body[used++] = (to - from) << 1;
                pixels.Slice(from, to - from).CopyTo(new Span<int>(body, used, to - from));
                used += to - from;
            }

            return used;
        }

        private static long Join(int low, int high)
        {
            return ((long)high << 32) | (uint)low;
        }
    }
}
