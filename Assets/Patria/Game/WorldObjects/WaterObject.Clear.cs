using System;
using System.Collections.Generic;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Models;

namespace PMGuanabo2x4
{
    /// <summary>Clear water: a surface of springs that bodies push, spray thrown off it, and what Water.fx is told to draw.</summary>
    public partial class WaterObject
    {
        private struct Drop
        {
            public Vector2 At;
            public Vector2 Velocity;
            public float Age;
            public float Life;
            public float Size;
            public bool Mist;
        }

        private struct Puff
        {
            public Vector2 At;
            public float Radius;
            public float Age;
            public float Life;
        }

        /// <summary>True for the clear look, drawn by WaterLook rather than in the world batch.</summary>
        public bool Clear { get; private set; }

        /// <summary>Rain on it, 0 to 1, where there is no chapter to ask: a scene's sea.</summary>
        public float Rain { get; set; }

        /// <summary>Shallow water he walks the bed of, and the share of his pace it leaves him.</summary>
        public bool Wade { get; set; }

        public float WadeKeep { get; private set; }

        /// <summary>Mud water: walked hunched and slow, and a jump hardly lifts him out of it.</summary>
        public bool Mire { get; private set; }

        /// <summary>His pace in mud, of his dry walk: a slog.</summary>
        private const float DefaultMireKeep = 0.32f;

        /// <summary>Where it carries him afloat, or null for water he swims in.</summary>
        public float? DriftTo { get; private set; }

        public float DriftSpeed { get; private set; }

        /// <summary>Under his swimming pace of 90, so he gains on it; a water set at 90 or over cannot be swum.</summary>
        private const float DefaultDriftSpeed = 30.0f;

        private const float DefaultWadeKeep = 0.55f;

        private Vector3 shallow;
        private Vector3 deep;
        private float seeDepth;
        private float clarity;
        private float face;
        private float reflect;
        private float foam;

        //--- A pool with Shore: the ground under each pixel, found once, and where the water meets its banks.
        private bool shore;
        private float[] beds;
        private Vector2 shoreBanks;
        private float shoreScale = 1.0f;

        //--- What it is drawn over: its box, carried out either side to where the bank rises out of it (the ends were square).
        private int drawLeft;
        private int drawRight;

        /// <summary>How far past its box it may be drawn looking for its bank, and how far under its own foot down to the bed.</summary>
        private const int BankReach = 260;
        private const int BedReach = 200;

        /// <summary>How far under his line the water reaches: the drawn ground's top edge is 20 under it.</summary>
        private const float ShoreDip = 18.0f;

        //--- One spring a column: how far the surface stands above its rest, how fast it moves, and how stirred it is.
        private float[] heights;
        private float[] speeds;
        private float[] stir;
        private float[] leftPull;
        private float[] rightPull;
        private float springClock;

        private const float SpringStep = 1.0f / 60.0f;
        private const float Tension = 0.02f;
        private const float Damping = 0.03f;
        private const float Spread = 0.24f;

        private readonly List<Drop> drops = new List<Drop>();
        private readonly List<Puff> puffs = new List<Puff>();
        private readonly Dictionary<object, Rectangle> lastBodies = new Dictionary<object, Rectangle>();
        private readonly List<KeyValuePair<object, Rectangle>> bodies = new List<KeyValuePair<object, Rectangle>>();
        private readonly List<object> gone = new List<object>();
        private readonly Random random = new Random(1105);

        /// <summary>Seconds left of him dripping after he walks out, and of the wake's next small throw.</summary>
        private float dripping;
        private float wake;

        private const int MostDrops = 500;

        /// <summary>Going in slower than this is wading in, not a splash: the wake and the bob answer it instead.</summary>
        private const float SplashSpeed = 150.0f;

        private static readonly Vector3 Papel = new Vector3(0.937f, 0.906f, 0.839f);

        private void BuildClear(WaterObjectModel model)
        {
            Clear = true;
            Vector3 hueShallow, hueDeep;
            float hueSee;

            if (string.Equals(model.Hue, "Mud", StringComparison.OrdinalIgnoreCase))
            {
                (hueShallow, hueDeep, hueSee, clarity) = (new Vector3(0.48f, 0.35f, 0.23f), new Vector3(0.23f, 0.16f, 0.12f), 40.0f, 0.0f);
            }
            else if (string.Equals(model.Hue, "Green", StringComparison.OrdinalIgnoreCase))
            {
                (hueShallow, hueDeep, hueSee, clarity) = (new Vector3(0.50f, 0.80f, 0.52f), new Vector3(0.10f, 0.24f, 0.15f), 190.0f, 1.0f);
            }
            else
            {
                (hueShallow, hueDeep, hueSee, clarity) = (new Vector3(0.36f, 0.78f, 0.80f), new Vector3(0.04f, 0.20f, 0.26f), 230.0f, 1.0f);
            }

            shallow = ParseInk(model.Shallow, hueShallow);
            deep = ParseInk(model.Deep, hueDeep);
            seeDepth = model.SeeDepth > 0.0f ? model.SeeDepth : hueSee;
            face = model.Face > 0.0f ? model.Face : 26.0f;
            reflect = MathHelper.Clamp(model.Reflect ?? 0.6f, 0.0f, 1.0f);
            foam = MathHelper.Clamp(model.Foam ?? 0.6f, 0.0f, 1.0f);
            shore = model.Shore;

            //--- The clear surface moves on its springs; the swell under them is only a breath.
            swell = model.Swell > 0.0f ? model.Swell : 2.0f;

            int columns = (width / Step) + 2;
            heights = new float[columns];
            speeds = new float[columns];
            stir = new float[columns];
            leftPull = new float[columns];
            rightPull = new float[columns];
        }

        /// <summary>The clear surface at x, off the still line: a slow swell and the springs, never rounded.</summary>
        private float ClearCrest(float x)
        {
            float a = (float)Math.Sin((x * 0.009f) - (clock * 1.1f));
            float b = (float)Math.Sin((x * 0.023f) + (clock * 1.7f));
            float f = (x - ColumnBase) / Step;
            int i = (int)Math.Floor(f);
            float t = f - i;
            float spring = MathHelper.Lerp(SpringAt(i), SpringAt(i + 1), t);

            return ((a * 0.6f) + (b * 0.4f)) * swell - spring;
        }

        private float SpringAt(int i)
        {
            return i >= 0 && i < heights.Length ? heights[i] : 0.0f;
        }

        /// <summary>Pushes the surface down (or up, negative) over a span, the most at its middle.</summary>
        public void Disturb(float x, float halfWidth, float push)
        {
            if (!Clear)
            {
                return;
            }

            int from = (int)Math.Floor((x - halfWidth - ColumnBase) / Step);
            int to = (int)Math.Ceiling((x + halfWidth - ColumnBase) / Step);

            for (int i = Math.Max(0, from); i <= Math.Min(heights.Length - 1, to); i++)
            {
                float off = Math.Abs((ColumnBase + (i * Step)) - x) / Math.Max(1.0f, halfWidth);
                float share = Math.Max(0.0f, 1.0f - (off * off));
                speeds[i] -= push * share;
                stir[i] = Math.Min(1.0f, stir[i] + (Math.Abs(push) * share * 0.12f));
            }
        }

        /// <summary>Where the columns were last laid, so a window of sea that moves keeps its ripples on the world.</summary>
        private float columnsFrom = float.NaN;

        /// <summary>World x of the first column.</summary>
        private float ColumnBase { get { return float.IsNaN(columnsFrom) ? position.X : columnsFrom; } }

        private void UpdateClear(float elapsed)
        {
            KeepColumnsOnWorld();

            springClock = Math.Min(springClock + elapsed, SpringStep * 4.0f);

            while (springClock >= SpringStep)
            {
                springClock -= SpringStep;
                StepSprings();
            }

            if (level != null)
            {
                FeelBodies(elapsed);
            }

            RainOn(elapsed);
            UpdateSpray(elapsed);
        }

        /// <summary>Drops landing all over it: each a dimple in the surface and two flecks jumping off.</summary>
        private void RainOn(float elapsed)
        {
            float rain = level != null ? level.RainNow : Rain;

            if (rain <= 0.0f)
            {
                return;
            }

            double landings = width * rain * elapsed * 0.35;

            for (int k = 0; k < (int)landings + (random.NextDouble() < landings % 1.0 ? 1 : 0); k++)
            {
                float x = position.X + (float)(random.NextDouble() * width);
                float surface = SurfaceAt(x);
                Disturb(x, 3.0f, 0.25f);

                for (int i = 0; i < 2; i++)
                {
                    AddDrop(new Vector2(x, surface - 1.0f), new Vector2((float)((random.NextDouble() - 0.5) * 60.0), -(float)(60.0 + (random.NextDouble() * 90.0))), 0.4f, 1.0f, false);
                }
            }
        }

        /// <summary>A volume that moves (the crossing's sea) carries its columns along by whole steps, so a ripple stays where it was made.</summary>
        private void KeepColumnsOnWorld()
        {
            if (float.IsNaN(columnsFrom))
            {
                columnsFrom = position.X;
                return;
            }

            int moved = (int)Math.Round((position.X - columnsFrom) / Step);

            if (moved == 0)
            {
                return;
            }

            columnsFrom += moved * Step;
            float[][] rows = { heights, speeds, stir };

            foreach (float[] row in rows)
            {
                float[] was = (float[])row.Clone();

                for (int i = 0; i < row.Length; i++)
                {
                    int from = i + moved;
                    row[i] = from >= 0 && from < was.Length ? was[from] : 0.0f;
                }
            }
        }

        /// <summary>Each column pulled back to rest and toward its neighbours, so a push runs out both ways and dies.</summary>
        private void StepSprings()
        {
            int n = heights.Length;

            for (int i = 0; i < n; i++)
            {
                speeds[i] += (-Tension * heights[i]) - (Damping * speeds[i]);
                heights[i] += speeds[i];
                stir[i] *= 0.985f;
            }

            for (int pass = 0; pass < 2; pass++)
            {
                for (int i = 0; i < n; i++)
                {
                    leftPull[i] = i > 0 ? Spread * (heights[i] - heights[i - 1]) : 0.0f;
                    rightPull[i] = i < n - 1 ? Spread * (heights[i] - heights[i + 1]) : 0.0f;
                }

                for (int i = 0; i < n; i++)
                {
                    if (i > 0)
                    {
                        speeds[i - 1] += leftPull[i];
                        heights[i - 1] += leftPull[i];
                    }

                    if (i < n - 1)
                    {
                        speeds[i + 1] += rightPull[i];
                        heights[i + 1] += rightPull[i];
                    }
                }
            }
        }

        /// <summary>What went in, came out, or moved through the surface since the last frame, and what it threw up.</summary>
        private void FeelBodies(float elapsed)
        {
            Rectangle reach = CollisionRectangle;
            reach.Inflate(0, 160);
            level.WaterBodies(reach, bodies);

            object him = Player;

            for (int i = 0; i < bodies.Count; i++)
            {
                object key = bodies[i].Key;
                Rectangle now = bodies[i].Value;

                if (lastBodies.TryGetValue(key, out Rectangle before) && elapsed > 0.0f)
                {
                    float x = now.Center.X;
                    float surface = SurfaceAt(x);
                    float fall = (now.Bottom - before.Bottom) / elapsed;
                    float across = (now.Center.X - before.Center.X) / elapsed;

                    if (x >= reach.Left && x < reach.Right)
                    {
                        if (before.Bottom <= surface + 2.0f && now.Bottom > surface + 2.0f && fall > SplashSpeed)
                        {
                            Splash(x, now.Width, fall, key == him);
                        }
                        else if (before.Bottom > surface && now.Bottom <= surface && key == him)
                        {
                            dripping = 1.2f;
                        }
                        else if (now.Top < surface && now.Bottom > surface)
                        {
                            Through(now, across, fall, elapsed, key == him, key is PushableObject { InWater: true });
                        }
                    }
                }

                lastBodies[key] = now;
            }

            //--- Forget what has left the reach, so coming back in is an entry again.
            gone.Clear();

            foreach (object key in lastBodies.Keys)
            {
                bool still = false;

                for (int i = 0; i < bodies.Count && !still; i++)
                {
                    still = ReferenceEquals(bodies[i].Key, key);
                }

                if (!still)
                {
                    gone.Add(key);
                }
            }

            for (int i = 0; i < gone.Count; i++)
            {
                lastBodies.Remove(gone[i]);
            }

            //--- Walked out wet: drops fall off him for a moment.
            if (dripping > 0.0f && Player != null)
            {
                dripping -= elapsed;
                Rectangle body = Player.CollisionRectangle;

                if (random.NextDouble() < elapsed * 14.0)
                {
                    AddDrop(new Vector2(body.Left + (float)(random.NextDouble() * body.Width), body.Bottom - (float)(random.NextDouble() * body.Height * 0.5f)),
                        new Vector2(0.0f, 30.0f), 1.6f, 2.0f, false);
                }
            }
        }

        /// <summary>Something going in fast: the surface pushed down, a crown of spray, white water, a little mist.</summary>
        /// <summary>A splash with no body behind it: a fish leaping out or falling back.</summary>
        public void SplashAt(float x, int width, float speed)
        {
            if (Clear)
            {
                Splash(x, width, speed, false, true);
            }
        }

        private void Splash(float x, int bodyWidth, float speed, bool isHim, bool quiet = false)
        {
            float s = MathHelper.Clamp(speed / 600.0f, 0.2f, 1.6f);
            float surface = SurfaceAt(x);
            float half = Math.Max(8.0f, bodyWidth * 0.5f);

            Disturb(x, half + 10.0f, 2.6f * s);

            int count = 10 + (int)(34 * s);

            for (int i = 0; i < count; i++)
            {
                float side = (float)((random.NextDouble() * 2.0) - 1.0);
                Vector2 at = new Vector2(x + (side * half), surface - 1.0f);
                Vector2 velocity = new Vector2((side * 120.0f * s) + (float)((random.NextDouble() - 0.5) * 90.0),
                    -(float)(220.0 + (random.NextDouble() * 460.0)) * s);
                AddDrop(at, velocity, 1.2f, 1.5f + (float)(random.NextDouble() * 2.0), false);
            }

            int whites = 3 + (int)(3 * s);

            for (int i = 0; i < whites; i++)
            {
                float side = (float)((random.NextDouble() * 2.0) - 1.0);
                puffs.Add(new Puff
                {
                    At = new Vector2(x + (side * half * 1.2f), surface + 2.0f),
                    Radius = (12.0f + (float)(random.NextDouble() * 16.0)) * (0.6f + (s * 0.5f)),
                    Life = 0.5f + (float)(random.NextDouble() * 0.4f),
                });
            }

            for (int i = 0; i < (int)(4 * s); i++)
            {
                AddDrop(new Vector2(x + (float)((random.NextDouble() - 0.5) * half * 2.0), surface - 4.0f),
                    new Vector2((float)((random.NextDouble() - 0.5) * 30.0), -(float)(20.0 + (random.NextDouble() * 25.0))), 1.6f, 14.0f, true);
            }

            if (Game2x4.Trace != null && !quiet)
            {
                Game2x4.Trace.WriteLine("    " + (isHim ? "player" : "a body") + " splashed into the water at " + ((int)x) + ", " + ((int)speed) + "px/s");
            }
        }

        /// <summary>A body standing or floating in the surface: a wave pushed ahead of it, a small wake, a bob.</summary>
        private void Through(Rectangle body, float across, float fall, float elapsed, bool isHim, bool sinking = false)
        {
            float ahead = across > 0.0f ? body.Right : body.Left;

            if (Math.Abs(across) > 20.0f)
            {
                //--- A sinking body rides the surface, so its push is small: full, four going in at once heaved the whole sea.
                Disturb(ahead, 10.0f, -Math.Min(Math.Abs(across), 300.0f) * 0.0045f * elapsed * 60.0f * (sinking ? 0.3f : 1.0f));
                wake += elapsed * Math.Abs(across) / 90.0f;

                if (wake >= 1.0f)
                {
                    wake = 0.0f;
                    float surface = SurfaceAt(ahead);

                    for (int i = 0; i < 4; i++)
                    {
                        AddDrop(new Vector2(ahead + (float)((random.NextDouble() - 0.5) * 10.0), surface - 1.0f),
                            new Vector2(Math.Sign(across) * (float)(40.0 + (random.NextDouble() * 70.0)), -(float)(90.0 + (random.NextDouble() * 120.0))),
                            0.9f, 1.5f + (float)random.NextDouble(), false);
                    }

                    puffs.Add(new Puff { At = new Vector2(ahead, surface + 2.0f), Radius = 9.0f + (float)(random.NextDouble() * 6.0), Life = 0.45f });
                }
            }

            //--- Not for a sinking body: it moves with the surface, and pushing it back with that motion fed on itself.
            if (Math.Abs(fall) > 15.0f && !sinking)
            {
                Disturb(body.Center.X, body.Width * 0.5f, MathHelper.Clamp(fall * 0.0025f, -0.6f, 0.6f) * elapsed * 60.0f);
            }
        }

        /// <summary>A fall pouring in over that span: the surface pounded, stirred white, spray and white water thrown up.</summary>
        public void Churn(float left, float right, float elapsed)
        {
            if (!Clear)
            {
                return;
            }

            for (int k = 0; k < 3; k++)
            {
                Disturb(left + (float)(random.NextDouble() * (right - left)), 10.0f, (float)random.NextDouble() * 0.9f * elapsed * 60.0f);
            }

            int from = Math.Max(0, (int)((left - 24.0f - ColumnBase) / Step));
            int to = Math.Min(stir.Length - 1, (int)((right + 24.0f - ColumnBase) / Step));

            for (int i = from; i <= to; i++)
            {
                stir[i] = Math.Max(stir[i], 0.85f);
            }

            float x = left + (float)(random.NextDouble() * (right - left));
            float surface = SurfaceAt(x);

            if (random.NextDouble() < elapsed * 40.0)
            {
                AddDrop(new Vector2(x, surface - 2.0f), new Vector2((float)((random.NextDouble() - 0.5) * 320.0), -(float)(150.0 + (random.NextDouble() * 260.0))),
                    0.9f, 1.5f + (float)(random.NextDouble() * 1.5), false);
            }

            if (random.NextDouble() < elapsed * 9.0)
            {
                puffs.Add(new Puff { At = new Vector2(x, surface + 2.0f), Radius = 14.0f + (float)(random.NextDouble() * 12.0), Life = 0.6f });
            }
        }

        private void AddDrop(Vector2 at, Vector2 velocity, float life, float size, bool mist)
        {
            if (drops.Count >= MostDrops)
            {
                return;
            }

            drops.Add(new Drop { At = at, Velocity = velocity, Life = life, Size = size, Mist = mist });
        }

        /// <summary>Spray falls and lands back on the moving surface with a small push; mist and white water fade.</summary>
        private void UpdateSpray(float elapsed)
        {
            for (int i = drops.Count - 1; i >= 0; i--)
            {
                Drop drop = drops[i];
                drop.Age += elapsed;

                if (drop.Mist)
                {
                    drop.Velocity *= (float)Math.Pow(0.6, elapsed);
                }
                else
                {
                    drop.Velocity.Y += 1500.0f * elapsed;
                }

                drop.At += drop.Velocity * elapsed;

                bool overWater = drop.At.X >= position.X && drop.At.X < position.X + width;
                bool landed = !drop.Mist && drop.Velocity.Y > 0.0f && overWater && drop.At.Y >= SurfaceAt(drop.At.X);

                if (landed)
                {
                    Disturb(drop.At.X, 4.0f, 0.12f * drop.Size);
                }

                if (landed || drop.Age >= drop.Life)
                {
                    drops.RemoveAt(i);
                    continue;
                }

                drops[i] = drop;
            }

            for (int i = puffs.Count - 1; i >= 0; i--)
            {
                Puff puff = puffs[i];
                puff.Age += elapsed;

                if (puff.Age >= puff.Life)
                {
                    puffs.RemoveAt(i);
                    continue;
                }

                puffs[i] = puff;
            }
        }

        /// <summary>True when any of it is on the frame, given what the world's transform adds.</summary>
        public bool OnFrame(Vector2 offset, Rectangle screen, float zoom = 1.0f)
        {
            if (Hidden)
            {
                return false;
            }

            Rectangle box = DrawnBox;

            //--- Drawn back, its box on the frame is scaled about the world's origin, then moved.
            if (zoom < 1.0f)
            {
                Rectangle seen = new Rectangle((int)Math.Floor((box.Left * zoom) + offset.X), (int)Math.Floor(((box.Top - 40) * zoom) + offset.Y),
                    (int)Math.Ceiling(box.Width * zoom) + 1, (int)Math.Ceiling((box.Height + 40) * zoom) + 1);
                return seen.Intersects(screen);
            }

            box.Offset((int)offset.X, (int)offset.Y - 40);
            box.Height += 40;
            return box.Intersects(screen);
        }

        public void SetParameters(WaterLook look)
        {
            look.Set("Time", clock);
            look.Set("Shallow", shallow);
            look.Set("Deep", deep);
            look.Set("FoamInk", Papel);
            look.Set("SeeDepth", seeDepth);
            look.Set("Clarity", clarity);
            look.Set("Face", face);
            look.Set("Reflect", reflect);
            look.Set("FoamAmount", foam);
            look.Set("Current", current);
            look.Set("ShoreScale", shoreScale);
            look.Set("Banks", beds != null ? shoreBanks : new Vector2(position.X, position.X + width));
        }

        /// <summary>Its box, or with Shore the span it is drawn over out to its banks.</summary>
        private Rectangle DrawnBox
        {
            get
            {
                Rectangle box = CollisionRectangle;
                if (beds == null)
                {
                    return box;
                }

                return new Rectangle(drawLeft, box.Top, drawRight - drawLeft, box.Height + BedReach);
            }
        }

        /// <summary>How fast the water thins toward its end on a bank flat past BankReach, down per pixel along.</summary>
        private const float FlatThinning = 0.12f;

        /// <summary>
        /// The ground under each pixel of it, and the first and last pixels the water stands in, so the foam lies along the real banks.
        /// Past either end of its box it is carried on while the ground stays under its surface, never over a drop or into other water,
        /// so it ends where its bank rises out of it and not on a square cut.
        /// </summary>
        private void FindShore()
        {
            float surface = position.Y;
            int box0 = (int)position.X;
            int box1 = box0 + width;
            float lowest = surface + depth + BedReach;
            Func<int, float> bedAt = x => level.TerrainBelow(x + 0.5f, surface - 400.0f) + ShoreDip;

            //--- Out to where the bank rises out of it, and never over a crest: a rim lower than the dip let it run on down the far side.
            (int, float) Carry(int from, int step)
            {
                int x = from;
                float crest = float.MaxValue;
                while (Math.Abs(x - from) < BankReach)
                {
                    int at = step < 0 ? x - 1 : x;
                    float bed = bedAt(at);
                    if (bed <= surface + 2.0f || bed > lowest || level.OtherWaterAt(at, surface + 4.0f, this))
                    {
                        return (x, 0.0f);
                    }

                    if (crest < surface + ShoreDip && bed > crest + 3.0f)
                    {
                        return (x, 1.0f);
                    }

                    crest = Math.Min(crest, bed);
                    x += step;
                }

                //--- A bank so flat it never rises out: it thins away over it, not stopping upright.
                return (x, FlatThinning);
            }

            (int l, float westThins) = Carry(box0, -1);
            (int r, float eastThins) = Carry(box1, 1);

            drawLeft = l;
            drawRight = r;
            beds = new float[r - l];
            float left = float.MaxValue, right = float.MinValue;

            for (int i = 0; i < beds.Length; i++)
            {
                float x = l + i + 0.5f;
                beds[i] = bedAt(l + i);
                //--- Ended on a crest or a flat, it thins out to nothing rather than stopping in a wall.
                float thin = Math.Min(westThins > 0.0f ? i * westThins : float.MaxValue, eastThins > 0.0f ? (beds.Length - 1 - i) * eastThins : float.MaxValue);
                beds[i] = Math.Min(beds[i], surface + 2.0f + thin);

                if (beds[i] > surface + 2.0f)
                {
                    left = Math.Min(left, x - 0.5f);
                    right = Math.Max(right, x + 0.5f);
                }
            }

            float thickest = 0.0f;
            foreach (float bed in beds)
            {
                thickest = Math.Max(thickest, bed - surface);
            }

            shoreScale = MathHelper.Clamp((thickest - 6.0f) / 62.0f, 0.15f, 1.0f);
            shoreBanks = left < right ? new Vector2(left, right) : new Vector2(position.X, position.X + width);
        }

        /// <summary>How far down the water reaches at world x: its bed with Shore (past its own foot by up to BedReach), its own lower edge without.</summary>
        private int BottomAt(int x, int boxBottom)
        {
            if (beds == null)
            {
                return boxBottom;
            }

            int i = x - drawLeft;
            if (i < 0 || i >= beds.Length)
            {
                return int.MinValue;
            }

            return (int)Math.Round(Math.Min(beds[i], boxBottom + BedReach));
        }

        /// <summary>How thick the water stands over its bed at world x, for the shader's shoreline: 0 to ShoreDeep as a byte, full without Shore.</summary>
        private byte ThicknessAt(int x)
        {
            if (beds == null)
            {
                return 255;
            }

            int i = Math.Clamp(x - drawLeft, 0, beds.Length - 1);
            return (byte)(MathHelper.Clamp((beds[i] - position.Y) / ShoreDeep, 0.0f, 1.0f) * 255.0f);
        }

        /// <summary>Water this thick is past its shore; Water.fx's ShoreDeep.</summary>
        private const float ShoreDeep = 64.0f;

        /// <summary>
        /// One strip a column, from its own surface down, each sampling the frame copy where it lies.
        /// The colour carries the column's screen surface and how stirred it is, for the shader.
        /// </summary>
        public void DrawColumns(SpriteBatch spriteBatch, Texture2D frame, Vector2 offset, Rectangle screen, float zoom = 1.0f)
        {
            if (zoom < 1.0f)
            {
                DrawColumnsDrawnBack(spriteBatch, frame, offset, screen, zoom);
                return;
            }

            if (shore && beds == null && level != null)
            {
                FindShore();
            }

            Rectangle box = CollisionRectangle;
            Rectangle span = DrawnBox;
            int from = Math.Max(span.Left, (int)-offset.X - Margin);
            int to = Math.Min(span.Right, (int)-offset.X + screen.Width + Margin);
            from -= ((from - span.Left) % Step + Step) % Step;

            for (int x = from; x < to; x += Step)
            {
                int w = Math.Min(Step, span.Right - x);
                int top = (int)Math.Round(position.Y + ClearCrest(x + (w * 0.5f)));
                int column = (int)Math.Floor((x + (w * 0.5f) - ColumnBase) / Step);
                int bottom = box.Bottom;

                if (beds != null)
                {
                    bottom = int.MinValue;

                    for (int px = x; px < x + w; px++)
                    {
                        bottom = Math.Max(bottom, BottomAt(px, box.Bottom));
                    }
                }

                int height = bottom - top;

                if (height <= 0 || w <= 0)
                {
                    continue;
                }

                int screenX = x + (int)offset.X;
                int screenTop = top + (int)offset.Y;

                if (screenTop >= screen.Bottom || screenTop + height <= 0)
                {
                    continue;
                }

                int encoded = MathHelper.Clamp(screenTop + 1024, 0, 65535);
                byte stirred = (byte)(MathHelper.Clamp(column >= 0 && column < stir.Length ? stir[column] : 0.0f, 0.0f, 1.0f) * 255.0f);
                Color carried = new Color((byte)(encoded >> 8), (byte)(encoded & 0xFF), stirred, (byte)255);

                if (beds == null)
                {
                    spriteBatch.Draw(frame, new Rectangle(x, top, w, height), new Rectangle(screenX, screenTop, w, height), carried);
                    continue;
                }

                //--- With Shore, pixel strips down to the bed, so the water meets a sloping bank smoothly.
                for (int px = x; px < x + w; px++)
                {
                    int h = BottomAt(px, box.Bottom) - top;

                    if (h > 0)
                    {
                        carried.A = ThicknessAt(px);
                        spriteBatch.Draw(frame, new Rectangle(px, top, 1, h), new Rectangle(px + (int)offset.X, screenTop, 1, h), carried);
                    }
                }
            }
        }

        /// <summary>As DrawColumns with the camera drawn back: each strip is cut on whole frame pixels and laid back at the world size that covers exactly them.</summary>
        private void DrawColumnsDrawnBack(SpriteBatch spriteBatch, Texture2D frame, Vector2 offset, Rectangle screen, float zoom)
        {
            if (shore && beds == null && level != null)
            {
                FindShore();
            }

            Rectangle box = CollisionRectangle;
            Rectangle span = DrawnBox;
            int from = Math.Max(span.Left, (int)Math.Floor(-offset.X / zoom) - Margin);
            int to = Math.Min(span.Right, (int)Math.Ceiling((screen.Width - offset.X) / zoom) + Margin);
            from -= ((from - span.Left) % Step + Step) % Step;
            Vector2 back = new Vector2(1.0f / zoom, 1.0f / zoom);

            for (int x = from; x < to; x += Step)
            {
                int w = Math.Min(Step, span.Right - x);
                int top = (int)Math.Round(position.Y + ClearCrest(x + (w * 0.5f)));
                int column = (int)Math.Floor((x + (w * 0.5f) - ColumnBase) / Step);
                int left = (int)Math.Round((x * zoom) + offset.X);
                int right = (int)Math.Round(((x + w) * zoom) + offset.X);
                int screenTop = (int)Math.Round((top * zoom) + offset.Y);

                if (w <= 0 || right <= left || screenTop >= screen.Bottom)
                {
                    continue;
                }

                int encoded = MathHelper.Clamp(screenTop + 1024, 0, 65535);
                byte stirred = (byte)(MathHelper.Clamp(column >= 0 && column < stir.Length ? stir[column] : 0.0f, 0.0f, 1.0f) * 255.0f);
                Color carried = new Color((byte)(encoded >> 8), (byte)(encoded & 0xFF), stirred, (byte)255);
                float worldTop = (screenTop - offset.Y) / zoom;

                for (int sx = left; sx < right; sx++)
                {
                    //--- One frame pixel wide, down to the bed under its middle, or the box's foot without Shore.
                    int bottom = beds == null ? box.Bottom : BottomAt((int)Math.Floor(((sx + 0.5f) - offset.X) / zoom), box.Bottom);
                    int screenBottom = (int)Math.Round((bottom * zoom) + offset.Y);

                    if (screenBottom > screenTop && screenBottom > 0)
                    {
                        carried.A = ThicknessAt((int)Math.Floor(((sx + 0.5f) - offset.X) / zoom));
                        spriteBatch.Draw(frame, new Vector2((sx - offset.X) / zoom, worldTop), new Rectangle(sx, screenTop, 1, screenBottom - screenTop), carried, 0.0f, Vector2.Zero, back, SpriteEffects.None, 0.0f);
                    }
                }
            }
        }

        /// <summary>Spray in papel, white water as soft wide puffs on the surface, mist as faint blooms.</summary>
        public void DrawSpray(SpriteBatch spriteBatch, Texture2D dot)
        {
            Color ink = new Color(Papel);

            for (int i = 0; i < puffs.Count; i++)
            {
                Puff puff = puffs[i];
                float t = puff.Age / puff.Life;
                float r = puff.Radius * (0.7f + (t * 0.6f));
                float alpha = (1.0f - t) * (1.0f - t) * 0.85f;
                spriteBatch.Draw(dot, new Rectangle((int)(puff.At.X - r), (int)(puff.At.Y - (r * 0.45f)), (int)(r * 2.0f), (int)(r * 0.9f)), ink * alpha);
            }

            for (int i = 0; i < drops.Count; i++)
            {
                Drop drop = drops[i];
                float t = drop.Age / drop.Life;

                if (drop.Mist)
                {
                    float r = drop.Size * (1.0f + t);
                    spriteBatch.Draw(dot, new Rectangle((int)(drop.At.X - r), (int)(drop.At.Y - r), (int)(r * 2.0f), (int)(r * 2.0f)), ink * (0.22f * (1.0f - t)));
                    continue;
                }

                //--- Drawn a little along its own fall, so a drop reads as moving.
                float stretch = Math.Min(3.0f, 1.0f + (drop.Velocity.Length() / 400.0f));
                float size = drop.Size * 2.2f;
                spriteBatch.Draw(dot, new Rectangle((int)(drop.At.X - (size * 0.5f)), (int)(drop.At.Y - (size * stretch * 0.5f)), (int)Math.Max(2.0f, size), (int)Math.Max(2.0f, size * stretch)),
                    ink * (0.95f * (1.0f - (t * t))));
            }
        }

        /// <summary>Reads "#RRGGBB" as 0..1 channels, or keeps the fallback.</summary>
        private static Vector3 ParseInk(string hex, Vector3 fallback)
        {
            if (string.IsNullOrWhiteSpace(hex))
            {
                return fallback;
            }

            string digits = hex.TrimStart('#');

            if (digits.Length != 6 || !int.TryParse(digits, System.Globalization.NumberStyles.HexNumber, System.Globalization.CultureInfo.InvariantCulture, out int value))
            {
                return fallback;
            }

            return new Vector3(((value >> 16) & 0xFF) / 255.0f, ((value >> 8) & 0xFF) / 255.0f, (value & 0xFF) / 255.0f);
        }
    }
}
