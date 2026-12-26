using System;
using System.IO;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Content;

namespace Patria.Headless
{
    /// <summary>--pixel-parity DIR: every imported picture against the .xnb MonoGame's pipeline built from it, pixel by pixel and mip count.</summary>
    internal static class PixelParity
    {
        public static int Run(string xnbImages, bool fix)
        {
            string images = Path.Combine(Patria.Xna.Backend.ContentRoot, "Images");
            string prebuiltList = Path.Combine(images, "prebuilt.txt");
            var prebuilt = new System.Collections.Generic.SortedSet<string>(File.Exists(prebuiltList) ? File.ReadAllLines(prebuiltList) : new string[0], StringComparer.OrdinalIgnoreCase);
            prebuilt.Remove("");
            string[] mipmapped = File.ReadAllLines(Path.Combine(images, "mipmapped.txt"));
            var mips = new System.Collections.Generic.HashSet<string>(mipmapped, StringComparer.OrdinalIgnoreCase);
            int same = 0, differ = 0, absent = 0, cacheWrong = 0;
            long cached = 0;

            foreach (string png in Directory.EnumerateFiles(images, "*.png", SearchOption.AllDirectories))
            {
                string relative = Path.GetRelativePath(images, png);
                string xnb = Path.Combine(xnbImages, Path.ChangeExtension(relative, ".xnb"));

                if (!File.Exists(xnb))
                {
                    absent++;
                    continue;
                }

                Patria.Xna.Png.Image image = Patria.Xna.Png.Read(png);
                (int width, int height, int levels, byte[] data) = ReadXnb(xnb);
                string key = "Images/" + Path.ChangeExtension(relative, null).Replace('\\', '/');

                if (!prebuilt.Contains(key))
                {
                    ContentManager.Process(image.Pixels);
                }

                //--- The decoded copy the player loads instead must give back these very pixels.
                string pix = Path.Combine(Path.GetTempPath(), "patria_parity.pix");
                Patria.Xna.PictureCache.Write(pix, png, true, image);
                Patria.Xna.PictureCache.Stored again = Patria.Xna.PictureCache.Open(pix, png, true, true);

                if (again == null || again.Width != image.Width || again.Height != image.Height || !SameRead(again, image))
                {
                    Console.WriteLine("CACHE " + relative);
                    cacheWrong++;
                }

                cached += new FileInfo(pix).Length;
                int expectLevels = mips.Contains(key) ? levels : 1;
                int wrong = 0, worst = 0;

                if (width != image.Width || height != image.Height)
                {
                    Console.WriteLine("SIZE  " + relative + " " + image.Width + "x" + image.Height + " vs " + width + "x" + height);
                    differ++;
                    continue;
                }

                for (int i = 0; i < image.Pixels.Length; i++)
                {
                    Color c = image.Pixels[i];
                    int d = Math.Max(Math.Max(Math.Abs(c.R - data[i * 4]), Math.Abs(c.G - data[(i * 4) + 1])), Math.Max(Math.Abs(c.B - data[(i * 4) + 2]), Math.Abs(c.A - data[(i * 4) + 3])));

                    if (d > 0)
                    {
                        wrong++;
                        worst = Math.Max(worst, d);
                    }
                }

                bool mipOk = (levels > 1) == mips.Contains(key);

                if (wrong == 0 && mipOk)
                {
                    same++;
                }
                else
                {
                    differ++;

                    if (fix && width == image.Width && height == image.Height)
                    {
                        //--- MonoGame's own pixels, already keyed and premultiplied, stand in for a picture our decoder reads otherwise.
                        var built = new Color[width * height];

                        for (int i = 0; i < built.Length; i++)
                        {
                            built[i] = new Color(data[i * 4], data[(i * 4) + 1], data[(i * 4) + 2], data[(i * 4) + 3]);
                        }

                        using (FileStream output = File.Create(png))
                        {
                            Patria.Xna.Png.Write(output, built, width, height, width, height);
                        }

                        prebuilt.Add(key);
                    }

                    Console.WriteLine("DIFF  " + relative + ": " + wrong + " pixels, worst " + worst + (mipOk ? "" : ", mip levels " + levels + " but list says " + mips.Contains(key)));
                }
            }

            if (fix)
            {
                File.WriteAllLines(prebuiltList, prebuilt);
            }

            Console.WriteLine(same + " the same, " + differ + " differ, " + absent + " with no xnb");
            Console.WriteLine("picture cache: " + cacheWrong + " wrong, " + (cached / (1024 * 1024)) + " MB");
            return differ == 0 && cacheWrong == 0 ? 0 : 1;
        }

        /// <summary>The stored copy read whole, and in the rectangles the game asks for: a column, some rows, a frame of a sheet.</summary>
        private static bool SameRead(Patria.Xna.PictureCache.Stored stored, Patria.Xna.Png.Image image)
        {
            int w = image.Width, h = image.Height;
            var rects = new[]
            {
                new Rectangle(0, 0, w, h), new Rectangle(0, 0, 1, h), new Rectangle(w - 1, 0, 1, h), new Rectangle(0, h / 3, w, (h + 2) / 3),
                new Rectangle(w / 4, h / 4, (w + 1) / 2, (h + 1) / 2),
            };

            foreach (Rectangle r in rects)
            {
                var got = new Color[r.Width * r.Height];
                stored.Read(r, got);

                for (int y = 0; y < r.Height; y++)
                {
                    if (!got.AsSpan(y * r.Width, r.Width).SequenceEqual(image.Pixels.AsSpan(((r.Y + y) * w) + r.X, r.Width)))
                    {
                        return false;
                    }
                }
            }

            return true;
        }

        private static (int, int, int, byte[]) ReadXnb(string path)
        {
            using (var reader = new BinaryReader(File.OpenRead(path)))
            {
                reader.ReadBytes(6);
                reader.ReadUInt32();
                int readers = Read7Bit(reader);

                for (int i = 0; i < readers; i++)
                {
                    reader.ReadString();
                    reader.ReadInt32();
                }

                Read7Bit(reader);
                Read7Bit(reader);
                int format = reader.ReadInt32();
                int width = (int)reader.ReadUInt32();
                int height = (int)reader.ReadUInt32();
                int levels = (int)reader.ReadUInt32();
                int size = (int)reader.ReadUInt32();

                if (format != 0)
                {
                    throw new InvalidDataException("format " + format + " in " + path);
                }

                return (width, height, levels, reader.ReadBytes(size));
            }
        }

        private static int Read7Bit(BinaryReader reader)
        {
            int result = 0, shift = 0;

            while (true)
            {
                byte b = reader.ReadByte();
                result |= (b & 0x7F) << shift;

                if ((b & 0x80) == 0)
                {
                    return result;
                }

                shift += 7;
            }
        }
    }
}
