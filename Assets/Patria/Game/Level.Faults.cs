using System;
using System.Collections;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Reflection;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;

namespace PMGuanabo2x4
{
    /// <summary>--faults and --visits, for tools/playtest/frame.py: the game looks at its own frames for pictures tied in depth and for places where the ground runs out.</summary>
    public partial class Level
    {
        /// <summary>--faults: where the findings are written; null, the usual case, looks at nothing.</summary>
        public static TextWriter Faults;

        /// <summary>--visits: places he is put at one after the other, each looked at once, and then the run ends.</summary>
        public static Queue<Vector2> Visits;

        /// <summary>True once every visit has been made.</summary>
        public static bool VisitsDone { get; private set; }

        //--- Drawn frames spent at each place, so he has landed and the view is at rest before the last one is looked at.
        private const int VisitDraws = 8;

        //--- Laid where the backdrop was: whatever of it is left at the frame's foot, no ground covers.
        private static readonly Color Bare = new Color(255, 0, 255);

        private static int visitDraws;
        private static string visitsLevel;
        private static bool looking;

        /// <summary>Counts the frame, moves him to the next place when it is time, and says whether this frame is looked at.</summary>
        private void StepFaults()
        {
            looking = false;
            if (Faults == null || Player == null)
            {
                return;
            }

            if (Visits == null)
            {
                looking = true;
                return;
            }

            //--- A place that ends the chapter would have the rest visited in the next one.
            visitsLevel = visitsLevel ?? LevelName;
            if (visitsLevel != LevelName)
            {
                Faults.WriteLine("LEFT\t" + Visits.Count);
                VisitsDone = true;
                return;
            }

            if (visitDraws == 0)
            {
                if (Visits.Count == 0)
                {
                    VisitsDone = true;
                    return;
                }

                Player.Position = Visits.Dequeue();
                SnapCamera();
            }

            visitDraws = (visitDraws + 1) % VisitDraws;
            looking = visitDraws == 0;
        }

        /// <summary>Lays the key colour over the backdrop, just before the world is drawn.</summary>
        private void BareBackdrop()
        {
            if (looking)
            {
                GraphicsDevice.Clear(Bare);
            }
        }

        /// <summary>Reads the frame's foot once the world and the near lip are drawn: GAP, the world x it runs over, how high it stands, the view.</summary>
        private void LookForGaps()
        {
            if (!looking)
            {
                return;
            }

            RenderTargetBinding[] bound = GraphicsDevice.GetRenderTargets();
            if (bound.Length == 0 || !(bound[0].RenderTarget is RenderTarget2D frame))
            {
                return;
            }

            const int Rows = 96;
            int width = frame.Width;
            Color[] whole = new Color[width * frame.Height];
            GraphicsDevice.SetRenderTarget(null);
            frame.GetData(whole);
            GraphicsDevice.SetRenderTargets(bound);
            Color[] foot = new Color[width * Rows];
            Array.Copy(whole, whole.Length - foot.Length, foot, 0, foot.Length);
            LookForLoose(whole, width, frame.Height);

            int from = -1, tallest = 0;
            for (int x = 0; x <= width; x++)
            {
                int bare = 0;
                while (x < width && bare < Rows && foot[((Rows - 1 - bare) * width) + x] == Bare)
                {
                    bare++;
                }

                if (bare > 0)
                {
                    from = from < 0 ? x : from;
                    tallest = Math.Max(tallest, bare);
                }
                else if (from >= 0)
                {
                    Rectangle him = Player.CollisionRectangle;
                    float across = (float)viewport.Width / width;
                    Faults.WriteLine(FormattableString.Invariant($"GAP\t{WorldX(from * across):F0}\t{WorldX(x * across):F0}\t{tallest * across / zoom:F0}\t{zoom:F3}\t{him.Center.X}\t{him.Bottom}\t{ViewWorld.Bottom}"));
                    from = -1;
                    tallest = 0;
                }
            }

            Faults.WriteLine(FormattableString.Invariant($"SEEN\t{Player.CollisionRectangle.Center.X}\t{Player.CollisionRectangle.Bottom}\t{zoom:F3}\t{cameraY:F0}"));
        }

        //--- A picture's ends: for each side its ink's outermost pixels there, and whether the card itself cuts them.
        private sealed class Ends
        {
            public readonly List<Point>[] At = { new List<Point>(), new List<Point>(), new List<Point>(), new List<Point>() };
            public readonly bool[] Cut = new bool[4];
        }

        private static readonly Dictionary<Texture2D, Ends> endsOf = new Dictionary<Texture2D, Ends>();
        private static readonly Point[] Outward = { new Point(0, -1), new Point(0, 1), new Point(-1, 0), new Point(1, 0) };

        /// <summary>LOOSE: a picture's foot, a hung one's top, or any side its card cuts, seen with nothing but the backdrop past it. PULLED: one in front thinned where he stands.</summary>
        private void LookForLoose(Color[] whole, int width, int height)
        {
            float k = zoom * width / viewport.Width;
            Rectangle view = ViewWorld;

            for (int i = 0; i < depthProps.Count; i++)
            {
                DepthProp prop = depthProps[i];
                if (prop.Tall || prop.SideGone || prop.Cut != null || !DepthPropOnScreen(prop))
                {
                    continue;
                }

                Rectangle at = prop.Apparent(CameraVector);
                if (prop.InFront)
                {
                    if (prop.Shown < 0.95f && prop.Shown > 0.05f)
                    {
                        Tell("PULLED", prop.Id, prop.Picture, "-", prop.Depth, at, (int)(prop.Shown * 100.0f));
                    }

                    continue;
                }

                LookAtEnds(whole, width, height, view, k, prop.Id, prop.Picture, at, prop.Scale, prop.Flipped, prop.Hung, prop.Depth);
            }

            for (int i = 0; i < StillObjects.Count; i++)
            {
                StillObject o = StillObjects[i];
                if (o.Visible && o.ActiveInScreen && o.Texture != null && o.Intent == Intent.Still && o.PictureRectangle.Intersects(view))
                {
                    LookAtEnds(whole, width, height, view, k, o.Id, o.Texture, o.PictureRectangle, o.DrawScale, false, false, 1.0f);
                }
            }
        }

        private void LookAtEnds(Color[] whole, int width, int height, Rectangle view, float k, string id, Texture2D picture, Rectangle at, float scale, bool flipped, bool hung, float depth)
        {
            Ends ends = EndsOf(picture);
            for (int side = 0; side < 4; side++)
            {
                //--- A standing thing ends at its foot and a hung one at its top; elsewhere only where the card cuts it.
                if (!ends.Cut[side] && side != (hung ? 0 : 1))
                {
                    continue;
                }

                int bare = 0;
                Point way = Outward[side];
                foreach (Point p in ends.At[side])
                {
                    float x = at.X + ((flipped ? picture.Width - 1 - p.X : p.X) * scale), y = at.Y + (p.Y * scale);
                    int sx = (int)((x + ((flipped ? -way.X : way.X) * 6) - view.X) * k), sy = (int)((y + (way.Y * 6) - view.Y) * k);
                    if (sx > 2 && sy > 2 && sx < width - 3 && sy < height - 3 && IsBare(whole[(sy * width) + sx]))
                    {
                        bare++;
                    }
                }

                if (bare >= 4 && bare * 4 >= ends.At[side].Count)
                {
                    Tell("LOOSE", id, picture, "TBLR"[side].ToString(), depth, at, bare);
                }
            }
        }

        private void Tell(string what, string id, Texture2D picture, string side, float depth, Rectangle at, int much)
        {
            Rectangle him = Player.CollisionRectangle;
            Faults.WriteLine(FormattableString.Invariant($"{what}\t{id}\t{(picture.Name ?? "made").Replace(@"Images\", string.Empty)}\t{side}\t{depth}\t{at.X}\t{at.Y}\t{at.Right}\t{at.Bottom}\t{much}\t{zoom:F3}\t{him.Center.X}\t{him.Bottom}"));
        }

        //--- The key colour, a wash of haze or night over it allowed for.
        private static bool IsBare(Color c)
        {
            return c.R > 120 && c.B > 120 && c.G * 3 < c.R && c.G * 3 < c.B;
        }

        private static Ends EndsOf(Texture2D picture)
        {
            if (endsOf.TryGetValue(picture, out Ends ends))
            {
                return ends;
            }

            const int Ink = 96;
            int w = picture.Width, h = picture.Height;
            Color[] p = new Color[w * h];
            picture.GetData(p);
            ends = new Ends();
            int first = Array.FindIndex(p, c => c.A > Ink) / w, last = Array.FindLastIndex(p, c => c.A > Ink) / w;

            for (int x = 0; x < w && last >= 0; x++)
            {
                for (int y = first; y < Math.Min(h, first + 5); y++)
                {
                    if (p[(y * w) + x].A > Ink) { ends.At[0].Add(new Point(x, first)); break; }
                }

                for (int y = last; y > Math.Max(-1, last - 5); y--)
                {
                    if (p[(y * w) + x].A > Ink) { ends.At[1].Add(new Point(x, last)); break; }
                }
            }

            for (int y = 0; y < h; y++)
            {
                if (p[y * w].A > Ink) { ends.At[2].Add(new Point(0, y)); }
                if (p[(y * w) + w - 1].A > Ink) { ends.At[3].Add(new Point(w - 1, y)); }
            }

            ends.Cut[0] = first == 0 && ends.At[0].Count > 8;
            ends.Cut[1] = last == h - 1 && ends.At[1].Count > 8;
            ends.Cut[2] = ends.At[2].Count > 8;
            ends.Cut[3] = ends.At[3].Count > 8;
            endsOf[picture] = ends;
            return ends;
        }

        private const BindingFlags Inner = BindingFlags.Instance | BindingFlags.NonPublic | BindingFlags.Public;
        private static FieldInfo batcherField, itemsField, countField, textureField, keyField;
        private static readonly FieldInfo[] cornerFields = new FieldInfo[4];

        //--- Each pair told once a run, at the first place it is seen.
        private static readonly HashSet<string> tiesTold = new HashSet<string>();

        private struct Card
        {
            public string Name;
            public float Depth;
            public Vector2 A, B, C, D;
            public Color Ink;
        }

        /// <summary>Called just before a sorted batch ends: TIE, the depth, the two pictures, where they overlap and by how much.</summary>
        private void LookForTies(SpriteBatch batch, string pass)
        {
            if (!looking)
            {
                return;
            }

            //--- MonoGame's own queue, the only place where everything drawn is told: read by name, in a diagnostic run only.
            batcherField = batcherField ?? typeof(SpriteBatch).GetField("_batcher", Inner);
            object batcher = batcherField.GetValue(batch);
            itemsField = itemsField ?? batcher.GetType().GetField("_batchItemList", Inner);
            countField = countField ?? batcher.GetType().GetField("_batchItemCount", Inner);
            IList items = (IList)itemsField.GetValue(batcher);
            int count = (int)countField.GetValue(batcher);
            Dictionary<float, List<Card>> byDepth = new Dictionary<float, List<Card>>();

            for (int i = 0; i < count; i++)
            {
                object item = items[i];
                if (textureField == null)
                {
                    Type type = item.GetType();
                    textureField = type.GetField("Texture", Inner);
                    keyField = type.GetField("SortKey", Inner);
                    string[] corners = { "vertexTL", "vertexTR", "vertexBR", "vertexBL" };
                    for (int c = 0; c < 4; c++)
                    {
                        cornerFields[c] = type.GetField(corners[c], Inner);
                    }
                }

                Texture2D texture = (Texture2D)textureField.GetValue(item);
                VertexPositionColorTexture a = (VertexPositionColorTexture)cornerFields[0].GetValue(item);
                if (a.Color.A == 0)
                {
                    continue;
                }

                Card d = new Card
                {
                    Name = string.IsNullOrEmpty(texture.Name) ? "made " + texture.Width + "x" + texture.Height : texture.Name.Replace(@"Images\", string.Empty),
                    Depth = -(float)keyField.GetValue(item),
                    Ink = a.Color,
                    A = Flat(a),
                    B = Flat((VertexPositionColorTexture)cornerFields[1].GetValue(item)),
                    C = Flat((VertexPositionColorTexture)cornerFields[2].GetValue(item)),
                    D = Flat((VertexPositionColorTexture)cornerFields[3].GetValue(item)),
                };

                if (!byDepth.TryGetValue(d.Depth, out List<Card> same))
                {
                    byDepth[d.Depth] = same = new List<Card>();
                }

                same.Add(d);
            }

            foreach (List<Card> same in byDepth.Values)
            {
                for (int i = 0; i < same.Count; i++)
                {
                    for (int k = i + 1; k < same.Count; k++)
                    {
                        Card p = same[i], q = same[k];
                        string pair = pass + "\t" + (string.CompareOrdinal(p.Name, q.Name) <= 0 ? p.Name + "\t" + q.Name : q.Name + "\t" + p.Name);

                        //--- One picture twice in one ink at one place looks the same whichever is over the other.
                        //--- Nor does the order of two washes of one ink show: a white dot made here, or any blot in black, laid thinner or thicker.
                        bool wash = p.Name == q.Name && (p.Name.StartsWith("made ") || (p.Ink.R | p.Ink.G | p.Ink.B | q.Ink.R | q.Ink.G | q.Ink.B) == 0) && OneInk(p.Ink, q.Ink);
                        bool twin = wash || (p.Name == q.Name && p.Ink == q.Ink && p.A == q.A && p.C == q.C);
                        if (twin || tiesTold.Contains(pair) || Overlap(p, q) < 2.0f)
                        {
                            continue;
                        }

                        tiesTold.Add(pair);
                        Vector2 at = (Centre(p) + Centre(q)) * 0.5f;
                        Faults.WriteLine(FormattableString.Invariant($"TIE\t{p.Depth:F8}\t{pair}\t{at.X:F0}\t{at.Y:F0}\t{Overlap(p, q):F0}\t{Player.CollisionRectangle.Center.X}\t{Player.CollisionRectangle.Bottom}"));
                    }
                }
            }
        }

        /// <summary>True when one premultiplied ink is the other thinned.</summary>
        private static bool OneInk(Color p, Color q)
        {
            return Math.Abs((p.R * q.A) - (q.R * p.A)) < 512 && Math.Abs((p.G * q.A) - (q.G * p.A)) < 512 && Math.Abs((p.B * q.A) - (q.B * p.A)) < 512;
        }

        private static Vector2 Flat(VertexPositionColorTexture v)
        {
            return new Vector2(v.Position.X, v.Position.Y);
        }

        private static Vector2 Centre(Card d)
        {
            return (d.A + d.C) * 0.5f;
        }

        /// <summary>How deep two turned cards lie into each other, by the least of their four axes; nothing or less when they do not meet.</summary>
        private static float Overlap(Card p, Card q)
        {
            float least = float.MaxValue;
            Vector2[] ps = { p.A, p.B, p.C, p.D }, qs = { q.A, q.B, q.C, q.D };
            foreach (Vector2 side in new[] { p.B - p.A, p.D - p.A, q.B - q.A, q.D - q.A })
            {
                if (side.LengthSquared() < 0.0001f)
                {
                    continue;
                }

                Vector2 axis = Vector2.Normalize(side);
                Reach(ps, axis, out float p0, out float p1);
                Reach(qs, axis, out float q0, out float q1);
                least = Math.Min(least, Math.Min(p1, q1) - Math.Max(p0, q0));
            }

            return least == float.MaxValue ? 0.0f : least;
        }

        private static void Reach(Vector2[] corners, Vector2 axis, out float from, out float to)
        {
            from = float.MaxValue;
            to = float.MinValue;
            foreach (Vector2 c in corners)
            {
                float at = Vector2.Dot(c, axis);
                from = Math.Min(from, at);
                to = Math.Max(to, at);
            }
        }

        /// <summary>--visits' file, one "x,y" a line.</summary>
        public static Queue<Vector2> ReadVisits(string path)
        {
            Queue<Vector2> places = new Queue<Vector2>();
            foreach (string line in File.ReadAllLines(path))
            {
                string[] xy = line.Split(',');
                if (xy.Length == 2)
                {
                    places.Enqueue(new Vector2(float.Parse(xy[0], CultureInfo.InvariantCulture), float.Parse(xy[1], CultureInfo.InvariantCulture)));
                }
            }

            return places;
        }
    }
}
