using System;
using System.Collections.Generic;
using System.IO;
using System.Text.Json;
using System.Text.Json.Serialization;
using SixLabors.ImageSharp;
using SixLabors.ImageSharp.PixelFormats;

namespace PMNGInk
{
    /// <summary>One drawn body part. Pivot is in the part's own pixels; Rest is where that pivot sits when a pose says nothing.</summary>
    public sealed class RigPart
    {
        public string Name { get; set; }
        public string File { get; set; }
        public float[] Pivot { get; set; }
        public float[] Rest { get; set; }
        public int Z { get; set; }
    }

    /// <summary>A part's placement in one frame. Everything is optional; what is missing falls back to Rest.</summary>
    public sealed class RigPose
    {
        public float? X { get; set; }
        public float? Y { get; set; }
        public float Rot { get; set; }
        public float Scale { get; set; } = 1.0f;
        public bool FlipX { get; set; }
        public bool Hidden { get; set; }
    }

    /// <summary>One clip is one row of the sheet. Width is per row, which is what the engine's SpriteSheetState expects.</summary>
    public sealed class RigClip
    {
        public string Name { get; set; }

        /// <summary>Maps to SpriteState. Defaults to Name when absent.</summary>
        public string State { get; set; }

        /// <summary>Cell width for this row. Null measures it from the art.</summary>
        public int? FrameWidth { get; set; }

        /// <summary>False plays once and reverts to Stand, matching loopStatus in UserControlledSprite.</summary>
        public bool Loop { get; set; } = true;

        public List<Dictionary<string, RigPose>> Frames { get; set; } = new();
    }

    public sealed class RigDoc
    {
        public int[] FrameSize { get; set; }
        public List<RigPart> Parts { get; set; } = new();
        public List<RigClip> Clips { get; set; } = new();

        public static readonly JsonSerializerOptions Json = new JsonSerializerOptions
        {
            PropertyNameCaseInsensitive = true,
            WriteIndented = true,
            DefaultIgnoreCondition = JsonIgnoreCondition.WhenWritingNull,
        };

        public static RigDoc Load(string path)
        {
            return JsonSerializer.Deserialize<RigDoc>(File.ReadAllText(path), Json);
        }
    }

    /// <summary>Poses cut-out parts into flat frames. The engine only ever sees the baked sheet.</summary>
    public static class Rig
    {
        /// <summary>Renders each clip into its own row, cropped to that clip's width. Rows are ragged on purpose.</summary>
        public static List<SheetRow> Bake(RigDoc doc, string dir, int workW, int rowH, bool uniform)
        {
            Dictionary<string, Image<Rgba32>> art = new(StringComparer.OrdinalIgnoreCase);
            foreach (RigPart p in doc.Parts)
            {
                string path = Path.Combine(dir, p.File);
                if (!File.Exists(path))
                {
                    throw new FileNotFoundException($"Rig part '{p.Name}' missing its art: {path}");
                }
                art[p.Name] = Image.Load<Rgba32>(path);
            }

            List<RigPart> drawOrder = new List<RigPart>(doc.Parts);
            drawOrder.Sort((a, b) => a.Z.CompareTo(b.Z));

            List<SheetRow> rows = new List<SheetRow>();

            foreach (RigClip clip in doc.Clips)
            {
                List<Image<Rgba32>> wide = new List<Image<Rgba32>>();

                for (int i = 0; i < clip.Frames.Count; i++)
                {
                    Image<Rgba32> frame = new Image<Rgba32>(workW, rowH);
                    Dictionary<string, RigPose> pose = clip.Frames[i] ?? new Dictionary<string, RigPose>();

                    foreach (RigPart part in drawOrder)
                    {
                        pose.TryGetValue(part.Name, out RigPose p);
                        if (p != null && p.Hidden) continue;

                        DrawPart(frame, art[part.Name], part, p);
                    }

                    wide.Add(frame);
                }

                //--- One window for the whole clip, so motion inside it survives the crop.
                (int minX, int maxX) = UnionSpan(wide);
                int measured = maxX - minX + 1;
                int cellW = uniform ? workW : (clip.FrameWidth ?? Math.Max(2, measured + 2));
                int left = uniform ? 0 : minX - (cellW - measured) / 2;

                List<Image<Rgba32>> cropped = new List<Image<Rgba32>>();
                foreach (Image<Rgba32> f in wide)
                {
                    Image<Rgba32> cell = new Image<Rgba32>(cellW, rowH);
                    Sheets.Blit(f, cell, -left, 0);
                    cropped.Add(cell);
                    f.Dispose();
                }

                rows.Add(new SheetRow
                {
                    Name = clip.Name,
                    State = string.IsNullOrWhiteSpace(clip.State) ? clip.Name : clip.State,
                    FrameWidth = cellW,
                    Loop = clip.Loop,
                    Frames = cropped,
                });
            }

            foreach (Image<Rgba32> a in art.Values) a.Dispose();

            return rows;
        }

        /// <summary>Horizontal extent of everything drawn across a clip, so every frame is cut with the same window.</summary>
        private static (int, int) UnionSpan(List<Image<Rgba32>> frames)
        {
            int minX = int.MaxValue, maxX = int.MinValue;

            foreach (Image<Rgba32> f in frames)
            {
                for (int y = 0; y < f.Height; y++)
                {
                    for (int x = 0; x < f.Width; x++)
                    {
                        if (f[x, y].A == 0) continue;
                        if (x < minX) minX = x;
                        if (x > maxX) maxX = x;
                    }
                }
            }

            //--- An empty clip still needs a cell, or the row collapses to nothing.
            if (minX > maxX)
            {
                int w = frames.Count > 0 ? frames[0].Width : 2;
                return (w / 4, w / 2);
            }

            return (minX, maxX);
        }

        /// <summary>Inverse-maps each target pixel back into the part. Nearest sample on purpose - the style has no soft edges.</summary>
        private static void DrawPart(Image<Rgba32> frame, Image<Rgba32> src, RigPart part, RigPose pose)
        {
            float px = part.Pivot != null && part.Pivot.Length > 0 ? part.Pivot[0] : src.Width * 0.5f;
            float py = part.Pivot != null && part.Pivot.Length > 1 ? part.Pivot[1] : src.Height * 0.5f;

            float restX = part.Rest != null && part.Rest.Length > 0 ? part.Rest[0] : frame.Width * 0.5f;
            float restY = part.Rest != null && part.Rest.Length > 1 ? part.Rest[1] : frame.Height * 0.5f;

            float tx = pose?.X ?? restX;
            float ty = pose?.Y ?? restY;
            float rot = pose?.Rot ?? 0.0f;
            float scale = pose == null || pose.Scale == 0.0f ? 1.0f : pose.Scale;
            bool flip = pose?.FlipX ?? false;

            double r = -rot * Math.PI / 180.0;
            float cos = (float)Math.Cos(r);
            float sin = (float)Math.Sin(r);

            //--- Only walk the part's transformed bounding box, not the whole frame.
            float reach = (Math.Max(src.Width, src.Height) * Math.Abs(scale)) + 2.0f;
            int x0 = Math.Max(0, (int)(tx - reach));
            int x1 = Math.Min(frame.Width - 1, (int)(tx + reach));
            int y0 = Math.Max(0, (int)(ty - reach));
            int y1 = Math.Min(frame.Height - 1, (int)(ty + reach));

            for (int y = y0; y <= y1; y++)
            {
                for (int x = x0; x <= x1; x++)
                {
                    float dx = x - tx;
                    float dy = y - ty;

                    float ux = dx * cos - dy * sin;
                    float uy = dx * sin + dy * cos;

                    ux /= scale;
                    uy /= scale;

                    if (flip) ux = -ux;

                    int sx = (int)Math.Round(ux + px);
                    int sy = (int)Math.Round(uy + py);

                    if (sx < 0 || sy < 0 || sx >= src.Width || sy >= src.Height) continue;

                    Rgba32 s = src[sx, sy];
                    if (s.A == 0) continue;

                    frame[x, y] = s.A == 255 ? s : Sheets.Over(s, frame[x, y]);
                }
            }
        }

        /// <summary>Scaffolds a rig.json from whatever parts are already in the folder, ready to hand-edit.</summary>
        public static RigDoc Scaffold(string dir, int frameW, int frameH)
        {
            RigDoc doc = new RigDoc { FrameSize = new[] { frameW, frameH } };

            string[] files = Directory.GetFiles(dir, "*.png");
            Array.Sort(files, StringComparer.OrdinalIgnoreCase);

            int z = 0;
            foreach (string f in files)
            {
                using Image<Rgba32> img = Image.Load<Rgba32>(f);
                doc.Parts.Add(new RigPart
                {
                    Name = Path.GetFileNameWithoutExtension(f),
                    File = Path.GetFileName(f),
                    Pivot = new[] { img.Width * 0.5f, img.Height * 0.5f },
                    Rest = new[] { frameW * 0.5f, frameH * 0.5f },
                    Z = z++,
                });
            }

            //--- Row order and loop flags match the switch in UserControlledSprite.
            (string state, bool loop)[] playerRows =
            {
                ("Walk", true), ("Stand", true), ("ExertForce", false), ("Run", true),
                ("Kick", false), ("ClimbBack", false), ("Morph", false), ("Jump", true),
                ("Spit", false), ("TakeHit", false), ("OutOfBlood", false),
                ("JumpWithRoll", false), ("Win", false),
            };

            foreach ((string state, bool loop) in playerRows)
            {
                RigClip clip = new RigClip { Name = state, State = state, Loop = loop };
                clip.Frames.Add(new Dictionary<string, RigPose>());
                doc.Clips.Add(clip);
            }

            return doc;
        }
    }
}
