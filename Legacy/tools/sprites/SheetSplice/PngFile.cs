using System;
using System.Collections.Generic;
using System.IO;
using System.IO.Compression;
using System.Text;

namespace SheetSplice
{
    /// <summary>
    /// An 8-bit RGBA PNG held the way it was stored: its chunks, the filter each scanline used and the
    /// deflate block lengths. Saving writes the pixels back the same way, so an untouched sheet comes
    /// out byte for byte and an edited one differs only in the pixels that changed.
    /// </summary>
    public sealed class PngFile
    {
        private static readonly byte[] Signature = { 0x89, 0x50, 0x4E, 0x47, 0x0D, 0x0A, 0x1A, 0x0A };

        public int Width { get; private set; }
        public int Height { get; private set; }

        /// <summary>RGBA, row after row, Width * Height * 4 bytes.</summary>
        public byte[] Pixels { get; private set; }

        /// <summary>Every chunk in file order. The IDAT chunks are rebuilt on save; the rest are written as read.</summary>
        private readonly List<(string Type, byte[] Data)> chunks = new List<(string, byte[])>();

        private byte[] filters;
        private byte[] zlibHeader;
        private readonly List<(bool Final, int Length)> blocks = new List<(bool, int)>();

        public static PngFile Load(string path)
        {
            byte[] d = File.ReadAllBytes(path);
            PngFile png = new PngFile();

            for (int i = 0; i < Signature.Length; i++)
            {
                if (d[i] != Signature[i])
                {
                    throw new InvalidDataException($"{path} is not a PNG");
                }
            }

            using MemoryStream idat = new MemoryStream();
            int p = Signature.Length;
            while (p < d.Length)
            {
                int n = ReadBE(d, p);
                string type = Encoding.ASCII.GetString(d, p + 4, 4);
                byte[] data = new byte[n];
                Buffer.BlockCopy(d, p + 8, data, 0, n);
                png.chunks.Add((type, data));
                if (type == "IDAT")
                {
                    idat.Write(data, 0, n);
                }
                p += 12 + n;
            }

            byte[] ihdr = png.chunks[0].Data;
            png.Width = ReadBE(ihdr, 0);
            png.Height = ReadBE(ihdr, 4);
            if (ihdr[8] != 8 || ihdr[9] != 6 || ihdr[12] != 0)
            {
                throw new NotSupportedException($"{path}: only 8-bit RGBA, non-interlaced sheets are supported");
            }

            byte[] z = idat.ToArray();
            png.ReadLayout(z, path);

            byte[] raw;
            using (ZLibStream inflate = new ZLibStream(new MemoryStream(z), CompressionMode.Decompress))
            using (MemoryStream o = new MemoryStream())
            {
                inflate.CopyTo(o);
                raw = o.ToArray();
            }

            png.Unfilter(raw);
            return png;
        }

        /// <summary>
        /// Our sheets are saved uncompressed (stored deflate blocks). Keeping their exact lengths is
        /// what lets an unchanged file come back identical.
        /// </summary>
        private void ReadLayout(byte[] z, string path)
        {
            zlibHeader = new[] { z[0], z[1] };
            int p = 2;
            while (true)
            {
                byte b = z[p];
                if (((b >> 1) & 3) != 0)
                {
                    throw new NotSupportedException($"{path}: deflate-compressed PNGs are not supported, only stored (uncompressed) ones");
                }
                int len = z[p + 1] | (z[p + 2] << 8);
                blocks.Add(((b & 1) == 1, len));
                p += 5 + len;
                if ((b & 1) == 1)
                {
                    return;
                }
            }
        }

        private void Unfilter(byte[] raw)
        {
            int stride = Width * 4;
            filters = new byte[Height];
            Pixels = new byte[stride * Height];

            for (int y = 0; y < Height; y++)
            {
                int src = y * (stride + 1);
                int row = y * stride;
                filters[y] = raw[src];
                for (int x = 0; x < stride; x++)
                {
                    int a = x >= 4 ? Pixels[row + x - 4] : 0;
                    int b = y > 0 ? Pixels[row - stride + x] : 0;
                    int c = x >= 4 && y > 0 ? Pixels[row - stride + x - 4] : 0;
                    Pixels[row + x] = (byte)(raw[src + 1 + x] + Predict(filters[y], a, b, c));
                }
            }
        }

        /// <summary>
        /// Opens count empty rows (transparent white) at row at, pushing everything below down and
        /// making the sheet taller. Each scanline keeps its filter; the new ones take the filters
        /// of the rows they now sit in. The extra bytes go into more stored blocks of 32768, before
        /// the empty final block the sheet ends with.
        /// </summary>
        public void InsertRows(int at, int count)
        {
            int stride = Width * 4;
            int newHeight = Height + count;

            byte[] px = new byte[stride * newHeight];
            Buffer.BlockCopy(Pixels, 0, px, 0, stride * at);
            Buffer.BlockCopy(Pixels, stride * at, px, stride * (at + count), stride * (Height - at));
            for (int i = stride * at; i < stride * (at + count); i += 4)
            {
                px[i] = 255;
                px[i + 1] = 255;
                px[i + 2] = 255;
            }

            byte[] f = new byte[newHeight];
            for (int y = 0; y < newHeight; y++)
            {
                f[y] = y < at + count ? filters[Math.Min(y, Height - 1)] : filters[y - count];
            }

            (bool lastFinal, int lastLen) = blocks[blocks.Count - 1];
            if (!lastFinal || lastLen != 0)
            {
                throw new NotSupportedException("growing a sheet expects it to end with an empty final stored block");
            }
            blocks.RemoveAt(blocks.Count - 1);
            int extra = (stride + 1) * count;
            while (extra > 0)
            {
                int n = Math.Min(32768, extra);
                blocks.Add((false, n));
                extra -= n;
            }
            blocks.Add((true, 0));

            byte[] ihdr = chunks[0].Data;
            ihdr[4] = (byte)(newHeight >> 24);
            ihdr[5] = (byte)(newHeight >> 16);
            ihdr[6] = (byte)(newHeight >> 8);
            ihdr[7] = (byte)newHeight;

            Pixels = px;
            filters = f;
            Height = newHeight;
        }

        /// <summary>Cuts the sheet off at row height. The stored blocks are kept as they were up to the cut, the last one shortened.</summary>
        public void Truncate(int height)
        {
            if (height <= 0 || height >= Height)
            {
                throw new ArgumentOutOfRangeException(nameof(height), $"cutting a {Height}px sheet to {height}px");
            }

            int stride = Width * 4;
            byte[] px = new byte[stride * height];
            Buffer.BlockCopy(Pixels, 0, px, 0, px.Length);
            byte[] f = new byte[height];
            Buffer.BlockCopy(filters, 0, f, 0, height);

            int total = (stride + 1) * height;
            int sum = 0;
            var kept = new List<(bool, int)>();
            foreach ((bool _, int len) in blocks)
            {
                int n = Math.Min(len, total - sum);
                if (n > 0)
                {
                    kept.Add((false, n));
                    sum += n;
                }

                if (sum == total)
                {
                    break;
                }
            }

            kept.Add((true, 0));
            blocks.Clear();
            blocks.AddRange(kept);

            byte[] ihdr = chunks[0].Data;
            ihdr[4] = (byte)(height >> 24);
            ihdr[5] = (byte)(height >> 16);
            ihdr[6] = (byte)(height >> 8);
            ihdr[7] = (byte)height;

            Pixels = px;
            filters = f;
            Height = height;
        }

        public byte[] Encode()
        {
            int stride = Width * 4;
            byte[] raw = new byte[(stride + 1) * Height];

            for (int y = 0; y < Height; y++)
            {
                int dst = y * (stride + 1);
                int row = y * stride;
                raw[dst] = filters[y];
                for (int x = 0; x < stride; x++)
                {
                    int a = x >= 4 ? Pixels[row + x - 4] : 0;
                    int b = y > 0 ? Pixels[row - stride + x] : 0;
                    int c = x >= 4 && y > 0 ? Pixels[row - stride + x - 4] : 0;
                    raw[dst + 1 + x] = (byte)(Pixels[row + x] - Predict(filters[y], a, b, c));
                }
            }

            using MemoryStream z = new MemoryStream();
            z.Write(zlibHeader, 0, 2);
            int i = 0;
            foreach ((bool final, int len) in blocks)
            {
                z.WriteByte((byte)(final ? 1 : 0));
                z.WriteByte((byte)len);
                z.WriteByte((byte)(len >> 8));
                z.WriteByte((byte)~len);
                z.WriteByte((byte)(~len >> 8));
                z.Write(raw, i, len);
                i += len;
            }
            if (i != raw.Length)
            {
                throw new InvalidOperationException("pixel data no longer fits the stored block layout");
            }
            WriteBE(z, Adler32(raw));

            using MemoryStream png = new MemoryStream();
            png.Write(Signature, 0, Signature.Length);
            bool wroteIdat = false;
            foreach ((string type, byte[] data) in chunks)
            {
                if (type != "IDAT")
                {
                    WriteChunk(png, type, data);
                }
                else if (!wroteIdat)
                {
                    WriteChunk(png, type, z.ToArray());
                    wroteIdat = true;
                }
            }
            return png.ToArray();
        }

        public void Save(string path)
        {
            File.WriteAllBytes(path, Encode());
        }

        private static int Predict(byte filter, int a, int b, int c)
        {
            switch (filter)
            {
                case 0: return 0;
                case 1: return a;
                case 2: return b;
                case 3: return (a + b) >> 1;
                case 4:
                    int p = a + b - c;
                    int pa = Math.Abs(p - a), pb = Math.Abs(p - b), pc = Math.Abs(p - c);
                    return pa <= pb && pa <= pc ? a : pb <= pc ? b : c;
                default: throw new InvalidDataException($"unknown PNG filter {filter}");
            }
        }

        private static void WriteChunk(Stream s, string type, byte[] data)
        {
            byte[] t = Encoding.ASCII.GetBytes(type);
            WriteBE(s, (uint)data.Length);
            s.Write(t, 0, 4);
            s.Write(data, 0, data.Length);
            uint crc = Crc32(Crc32(0xFFFFFFFF, t), data) ^ 0xFFFFFFFF;
            WriteBE(s, crc);
        }

        private static readonly uint[] CrcTable = BuildCrcTable();

        private static uint[] BuildCrcTable()
        {
            uint[] table = new uint[256];
            for (uint n = 0; n < 256; n++)
            {
                uint c = n;
                for (int k = 0; k < 8; k++)
                {
                    c = (c & 1) != 0 ? 0xEDB88320 ^ (c >> 1) : c >> 1;
                }
                table[n] = c;
            }
            return table;
        }

        private static uint Crc32(uint crc, byte[] data)
        {
            foreach (byte b in data)
            {
                crc = CrcTable[(crc ^ b) & 0xFF] ^ (crc >> 8);
            }
            return crc;
        }

        private static uint Adler32(byte[] data)
        {
            uint a = 1, b = 0;
            int i = 0;
            while (i < data.Length)
            {
                //--- 5552 is the most bytes that can be summed before the 32-bit sums could overflow.
                int end = Math.Min(i + 5552, data.Length);
                for (; i < end; i++)
                {
                    a += data[i];
                    b += a;
                }
                a %= 65521;
                b %= 65521;
            }
            return (b << 16) | a;
        }

        private static int ReadBE(byte[] d, int p)
        {
            return (d[p] << 24) | (d[p + 1] << 16) | (d[p + 2] << 8) | d[p + 3];
        }

        private static void WriteBE(Stream s, uint v)
        {
            s.WriteByte((byte)(v >> 24));
            s.WriteByte((byte)(v >> 16));
            s.WriteByte((byte)(v >> 8));
            s.WriteByte((byte)v);
        }
    }
}
