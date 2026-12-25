using System;
using System.Collections.Generic;
using SixLabors.ImageSharp.PixelFormats;

namespace PMNGInk
{
    /// <summary>The locked ink set. Three spot inks, a key black and the paper stock.</summary>
    public static class Palette
    {
        public static readonly Dictionary<string, Rgba32> Inks = new(StringComparer.OrdinalIgnoreCase)
        {
            ["rojo"]     = new Rgba32(0xB3, 0x2F, 0x26),
            ["turquesa"] = new Rgba32(0x16, 0x70, 0x6A),
            ["ocre"]     = new Rgba32(0xB8, 0x81, 0x1C),
            ["negro"]    = new Rgba32(0x14, 0x11, 0x0E),
            ["papel"]    = new Rgba32(0xEF, 0xE7, 0xD6),
        };

        public static Rgba32 Get(string name)
        {
            if (string.IsNullOrWhiteSpace(name))
            {
                throw new ArgumentException("No ink named.");
            }

            //--- Accept a literal hex too, so a one-off never needs a code change.
            if (name[0] == '#' && (name.Length == 7 || name.Length == 9))
            {
                return Rgba32.ParseHex(name);
            }

            if (!Inks.TryGetValue(name, out Rgba32 ink))
            {
                throw new ArgumentException($"Unknown ink '{name}'. Known: {string.Join(", ", Inks.Keys)}.");
            }

            return ink;
        }

        /// <summary>Perceptual luminance, 0 (black) to 1 (white).</summary>
        public static float Luminance(Rgba32 p)
        {
            return (0.2126f * p.R + 0.7152f * p.G + 0.0722f * p.B) / 255.0f;
        }

        /// <summary>Squared RGB distance; enough to match a flat ink, and cheaper than a real colour space.</summary>
        public static int Distance(Rgba32 a, Rgba32 b)
        {
            int dr = a.R - b.R, dg = a.G - b.G, db = a.B - b.B;
            return dr * dr + dg * dg + db * db;
        }
    }
}
