using System;
using System.Collections.Generic;
using System.Text.Json;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Models;
using PMGuanabo2x4.Services;

namespace PMGuanabo2x4
{
    /// <summary>
    /// Small drawings that each turn about a root on a spring (tools/ballpen/foliage.py): grass blades parted by his legs as he walks
    /// through, vine leaves stirred as he climbs, all swaying in the wind. Blades share a spring by the clump, leaves have one each. Only
    /// what is in view is worked, and a spring at rest with nobody near sleeps on the wind's own sway.
    /// </summary>
    public sealed class Rustle
    {
        /// <summary>A row of cells drawn DENSITY times the game's size, and where each turns (its .rustle.json).</summary>
        public sealed class Atlas
        {
            public Texture2D Texture;
            public Rectangle[] Cells;
            public Vector2[] Roots;
            public bool[] Seed;
            public float Scale;
            public float CellHeight;

            /// <summary>Each cell's height in the game.</summary>
            public float[] Heights;

            /// <summary>Per stem cell, where its leaves hang: [x, y] in the cell and the leaf's turn in radians; null for a cell without.</summary>
            public Vector3[][] Anchors;

            /// <summary>The leaf cells, a set per leaf: one cell, or open, half and shut for a plant that folds.</summary>
            public short[][] LeafSets;
            public bool[] IsLeaf;

            /// <summary>Its leaves fold shut where his legs touch them (the mimosa).</summary>
            public bool Fold;

            public static Atlas Load(Texture2D texture, string name)
            {
                using JsonDocument doc = JsonDocument.Parse(ContentPaths.ReadText("Images", name + ".rustle.json"));
                JsonElement root = doc.RootElement;
                int w = root.GetProperty("Cell")[0].GetInt32();
                int h = root.GetProperty("Cell")[1].GetInt32();
                JsonElement roots = root.GetProperty("Roots");
                Atlas a = new Atlas { Texture = texture, Cells = new Rectangle[roots.GetArrayLength()], Roots = new Vector2[roots.GetArrayLength()] };
                a.Seed = new bool[a.Cells.Length];
                a.IsLeaf = new bool[a.Cells.Length];
                a.Anchors = new Vector3[a.Cells.Length][];
                a.Heights = new float[a.Cells.Length];
                a.LeafSets = Array.Empty<short[]>();
                a.Scale = 1.0f / root.GetProperty("Density").GetSingle();
                bool sized = root.TryGetProperty("Rects", out JsonElement rects);

                for (int i = 0; i < a.Cells.Length; i++)
                {
                    a.Cells[i] = sized ? new Rectangle(rects[i][0].GetInt32(), rects[i][1].GetInt32(), rects[i][2].GetInt32(), rects[i][3].GetInt32()) : new Rectangle(i * w, 0, w, h);
                    a.Roots[i] = new Vector2(roots[i][0].GetSingle(), roots[i][1].GetSingle());
                    a.Heights[i] = a.Cells[i].Height * a.Scale;
                    a.CellHeight = Math.Max(a.CellHeight, a.Heights[i]);
                }

                if (root.TryGetProperty("Anchors", out JsonElement anchors))
                {
                    foreach (JsonProperty stem in anchors.EnumerateObject())
                    {
                        int cell = int.Parse(stem.Name);
                        var list = new List<Vector3>();

                        foreach (JsonElement an in stem.Value.EnumerateArray())
                        {
                            list.Add(new Vector3(an[0].GetSingle(), an[1].GetSingle(), MathHelper.ToRadians(an[2].GetSingle())));
                        }

                        a.Anchors[cell] = list.ToArray();
                    }
                }

                if (root.TryGetProperty("Leaves", out JsonElement leaves))
                {
                    var sets = new List<short[]>();

                    foreach (JsonElement set in leaves.EnumerateArray())
                    {
                        var cells = new List<short>();

                        foreach (JsonElement c in set.EnumerateArray())
                        {
                            cells.Add((short)c.GetInt32());
                            a.IsLeaf[c.GetInt32()] = true;
                        }

                        sets.Add(cells.ToArray());
                    }

                    a.LeafSets = sets.ToArray();
                }

                a.Fold = root.TryGetProperty("Fold", out JsonElement fold) && fold.ValueKind == JsonValueKind.True;

                if (root.TryGetProperty("Seeds", out JsonElement seeds))
                {
                    foreach (JsonElement s in seeds.EnumerateArray())
                    {
                        a.Seed[s.GetInt32()] = true;
                    }
                }

                return a;
            }
        }

        private struct Sprite
        {
            public Vector2 At;
            public float Rest;
            public float Size;
            public float Flex;
            public float Phase;
            public Color Shade;
            public short Cell;
            public bool Flip;
            public bool Front;
            public int Group;

            /// <summary>The stem it hangs from, as its index + 1 (0 for a stem or blade), and where on it, in the stem's cell pixels.</summary>
            public int Stem;
            public Vector2 Offset;

            /// <summary>A folding leaf's half and shut cells.</summary>
            public short Cell2, Cell3;

            /// <summary>How far from At it can reach, for culling.</summary>
            public float Reach;
        }

        private readonly Atlas atlas;
        private readonly Sprite[] sprites;

        //--- The springs, sorted by x: where each stands, the y of the ground (or the leaf) it answers at, how far behind his line, its turn.
        private readonly float[] gx, gy, gDepth, stiff;
        private readonly float[] angle, spin;
        private readonly bool hanging;
        private readonly float wind;

        //--- Drawn far first: the sprites behind his line and in front of it, each in that order.
        private readonly int[] behind, infront;
        private readonly float left, right;

        //--- A folding plant's springs: how shut each clump is, and when his legs last touched it.
        private readonly float[] fold, touchedAt;

        //--- The sprites behind and in front, indexed by x so a draw visits only what is near the view, in their draw order (Visible).
        private readonly Buckets behindIndex, infrontIndex;
        private readonly int[] visible;
        private float maxReach;

        private Vector2 lastBody;
        private bool lastGrounded = true;
        private bool seenBody;

        /// <summary>Sideways at most, in radians, a blade or leaf is pressed.</summary>
        private const float MostBend = 1.25f;
        private const float Damping = 8.5f;

        /// <summary>How far behind or in front of his line a blade is still reached by his legs.</summary>
        private const float LegDepth = 42.0f;

        /// <summary>A shut mimosa stays shut this long after the last touch, then opens over FoldOpen seconds.</summary>
        private const float FoldHold = 3.0f, FoldOpen = 3.5f;

        /// <summary>The width of a culling bucket, and the margin past the view either side that is still drawn.</summary>
        private const float BucketWidth = 256.0f, CullMargin = 40.0f;

        private sealed class Buckets
        {
            public float X0;
            public int[] Start, Items, Cursor;
        }

        private Rustle(Atlas atlas, List<Sprite> list, List<float[]> groups, bool hanging, float wind)
        {
            this.atlas = atlas;
            this.hanging = hanging;
            this.wind = wind;
            sprites = list.ToArray();
            int n = groups.Count;
            gx = new float[n];
            gy = new float[n];
            gDepth = new float[n];
            stiff = new float[n];
            angle = new float[n];
            spin = new float[n];

            if (atlas.Fold)
            {
                fold = new float[n];
                touchedAt = new float[n];
                Array.Fill(touchedAt, -100.0f);
            }

            left = float.MaxValue;
            right = float.MinValue;

            for (int g = 0; g < n; g++)
            {
                gx[g] = groups[g][0];
                gy[g] = groups[g][1];
                gDepth[g] = groups[g][2];
                stiff[g] = groups[g][3];
            }

            var back = new List<int>();
            var front = new List<int>();

            for (int i = 0; i < sprites.Length; i++)
            {
                (sprites[i].Front ? front : back).Add(i);
                float reach = sprites[i].Reach;
                maxReach = Math.Max(maxReach, reach);
                left = Math.Min(left, sprites[i].At.X - reach);
                right = Math.Max(right, sprites[i].At.X + reach);
            }

            //--- Far first, then west to east; leaves keep the order the drawing gave them.
            Comparison<int> farFirst = (a, b) =>
            {
                float da = gDepth[sprites[a].Group], db = gDepth[sprites[b].Group];
                return da != db ? db.CompareTo(da) : a.CompareTo(b);
            };
            back.Sort(farFirst);
            front.Sort(farFirst);
            behind = back.ToArray();
            infront = front.ToArray();
            behindIndex = Index(behind);
            infrontIndex = Index(infront);
            visible = new int[Math.Max(behind.Length, infront.Length)];
        }

        /// <summary>A draw list's positions by bucket of x, each bucket's in draw order.</summary>
        private Buckets Index(int[] list)
        {
            var b = new Buckets { X0 = float.MaxValue };
            float x1 = float.MinValue;

            foreach (int i in list)
            {
                b.X0 = Math.Min(b.X0, sprites[i].At.X);
                x1 = Math.Max(x1, sprites[i].At.X);
            }

            int n = list.Length == 0 ? 0 : (int)((x1 - b.X0) / BucketWidth) + 1;
            b.Start = new int[n + 1];
            b.Cursor = new int[n + 1];
            b.Items = new int[list.Length];

            foreach (int i in list)
            {
                b.Start[(int)((sprites[i].At.X - b.X0) / BucketWidth) + 1]++;
            }

            for (int k = 0; k < n; k++)
            {
                b.Start[k + 1] += b.Start[k];
            }

            Array.Copy(b.Start, b.Cursor, n + 1);

            for (int k = 0; k < list.Length; k++)
            {
                int bucket = (int)((sprites[list[k]].At.X - b.X0) / BucketWidth);
                b.Items[b.Cursor[bucket]++] = k;
            }

            return b;
        }

        /// <summary>The positions in a draw list of what may be in view, in draw order: the buckets under the view merged.</summary>
        private int Visible(Buckets b, Rectangle view)
        {
            int last = b.Start.Length - 2;

            if (last < 0)
            {
                return 0;
            }

            float reach = maxReach + CullMargin;
            int b0 = Math.Max(0, (int)Math.Floor((view.Left - reach - b.X0) / BucketWidth));
            int b1 = Math.Min(last, (int)Math.Floor((view.Right + reach - b.X0) / BucketWidth));
            int count = 0;

            if (b1 < b0)
            {
                return 0;
            }

            if (b0 == b1)
            {
                count = b.Start[b0 + 1] - b.Start[b0];
                Array.Copy(b.Items, b.Start[b0], visible, 0, count);
                return count;
            }

            for (int k = b0; k <= b1; k++)
            {
                b.Cursor[k] = b.Start[k];
            }

            while (true)
            {
                int best = -1, item = int.MaxValue;

                for (int k = b0; k <= b1; k++)
                {
                    int c = b.Cursor[k];

                    if (c < b.Start[k + 1] && b.Items[c] < item)
                    {
                        item = b.Items[c];
                        best = k;
                    }
                }

                if (best < 0)
                {
                    return count;
                }

                visible[count++] = item;
                b.Cursor[best]++;
            }
        }

        /// <summary>Low grass over a stretch of his line: clumps of blades from FarDepth behind it to NearDepth in front, thinning at the ends.</summary>
        public static Rustle Grass(GrassObjectModel model, Atlas atlas)
        {
            var rnd = new Random(model.Seed);
            float[][] line = model.Line;
            float x0 = line[0][0], x1 = line[line.Length - 1][0];
            float step = 100.0f / Math.Max(0.5f, model.Density);
            float lo = model.Height != null && model.Height.Length == 2 ? model.Height[0] : 14.0f;
            float hi = model.Height != null && model.Height.Length == 2 ? model.Height[1] : 30.0f;
            var list = new List<Sprite>();
            var groups = new List<float[]>();
            var blades = new List<int>();
            var seeds = new List<int>();

            for (int c = 0; c < atlas.Cells.Length; c++)
            {
                if (!atlas.IsLeaf[c])
                {
                    (atlas.Seed[c] ? seeds : blades).Add(c);
                }
            }

            for (float x = x0 + (float)(rnd.NextDouble() * step); x < x1; x += step * (0.55f + (float)rnd.NextDouble() * 0.9f))
            {
                //--- Thinning over the last stretch at each end, so a patch never stops on a ruled line.
                float edge = Math.Min(x - x0, x1 - x) / Math.Max(1.0f, model.Fade);

                if (rnd.NextDouble() > edge)
                {
                    continue;
                }

                float depth = model.Far - (float)rnd.NextDouble() * (model.Far + model.Near);
                float ground = LineY(line, x);
                int g = groups.Count;
                groups.Add(new[] { x, ground, depth, 150.0f * (0.75f + (float)rnd.NextDouble() * 0.5f) });

                //--- Further back smaller and a little darker; in front, taller.
                float far = depth > 0.0f ? depth / Math.Max(1.0f, model.Far) : 0.0f;
                float near = depth < 0.0f ? -depth / Math.Max(1.0f, model.Near) : 0.0f;
                float tall = (1.0f - (0.25f * far)) * (1.0f + (0.18f * near));
                int shade = (int)(255 * (1.0f - (0.1f * far)));
                //--- A tuft crowded close (Fabio, 2026-12-10: "more crowded, less separated"): many blades from one root, fanned a little.
                int fewest = model.Blades != null && model.Blades.Length == 2 ? model.Blades[0] : 6;
                int most = model.Blades != null && model.Blades.Length == 2 ? model.Blades[1] : 10;
                int count = fewest + rnd.Next(Math.Max(1, most - fewest + 1));
                float fan = 0.6f / count;

                for (int b = 0; b < count; b++)
                {
                    bool isSeed = seeds.Count > 0 && rnd.NextDouble() < model.Seeds;
                    int cell = isSeed ? seeds[rnd.Next(seeds.Count)] : blades[rnd.Next(blades.Count)];
                    float h = lo + (float)rnd.NextDouble() * (hi - lo);
                    var stem = new Sprite
                    {
                        At = new Vector2(x + (float)(rnd.NextDouble() * 4.0 - 2.0), ground - depth + (float)rnd.NextDouble() * 2.0f),
                        Rest = ((b - ((count - 1) * 0.5f)) * fan) + (float)((rnd.NextDouble() - 0.5) * 0.12),
                        Size = (isSeed ? 1.15f : 1.0f) * h * tall / (atlas.Heights[cell] * 0.8f),
                        Flex = 0.75f + (float)rnd.NextDouble() * 0.45f,
                        Phase = (float)(rnd.NextDouble() * MathHelper.TwoPi),
                        Shade = new Color(shade, shade, shade),
                        Cell = (short)cell,
                        Flip = rnd.Next(2) == 0,
                        Front = depth < 0.0f,
                        Group = g,
                    };
                    stem.Reach = atlas.Heights[cell] * stem.Size;
                    list.Add(stem);
                    AddLeaves(list, atlas, rnd, list.Count - 1, shade);
                }
            }

            return new Rustle(atlas, list, groups, false, model.Wind);
        }

        /// <summary>The leaves a stem carries, at its cell's anchors, each on a random leaf of the atlas, mirrored with the stem.</summary>
        private static void AddLeaves(List<Sprite> list, Atlas atlas, Random rnd, int index, int shade)
        {
            Sprite stem = list[index];
            Vector3[] anchors = atlas.Anchors[stem.Cell];

            if (anchors == null || atlas.LeafSets.Length == 0)
            {
                return;
            }

            Vector2 root = atlas.Roots[stem.Cell];
            float flip = stem.Flip ? -1.0f : 1.0f;

            foreach (Vector3 an in anchors)
            {
                short[] set = atlas.LeafSets[rnd.Next(atlas.LeafSets.Length)];
                var offset = new Vector2((an.X - root.X) * flip, an.Y - root.Y);
                float size = stem.Size * (0.85f + (float)rnd.NextDouble() * 0.3f);
                //--- A little lighter than its stem, some leaves a shade apart.
                int s = Math.Min(255, shade + rnd.Next(-14, 6));
                list.Add(new Sprite
                {
                    At = stem.At,
                    Rest = (an.Z * flip) + (float)((rnd.NextDouble() - 0.5) * 0.2),
                    Size = size,
                    Flex = 1.0f,
                    Phase = (float)(rnd.NextDouble() * MathHelper.TwoPi),
                    Shade = new Color(s, s, s),
                    Cell = set[0],
                    Cell2 = set[Math.Min(1, set.Length - 1)],
                    Cell3 = set[set.Length - 1],
                    Flip = rnd.Next(2) == 0,
                    Front = stem.Front,
                    Group = stem.Group,
                    Stem = index + 1,
                    Offset = offset,
                    Reach = (offset.Length() * stem.Size * atlas.Scale) + (atlas.Heights[set[0]] * size),
                });
            }
        }

        /// <summary>A vine's leaves, from its .leaves.json: [x, y, degrees, cell, size, 1 in front of his line] in its picture, laid at `at`.</summary>
        public static Rustle Leaves(string name, Vector2 at, Func<string, Texture2D> load)
        {
            using JsonDocument doc = JsonDocument.Parse(ContentPaths.ReadText("Images", name + ".leaves.json"));
            string atlasName = doc.RootElement.GetProperty("Atlas").GetString();
            Atlas atlas = Atlas.Load(load(atlasName), atlasName);
            var rnd = new Random(Services.StableHash.Of(name) & 0xffff);
            var list = new List<Sprite>();
            var groups = new List<float[]>();

            foreach (JsonElement e in doc.RootElement.GetProperty("Leaves").EnumerateArray())
            {
                var p = new Vector2(at.X + e[0].GetSingle(), at.Y + e[1].GetSingle());
                bool front = e[5].GetInt32() != 0;
                int shade = front ? 255 : 215;
                groups.Add(new[] { p.X, p.Y, front ? -1.0f : 1.0f, 70.0f * (0.7f + (float)rnd.NextDouble() * 0.6f) });
                list.Add(new Sprite
                {
                    At = p,
                    Rest = MathHelper.ToRadians(e[2].GetSingle()),
                    Size = e[4].GetSingle(),
                    Flex = 0.8f + (float)rnd.NextDouble() * 0.4f,
                    Phase = (float)(rnd.NextDouble() * MathHelper.TwoPi),
                    Shade = new Color(shade, shade, shade),
                    Cell = (short)e[3].GetInt32(),
                    Flip = rnd.Next(2) == 0,
                    Front = front,
                    Group = groups.Count - 1,
                    Reach = atlas.CellHeight * e[4].GetSingle(),
                });
            }

            //--- Leaves need their springs sorted by x like blades: sort both together.
            int[] order = new int[groups.Count];
            for (int i = 0; i < order.Length; i++)
            {
                order[i] = i;
            }
            Array.Sort(order, (a, b) => groups[a][0].CompareTo(groups[b][0]));
            int[] where = new int[order.Length];
            var sorted = new List<float[]>(groups.Count);
            for (int i = 0; i < order.Length; i++)
            {
                where[order[i]] = i;
                sorted.Add(groups[order[i]]);
            }
            for (int i = 0; i < list.Count; i++)
            {
                Sprite s = list[i];
                s.Group = where[s.Group];
                list[i] = s;
            }

            return new Rustle(atlas, list, sorted, true, 0.7f);
        }

        private static float LineY(float[][] line, float x)
        {
            if (x <= line[0][0])
            {
                return line[0][1];
            }

            for (int i = 1; i < line.Length; i++)
            {
                if (x <= line[i][0])
                {
                    float t = (x - line[i - 1][0]) / Math.Max(1e-3f, line[i][0] - line[i - 1][0]);
                    return line[i - 1][1] + ((line[i][1] - line[i - 1][1]) * t);
                }
            }

            return line[line.Length - 1][1];
        }

        /// <summary>The first spring at or past x.</summary>
        private int FirstFrom(float x)
        {
            int lo = 0, hi = gx.Length;

            while (lo < hi)
            {
                int mid = (lo + hi) >> 1;

                if (gx[mid] < x)
                {
                    lo = mid + 1;
                }
                else
                {
                    hi = mid;
                }
            }

            return lo;
        }

        public bool InView(Rectangle view)
        {
            return right >= view.Left - 40 && left <= view.Right + 40;
        }

        /// <summary>The wind's lean at x: a breeze from the west in slow gusts, two waves running through it.</summary>
        private float Wind(float x, float clock)
        {
            float gust = 0.7f + (0.3f * (float)Math.Sin(clock * 0.23f + (x * 0.0007f)));
            return wind * gust * (0.025f + (0.055f * (float)Math.Sin((clock * 1.7f) - (x * 0.012f))) + (0.03f * (float)Math.Sin((clock * 3.1f) - (x * 0.037f) + 1.1f)));
        }

        /// <summary>Works the springs in view: the wind, his body pressing them aside, a landing throwing them out.</summary>
        public void Update(float elapsed, float clock, Rectangle body, bool grounded, Rectangle view)
        {
            if (!InView(view) || elapsed <= 0.0f)
            {
                seenBody = false;
                return;
            }

            float dt = Math.Min(elapsed, 1.0f / 30.0f);
            Vector2 centre = new Vector2(body.Center.X, body.Bottom);
            //--- His speed from where his body went, so a climb (which sets his place, not his speed) stirs the leaves too.
            Vector2 moved = seenBody ? (centre - lastBody) / elapsed : Vector2.Zero;
            bool landed = seenBody && grounded && !lastGrounded;
            lastBody = centre;
            lastGrounded = grounded;
            seenBody = true;

            float half = body.Width * 0.5f;
            int from = FirstFrom(view.Left - 60);

            for (int g = from; g < gx.Length && gx[g] <= view.Right + 60; g++)
            {
                float target = Wind(gx[g], clock);
                float dx = gx[g] - body.Center.X;
                float ad = Math.Abs(dx);
                float side = dx >= 0.0f ? 1.0f : -1.0f;
                bool touched = false;

                if (hanging)
                {
                    //--- A leaf his body is against is pressed aside, and his moving shakes it.
                    float reachX = half + 14.0f;

                    if (ad < reachX && gy[g] > body.Top - 14 && gy[g] < body.Bottom + 6)
                    {
                        float k = 1.0f - (ad / reachX);
                        target += side * 0.75f * k;
                        float shake = Math.Min(1.0f, moved.Length() / 140.0f);
                        spin[g] += (float)Math.Sin((clock * 23.0f) + (g * 1.7f)) * 30.0f * shake * k * dt;
                        touched = true;
                    }
                }
                else
                {
                    //--- His legs part the blades near his line, while his feet are down among them.
                    float feet = body.Bottom - gy[g];
                    float reachX = half + 18.0f;
                    float depthWeight = 1.0f - (Math.Abs(gDepth[g]) / LegDepth);

                    if (ad < reachX && depthWeight > 0.0f && feet > -46.0f && feet < 16.0f)
                    {
                        float k = 1.0f - (ad / reachX);
                        float lift = MathHelper.Clamp((feet + 46.0f) / 30.0f, 0.0f, 1.0f);
                        float along = MathHelper.Clamp(moved.X / 260.0f, -1.0f, 1.0f);
                        target += depthWeight * lift * ((side * 1.05f * (float)Math.Sqrt(k)) + (along * 0.55f * k));
                        touched = true;
                    }

                    //--- Coming down among them throws them out.
                    if (landed && ad < 80.0f && depthWeight > -0.5f)
                    {
                        spin[g] += side * 10.0f * (1.0f - (ad / 80.0f)) * Math.Max(0.3f, depthWeight);
                        touched = true;
                    }
                }

                target = MathHelper.Clamp(target, -MostBend, MostBend);

                if (fold != null)
                {
                    if (touched)
                    {
                        touchedAt[g] = clock;
                    }

                    //--- Shut fast at a touch, and kept shut a while after the last one before it opens slowly.
                    fold[g] = clock - touchedAt[g] < FoldHold ? Math.Min(1.0f, fold[g] + (dt * 3.5f)) : Math.Max(0.0f, fold[g] - (dt / FoldOpen));
                }

                if (!touched && Math.Abs(angle[g] - target) < 0.004f && Math.Abs(spin[g]) < 0.03f)
                {
                    angle[g] = target;
                    spin[g] = 0.0f;
                    continue;
                }

                spin[g] += ((stiff[g] * (target - angle[g])) - (Damping * spin[g])) * dt;
                angle[g] = MathHelper.Clamp(angle[g] + (spin[g] * dt), -MostBend - 0.2f, MostBend + 0.2f);
            }
        }

        /// <summary>The sprites behind his line, inside the world batch, each a depth of its own from `depth` back toward `floor`.</summary>
        public float DrawBehind(SpriteBatch batch, Rectangle view, float clock, float depth, float floor, float step)
        {
            int n = Visible(behindIndex, view);

            for (int k = 0; k < n; k++)
            {
                int i = behind[visible[k]];

                if (Draw(batch, view, clock, i, depth))
                {
                    depth = Math.Max(floor, depth - step);
                }
            }

            return depth;
        }

        /// <summary>The sprites in front of his line, in a deferred batch, far first.</summary>
        public void DrawFront(SpriteBatch batch, Rectangle view, float clock)
        {
            int n = Visible(infrontIndex, view);

            for (int k = 0; k < n; k++)
            {
                Draw(batch, view, clock, infront[visible[k]], 0.0f);
            }
        }

        private bool Draw(SpriteBatch batch, Rectangle view, float clock, int i, float depth)
        {
            ref Sprite s = ref sprites[i];
            float reach = s.Reach;

            if (s.At.X + reach < view.Left || s.At.X - reach > view.Right || s.At.Y - reach > view.Bottom || s.At.Y + reach < view.Top)
            {
                return false;
            }

            Vector2 at = s.At;
            short cell = s.Cell;
            float turn;

            if (s.Stem == 0)
            {
                turn = Turn(ref s, clock);
            }
            else
            {
                //--- A leaf rides its stem's turn at its anchor, trails the stem's swing a little and flutters on its own.
                ref Sprite stem = ref sprites[s.Stem - 1];
                float st = Turn(ref stem, clock);
                float c = (float)Math.Cos(st), sn = (float)Math.Sin(st);
                Vector2 o = s.Offset * (stem.Size * atlas.Scale);
                at = stem.At + new Vector2((o.X * c) - (o.Y * sn), (o.X * sn) + (o.Y * c));
                float lag = MathHelper.Clamp(-spin[s.Group] * 0.05f, -0.5f, 0.5f);
                turn = st + s.Rest + lag + (wind * 0.07f * (float)Math.Sin((clock * 5.3f) + s.Phase));

                if (fold != null)
                {
                    //--- Folding, the leaflets close (the half and shut cells) and the stalk drops away from the stem.
                    float f = fold[s.Group];
                    cell = f < 0.3f ? s.Cell : f < 0.75f ? s.Cell2 : s.Cell3;
                    turn += (s.Rest >= 0.0f ? 1.0f : -1.0f) * f * 0.9f;
                }
            }

            batch.Draw(atlas.Texture, at, atlas.Cells[cell], s.Shade, turn, atlas.Roots[cell], s.Size * atlas.Scale,
                s.Flip ? SpriteEffects.FlipHorizontally : SpriteEffects.None, depth);
            return true;
        }

        private float Turn(ref Sprite s, float clock)
        {
            return s.Rest + (angle[s.Group] * s.Flex) + (wind * 0.03f * (float)Math.Sin((clock * 4.1f) + s.Phase));
        }
    }
}
