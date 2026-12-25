using System;
using System.IO;
using System.IO.Compression;
using Microsoft.Xna.Framework;

namespace Patria.Xna
{
    /// <summary>PNG read and written in plain C#, so a headless run and Unity get the very same pixels.</summary>
    public static class Png
    {
        public sealed class Image
        {
            public int Width;
            public int Height;
            public Color[] Pixels;
        }

        private static readonly byte[] Signature = { 137, 80, 78, 71, 13, 10, 26, 10 };

        public static Image Read(string path)
        {
            using (FileStream stream = File.OpenRead(path))
            {
                return Read(stream);
            }
        }

        public static Image Read(Stream input)
        {
            var reader = new BinaryReader(input);
            byte[] signature = reader.ReadBytes(8);

            for (int i = 0; i < 8; i++)
            {
                if (signature[i] != Signature[i])
                {
                    throw new InvalidDataException("Not a PNG.");
                }
            }

            int width = 0, height = 0, depth = 0, colourType = 0, interlace = 0;
            byte[] palette = null;
            byte[] transparency = null;
            var data = new MemoryStream();

            while (true)
            {
                int length = BigEndian(reader.ReadBytes(4));
                string type = System.Text.Encoding.ASCII.GetString(reader.ReadBytes(4));
                byte[] chunk = reader.ReadBytes(length);
                reader.ReadBytes(4);

                if (type == "IHDR")
                {
                    width = BigEndian(chunk, 0);
                    height = BigEndian(chunk, 4);
                    depth = chunk[8];
                    colourType = chunk[9];
                    interlace = chunk[12];
                }
                else if (type == "PLTE")
                {
                    palette = chunk;
                }
                else if (type == "tRNS")
                {
                    transparency = chunk;
                }
                else if (type == "IDAT")
                {
                    data.Write(chunk, 0, chunk.Length);
                }
                else if (type == "IEND")
                {
                    break;
                }
            }

            if (interlace != 0)
            {
                throw new NotSupportedException("Interlaced PNG.");
            }

            int channels = colourType == 0 ? 1 : colourType == 2 ? 3 : colourType == 3 ? 1 : colourType == 4 ? 2 : 4;
            int bitsPerPixel = channels * depth;
            int stride = ((width * bitsPerPixel) + 7) / 8;
            int bpp = Math.Max(1, bitsPerPixel / 8);
            byte[] raw = Inflate(data.ToArray(), (stride + 1) * height);
            var pixels = new Color[width * height];
            var previous = new byte[stride];
            var line = new byte[stride];

            for (int y = 0; y < height; y++)
            {
                int start = y * (stride + 1);
                byte filter = raw[start];
                Buffer.BlockCopy(raw, start + 1, line, 0, stride);
                Unfilter(filter, line, previous, bpp);
                Expand(line, y, width, depth, colourType, palette, transparency, pixels);
                byte[] swap = previous;
                previous = line;
                line = swap;
            }

            return new Image { Width = width, Height = height, Pixels = pixels };
        }

        private static byte[] Inflate(byte[] zlib, int expected)
        {
            var output = new byte[expected];

            using (var source = new MemoryStream(zlib, 2, zlib.Length - 2))
            using (var deflate = new DeflateStream(source, CompressionMode.Decompress))
            {
                int read = 0;

                while (read < expected)
                {
                    int n = deflate.Read(output, read, expected - read);

                    if (n <= 0)
                    {
                        break;
                    }

                    read += n;
                }
            }

            return output;
        }

        private static void Unfilter(byte filter, byte[] line, byte[] previous, int bpp)
        {
            switch (filter)
            {
                case 1:
                    for (int i = bpp; i < line.Length; i++) line[i] += line[i - bpp];
                    break;
                case 2:
                    for (int i = 0; i < line.Length; i++) line[i] += previous[i];
                    break;
                case 3:
                    for (int i = 0; i < line.Length; i++) line[i] += (byte)(((i >= bpp ? line[i - bpp] : 0) + previous[i]) >> 1);
                    break;
                case 4:
                    for (int i = 0; i < line.Length; i++)
                    {
                        int a = i >= bpp ? line[i - bpp] : 0;
                        int b = previous[i];
                        int c = i >= bpp ? previous[i - bpp] : 0;
                        int p = a + b - c;
                        int pa = Math.Abs(p - a), pb = Math.Abs(p - b), pc = Math.Abs(p - c);
                        line[i] += (byte)(pa <= pb && pa <= pc ? a : pb <= pc ? b : c);
                    }

                    break;
            }
        }

        private static void Expand(byte[] line, int y, int width, int depth, int colourType, byte[] palette, byte[] transparency, Color[] pixels)
        {
            int row = y * width;

            for (int x = 0; x < width; x++)
            {
                Color c;

                switch (colourType)
                {
                    case 6:
                        c = depth == 8 ? new Color(line[x * 4], line[(x * 4) + 1], line[(x * 4) + 2], line[(x * 4) + 3])
                                       : new Color(line[x * 8], line[(x * 8) + 2], line[(x * 8) + 4], line[(x * 8) + 6]);
                        break;
                    case 2:
                    {
                        byte r = depth == 8 ? line[x * 3] : line[x * 6];
                        byte g = depth == 8 ? line[(x * 3) + 1] : line[(x * 6) + 2];
                        byte b = depth == 8 ? line[(x * 3) + 2] : line[(x * 6) + 4];
                        byte a = 255;

                        if (transparency != null && transparency.Length >= 6 && depth == 8 && r == transparency[1] && g == transparency[3] && b == transparency[5])
                        {
                            a = 0;
                        }

                        c = new Color(r, g, b, a);
                        break;
                    }
                    case 4:
                    {
                        byte v = depth == 8 ? line[x * 2] : line[x * 4];
                        byte a = depth == 8 ? line[(x * 2) + 1] : line[(x * 4) + 2];
                        c = new Color(v, v, v, a);
                        break;
                    }
                    case 3:
                    {
                        int index = Sample(line, x, depth);
                        byte a = transparency != null && index < transparency.Length ? transparency[index] : (byte)255;
                        c = new Color(palette[index * 3], palette[(index * 3) + 1], palette[(index * 3) + 2], a);
                        break;
                    }
                    default:
                    {
                        int s = depth == 16 ? line[x * 2] : Sample(line, x, depth) * 255 / ((1 << depth) - 1);
                        c = new Color((byte)s, (byte)s, (byte)s, (byte)255);
                        break;
                    }
                }

                pixels[row + x] = c;
            }
        }

        private static int Sample(byte[] line, int x, int depth)
        {
            if (depth == 8)
            {
                return line[x];
            }

            int perByte = 8 / depth;
            int shift = 8 - (((x % perByte) + 1) * depth);
            return (line[x / perByte] >> shift) & ((1 << depth) - 1);
        }

        /// <summary>Writes RGBA, scaled to width x height (nearest) when they differ from the source.</summary>
        public static void Write(Stream output, Color[] pixels, int sourceWidth, int sourceHeight, int width, int height)
        {
            int stride = width * 4;
            var raw = new byte[(stride + 1) * height];

            for (int y = 0; y < height; y++)
            {
                int sy = Math.Min(sourceHeight - 1, y * sourceHeight / height);
                int o = y * (stride + 1);
                raw[o] = 0;

                for (int x = 0; x < width; x++)
                {
                    int sx = Math.Min(sourceWidth - 1, x * sourceWidth / width);
                    Color c = pixels[(sy * sourceWidth) + sx];
                    int p = o + 1 + (x * 4);
                    raw[p] = c.R;
                    raw[p + 1] = c.G;
                    raw[p + 2] = c.B;
                    raw[p + 3] = c.A;
                }
            }

            var writer = new BinaryWriter(output);
            writer.Write(Signature);
            var header = new byte[13];
            WriteBigEndian(header, 0, width);
            WriteBigEndian(header, 4, height);
            header[8] = 8;
            header[9] = 6;
            Chunk(writer, "IHDR", header);
            Chunk(writer, "IDAT", Zlib(raw));
            Chunk(writer, "IEND", Array.Empty<byte>());
            writer.Flush();
        }

        private static byte[] Zlib(byte[] raw)
        {
            using (var memory = new MemoryStream())
            {
                memory.WriteByte(0x78);
                memory.WriteByte(0x9C);

                using (var deflate = new DeflateStream(memory, CompressionLevel.Fastest, true))
                {
                    deflate.Write(raw, 0, raw.Length);
                }

                uint a = 1, b = 0;

                foreach (byte v in raw)
                {
                    a = (a + v) % 65521;
                    b = (b + a) % 65521;
                }

                uint adler = (b << 16) | a;
                memory.WriteByte((byte)(adler >> 24));
                memory.WriteByte((byte)(adler >> 16));
                memory.WriteByte((byte)(adler >> 8));
                memory.WriteByte((byte)adler);
                return memory.ToArray();
            }
        }

        private static void Chunk(BinaryWriter writer, string type, byte[] data)
        {
            var length = new byte[4];
            WriteBigEndian(length, 0, data.Length);
            writer.Write(length);
            byte[] typeBytes = System.Text.Encoding.ASCII.GetBytes(type);
            writer.Write(typeBytes);
            writer.Write(data);
            uint crc = Crc(typeBytes, 0xFFFFFFFF);
            crc = Crc(data, crc) ^ 0xFFFFFFFF;
            var crcBytes = new byte[4];
            WriteBigEndian(crcBytes, 0, (int)crc);
            writer.Write(crcBytes);
        }

        private static uint[] crcTable;

        private static uint Crc(byte[] data, uint crc)
        {
            if (crcTable == null)
            {
                crcTable = new uint[256];

                for (uint n = 0; n < 256; n++)
                {
                    uint c = n;

                    for (int k = 0; k < 8; k++)
                    {
                        c = (c & 1) != 0 ? 0xEDB88320 ^ (c >> 1) : c >> 1;
                    }

                    crcTable[n] = c;
                }
            }

            foreach (byte b in data)
            {
                crc = crcTable[(crc ^ b) & 0xFF] ^ (crc >> 8);
            }

            return crc;
        }

        private static int BigEndian(byte[] b, int o = 0)
        {
            return (b[o] << 24) | (b[o + 1] << 16) | (b[o + 2] << 8) | b[o + 3];
        }

        private static void WriteBigEndian(byte[] b, int o, int v)
        {
            b[o] = (byte)(v >> 24);
            b[o + 1] = (byte)(v >> 16);
            b[o + 2] = (byte)(v >> 8);
            b[o + 3] = (byte)v;
        }
    }
}
