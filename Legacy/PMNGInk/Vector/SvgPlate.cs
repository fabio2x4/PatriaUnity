using System;
using System.Collections.Generic;
using System.Globalization;
using System.Linq;
using System.Xml.Linq;
using SixLabors.ImageSharp;
using SixLabors.ImageSharp.Drawing;
using SixLabors.ImageSharp.Drawing.Processing;
using SixLabors.ImageSharp.PixelFormats;
using SixLabors.ImageSharp.Processing;
using PMNGInk;

namespace PMNGInk.Vector
{
    /// <summary>
    /// SVG to a key plate. A prop that is shapes rather than a drawing — a wall, a bed of spikes,
    /// a railing, a run of terrain — is authored as SVG and rasterised here, so it stays editable
    /// in any vector editor and in version control as text. A drawn key plate still comes in
    /// through <see cref="PMNGInk.Plates.Ink"/> from a scan; this is the other half of the same door.
    /// </summary>
    public static class SvgPlate
    {
        //--- Only what a flat prop needs. Curves are deliberately absent: this style has none, and a
        //--- shape that wants one can approximate it with segments the way a screen print does.
        private static readonly XNamespace Svg = "http://www.w3.org/2000/svg";

        /// <summary>
        /// Renders an SVG to a transparent plate. Everything is laid down in one ink, because a key
        /// plate is one ink by definition; the spot plate is derived from it afterwards.
        /// </summary>
        public static Image<Rgba32> Render(string svgPath, Rgba32 ink, int width, int height, int supersample)
        {
            XDocument doc = XDocument.Load(svgPath);
            XElement root = doc.Root ?? throw new ArgumentException("Not an SVG: no root element.");

            (float vbX, float vbY, float vbW, float vbH) = ViewBox(root);

            //--- The file's own size is the default, so an SVG authored at the pixel size it is meant
            //--- to be drawn at needs no flags at all.
            int outW = width > 0 ? width : (int)MathF.Round(vbW);
            int outH = height > 0 ? height : (int)MathF.Round(vbH);

            if (outW <= 0 || outH <= 0)
            {
                throw new ArgumentException("Cannot size the output: give --size WxH or a viewBox on the svg.");
            }

            //--- Drawn large and boxed down. The style wants a hard edge, and ImageSharp's antialias
            //--- would leave a soft one; downsampling a supersampled plate keeps the edge crisp after
            //--- the threshold below, which is what a real screen edge looks like.
            int scale = Math.Max(1, supersample);
            var image = new Image<Rgba32>(outW * scale, outH * scale, new Rgba32(0, 0, 0, 0));

            float sx = outW * scale / vbW;
            float sy = outH * scale / vbH;

            var options = new DrawingOptions
            {
                GraphicsOptions = new GraphicsOptions { Antialias = true },
            };

            image.Mutate(ctx =>
            {
                foreach (Shape shape in Collect(root, new Transform(sx, sy, -vbX, -vbY)))
                {
                    Draw(ctx, options, shape, ink, scale);
                }
            });

            if (scale > 1)
            {
                image.Mutate(ctx => ctx.Resize(outW, outH, KnownResamplers.Box));
            }

            Harden(image, ink);
            return image;
        }

        /// <summary>
        /// Every pixel is either the ink or nothing. Downsampling leaves a fringe of part-covered
        /// pixels, and a fringe is exactly what this style does not have: a screen either passed ink
        /// or it did not. Half covered and up becomes solid, the rest becomes paper.
        /// </summary>
        private static void Harden(Image<Rgba32> image, Rgba32 ink)
        {
            image.ProcessPixelRows(accessor =>
            {
                for (int y = 0; y < accessor.Height; y++)
                {
                    Span<Rgba32> row = accessor.GetRowSpan(y);

                    for (int x = 0; x < row.Length; x++)
                    {
                        row[x] = row[x].A >= 128
                            ? new Rgba32(ink.R, ink.G, ink.B, 255)
                            : new Rgba32(0, 0, 0, 0);
                    }
                }
            });
        }

        private static (float, float, float, float) ViewBox(XElement root)
        {
            string box = (string)root.Attribute("viewBox");

            if (!string.IsNullOrWhiteSpace(box))
            {
                float[] n = Numbers(box);

                if (n.Length == 4 && n[2] > 0 && n[3] > 0)
                {
                    return (n[0], n[1], n[2], n[3]);
                }
            }

            float w = Length(root, "width");
            float h = Length(root, "height");

            if (w <= 0 || h <= 0)
            {
                throw new ArgumentException("The svg needs a viewBox, or a width and height.");
            }

            return (0f, 0f, w, h);
        }

        private static float Length(XElement element, string name)
        {
            string raw = (string)element.Attribute(name);

            if (string.IsNullOrWhiteSpace(raw))
            {
                return 0f;
            }

            //--- px and nothing else. A prop authored in millimetres is a prop authored wrong.
            raw = raw.Replace("px", string.Empty).Trim();
            return float.TryParse(raw, NumberStyles.Float, CultureInfo.InvariantCulture, out float v) ? v : 0f;
        }

        /// <summary>One shape ready to draw: its outline in output pixels, and how it is inked.</summary>
        private sealed class Shape
        {
            public IPath Path;
            public bool Filled;
            public bool Stroked;
            public float StrokeWidth;

            //--- Whether the element said so itself, as against having been given the default. A group's
            //--- style can only win over silence, and "fill defaults to on" is not silence.
            public bool FillStated;
            public bool StrokeStated;
        }

        /// <summary>Scale and offset from viewBox units to output pixels. No rotation; props do not need it.</summary>
        private readonly struct Transform
        {
            public Transform(float sx, float sy, float dx, float dy)
            {
                this.Sx = sx;
                this.Sy = sy;
                this.Dx = dx;
                this.Dy = dy;
            }

            public float Sx { get; }
            public float Sy { get; }
            public float Dx { get; }
            public float Dy { get; }

            public PointF Map(float x, float y)
            {
                return new PointF((x + Dx) * Sx, (y + Dy) * Sy);
            }
        }

        private static IEnumerable<Shape> Collect(XElement element, Transform t)
        {
            foreach (XElement child in element.Elements())
            {
                //--- A group carries style down to its children and nothing else, so it is walked
                //--- through rather than being a thing in its own right.
                if (child.Name == Svg + "g" || child.Name == Svg + "svg")
                {
                    foreach (Shape inherited in Collect(child, t))
                    {
                        yield return Inherit(inherited, child);
                    }

                    continue;
                }

                Shape shape = Build(child, t);

                if (shape != null)
                {
                    yield return shape;
                }
            }
        }

        /// <summary>Fills in what a child left unsaid from the group around it.</summary>
        private static Shape Inherit(Shape shape, XElement group)
        {
            if (!shape.FillStated && Stated(group, "fill"))
            {
                shape.Filled = IsPainted(group, "fill", true);
                shape.FillStated = true;
            }

            if (!shape.StrokeStated && Stated(group, "stroke"))
            {
                shape.Stroked = IsPainted(group, "stroke", false);
                shape.StrokeStated = true;

                float width = Length(group, "stroke-width");
                if (width > 0f)
                {
                    shape.StrokeWidth = width;
                }
            }

            return shape;
        }

        /// <summary>True when this element carries the attribute at all, however it is set.</summary>
        private static bool Stated(XElement e, string attribute)
        {
            return !string.IsNullOrWhiteSpace((string)e.Attribute(attribute));
        }

        private static Shape Build(XElement e, Transform t)
        {
            IPath path = Outline(e, t);

            if (path == null)
            {
                return null;
            }

            bool stroked = IsPainted(e, "stroke", false);
            float strokeWidth = Length(e, "stroke-width");

            return new Shape
            {
                Path = path,
                //--- SVG fills by default; only an explicit fill="none" turns it off.
                Filled = IsPainted(e, "fill", true),
                Stroked = stroked,
                StrokeWidth = strokeWidth > 0f ? strokeWidth : 1f,
                FillStated = Stated(e, "fill"),
                StrokeStated = Stated(e, "stroke"),
            };
        }

        /// <summary>True when this paint attribute puts ink down. Colour is ignored: a key plate is one ink.</summary>
        private static bool IsPainted(XElement e, string attribute, bool byDefault)
        {
            string value = (string)e.Attribute(attribute);

            if (string.IsNullOrWhiteSpace(value))
            {
                return byDefault;
            }

            return !string.Equals(value.Trim(), "none", StringComparison.OrdinalIgnoreCase);
        }

        private static IPath Outline(XElement e, Transform t)
        {
            if (e.Name == Svg + "rect")
            {
                float x = Length(e, "x"), y = Length(e, "y");
                float w = Length(e, "width"), h = Length(e, "height");

                if (w <= 0f || h <= 0f)
                {
                    return null;
                }

                return Polygon(new[] { t.Map(x, y), t.Map(x + w, y), t.Map(x + w, y + h), t.Map(x, y + h) }, true);
            }

            if (e.Name == Svg + "line")
            {
                return Polygon(new[] { t.Map(Length(e, "x1"), Length(e, "y1")), t.Map(Length(e, "x2"), Length(e, "y2")) }, false);
            }

            if (e.Name == Svg + "polygon" || e.Name == Svg + "polyline")
            {
                PointF[] points = Points((string)e.Attribute("points"), t);
                return points.Length < 2 ? null : Polygon(points, e.Name == Svg + "polygon");
            }

            if (e.Name == Svg + "path")
            {
                return FromPath((string)e.Attribute("d"), t);
            }

            return null;
        }

        private static IPath Polygon(PointF[] points, bool close)
        {
            var builder = new PathBuilder();
            builder.AddLines(points);

            if (close)
            {
                builder.CloseFigure();
            }

            return builder.Build();
        }

        private static PointF[] Points(string raw, Transform t)
        {
            float[] n = Numbers(raw);
            var points = new List<PointF>(n.Length / 2);

            for (int i = 0; i + 1 < n.Length; i += 2)
            {
                points.Add(t.Map(n[i], n[i + 1]));
            }

            return points.ToArray();
        }

        /// <summary>
        /// The straight-line subset of a path: M, L, H, V, Z, absolute or relative. A curve command
        /// throws rather than being silently dropped, because a shape that quietly loses half its
        /// outline is far worse to debug than one that refuses to render.
        /// </summary>
        private static IPath FromPath(string d, Transform t)
        {
            if (string.IsNullOrWhiteSpace(d))
            {
                return null;
            }

            var builder = new PathBuilder();
            var figure = new List<PointF>();
            float cx = 0f, cy = 0f, startX = 0f, startY = 0f;
            bool any = false;

            int i = 0;
            char command = ' ';

            while (i < d.Length)
            {
                //--- Before looking for a command letter, not only before a number: "M 10 4 L 4 30"
                //--- leaves the cursor on the space in front of the L, and reading from there found
                //--- a letter where it wanted a number and quietly stopped at the first segment.
                while (i < d.Length && (d[i] == ' ' || d[i] == ',' || d[i] == '\r' || d[i] == '\n' || d[i] == '\t'))
                {
                    i++;
                }

                if (i >= d.Length)
                {
                    break;
                }

                if (char.IsLetter(d[i]))
                {
                    command = d[i++];
                }

                if (command is 'Z' or 'z')
                {
                    Flush(builder, figure, true);
                    cx = startX;
                    cy = startY;
                    continue;
                }

                if ("CcSsQqTtAa".IndexOf(command) >= 0)
                {
                    throw new ArgumentException($"Path command '{command}' is a curve; this style has none. Use M, L, H, V and Z.");
                }

                float[] n = ReadNumbers(d, ref i, command is 'H' or 'h' or 'V' or 'v' ? 1 : 2);

                if (n.Length == 0)
                {
                    break;
                }

                bool relative = char.IsLower(command);

                switch (char.ToUpperInvariant(command))
                {
                    case 'M':
                        Flush(builder, figure, false);
                        cx = relative ? cx + n[0] : n[0];
                        cy = relative ? cy + n[1] : n[1];
                        startX = cx;
                        startY = cy;
                        //--- Any pair after the first on an M is an implicit L, which is how most editors write a polygon.
                        command = relative ? 'l' : 'L';
                        break;

                    case 'L':
                        cx = relative ? cx + n[0] : n[0];
                        cy = relative ? cy + n[1] : n[1];
                        break;

                    case 'H':
                        cx = relative ? cx + n[0] : n[0];
                        break;

                    case 'V':
                        cy = relative ? cy + n[0] : n[0];
                        break;
                }

                figure.Add(t.Map(cx, cy));
                any = true;
            }

            Flush(builder, figure, false);
            return any ? builder.Build() : null;
        }

        private static void Flush(PathBuilder builder, List<PointF> figure, bool close)
        {
            if (figure.Count >= 2)
            {
                builder.AddLines(figure.ToArray());

                if (close)
                {
                    builder.CloseFigure();
                }
                else
                {
                    builder.StartFigure();
                }
            }

            figure.Clear();
        }

        private static void Draw(IImageProcessingContext ctx, DrawingOptions options, Shape shape, Rgba32 ink, int scale)
        {
            var brush = new SolidBrush(ink);

            if (shape.Filled)
            {
                ctx.Fill(options, brush, shape.Path);
            }

            if (shape.Stroked)
            {
                ctx.Draw(options, brush, shape.StrokeWidth * scale, shape.Path);
            }
        }

        private static float[] Numbers(string raw)
        {
            if (string.IsNullOrWhiteSpace(raw))
            {
                return Array.Empty<float>();
            }

            return raw
                .Split(new[] { ' ', ',', '\t', '\r', '\n' }, StringSplitOptions.RemoveEmptyEntries)
                .Select(s => float.TryParse(s, NumberStyles.Float, CultureInfo.InvariantCulture, out float v) ? v : 0f)
                .ToArray();
        }

        /// <summary>Reads the next <paramref name="count"/> numbers out of a path string, advancing past them.</summary>
        private static float[] ReadNumbers(string d, ref int i, int count)
        {
            var read = new List<float>(count);

            while (read.Count < count && i < d.Length)
            {
                while (i < d.Length && (d[i] == ' ' || d[i] == ',' || d[i] == '\r' || d[i] == '\n' || d[i] == '\t'))
                {
                    i++;
                }

                if (i >= d.Length || char.IsLetter(d[i]))
                {
                    break;
                }

                int start = i;

                if (d[i] == '-' || d[i] == '+')
                {
                    i++;
                }

                while (i < d.Length && (char.IsDigit(d[i]) || d[i] == '.'))
                {
                    i++;
                }

                //--- Exponents appear in editor output often enough to be worth the four lines.
                if (i < d.Length && (d[i] == 'e' || d[i] == 'E'))
                {
                    i++;

                    if (i < d.Length && (d[i] == '-' || d[i] == '+'))
                    {
                        i++;
                    }

                    while (i < d.Length && char.IsDigit(d[i]))
                    {
                        i++;
                    }
                }

                if (i == start)
                {
                    break;
                }

                read.Add(float.Parse(d.Substring(start, i - start), NumberStyles.Float, CultureInfo.InvariantCulture));
            }

            return read.ToArray();
        }
    }
}
