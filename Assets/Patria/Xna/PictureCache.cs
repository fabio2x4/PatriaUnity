using System;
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

        /// <summary>The cached picture, or null when there is none or it was made from another PNG.</summary>
        public static Png.Image Read(string pix, string png, bool processed, bool checkTime)
        {
            if (!File.Exists(pix))
            {
                return null;
            }

            byte[] bytes = File.ReadAllBytes(pix);

            if (bytes.Length < HeaderSize)
            {
                return null;
            }

            ReadOnlySpan<int> header = MemoryMarshal.Cast<byte, int>(new ReadOnlySpan<byte>(bytes, 0, HeaderSize));
            var source = new FileInfo(png);

            if (header[0] != Magic || header[3] != (processed ? 1 : 0) || Join(header[4], header[5]) != source.Length || header[8] != bytes.Length
                || (checkTime && Join(header[6], header[7]) != source.LastWriteTimeUtc.Ticks))
            {
                return null;
            }

            var image = new Png.Image { Width = header[1], Height = header[2], Pixels = new Color[header[1] * header[2]] };
            Span<Color> to = image.Pixels;
            ReadOnlySpan<int> words = MemoryMarshal.Cast<byte, int>(new ReadOnlySpan<byte>(bytes, HeaderSize, bytes.Length - HeaderSize));
            ReadOnlySpan<Color> colours = MemoryMarshal.Cast<int, Color>(words);
            int at = 0;
            int i = 0;

            while (i < words.Length)
            {
                int count = words[i] >> 1;

                if ((words[i++] & 1) != 0)
                {
                    to.Slice(at, count).Fill(colours[i++]);
                }
                else
                {
                    colours.Slice(i, count).CopyTo(to.Slice(at, count));
                    i += count;
                }

                at += count;
            }

            return at == image.Pixels.Length ? image : null;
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
