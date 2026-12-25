using System;
using System.Collections.Generic;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Models;
using PMGuanabo2x4.Services.Combat;
using PMGuanabo2x4.Sprites;

namespace PMGuanabo2x4.Creatures
{
    /// <summary>A loma shedding stones (L6, Fabio 2026-12-06): now and then grit trickles and a rock drops ahead of him and bursts in dust, boulders come rolling down off the Peaks, and the wind lifts packets of dust off the ground. Between MinX and MaxX.</summary>
    public sealed class Rockfall : Creature, IPrerendered, IDisposable
    {
        private sealed class Stone
        {
            public Vector2 At;
            public Vector2 Velocity;
            public float Angle, Spin, Radius, Scale, Age, Still;
            public Texture2D Picture;
            public bool Rolling, Boulder, Grit;
            public int Bounces;

            /// <summary>Its picture lit in relief as it tumbles, the light staying at the upper left; null for grit and off the view.</summary>
            public ReliefPicture Lit;
        }

        /// <summary>Lit reliefs not in use, by picture, so a stone that comes down takes one that has gone rather than building its own.</summary>
        private readonly Dictionary<Texture2D, Stack<ReliefPicture>> idle = new Dictionary<Texture2D, Stack<ReliefPicture>>();
        private readonly Dictionary<Texture2D, Texture2D> albedos = new Dictionary<Texture2D, Texture2D>();

        private const float Gravity = 1500.0f;

        /// <summary>How long grit trickles at a spot before the rock comes down there: the warning.</summary>
        private const float Warning = 0.9f;

        /// <summary>The slope's pull on a rolling stone, and the ground's drag on it, px/s².</summary>
        private const float Pull = 900.0f, Drag = 70.0f;

        /// <summary>A rock this fast or more hurts him; slower it only knocks against his feet.</summary>
        private const float Hurts = 140.0f;

        private const int MostStones = 14, MostGrit = 60;

        private readonly List<Stone> stones = new List<Stone>();
        private readonly Texture2D[] rocks;
        private readonly Texture2D boulder;
        private readonly Texture2D pebble;
        private readonly Random rnd;
        private readonly float[] peakClocks;
        private float nextFall;
        private float nextGrit;
        private float nextGust;
        private float warnAt = float.NaN;
        private float warnClock;

        /// <summary>The way he last walked, read from his x: the road runs east.</summary>
        private int heading = 1;
        private float lastX = float.NaN;

        public Rockfall(Level level, CreatureModel model)
            : base(level, model)
        {
            string[] names = { "BP1433ROCKFALLA", "BP1434ROCKFALLB", "BP1435ROCKFALLC" };
            rocks = new[] { Load(names[0]), Load(names[1]), Load(names[2]) };
            boulder = Load("BP1436BOULDERROLL");
            for (int i = 0; i < rocks.Length && (model.Relief ?? true); i++)
            {
                albedos[rocks[i]] = ReliefPicture.Albedo(level.Content, names[i], rocks[i]);
            }

            if (model.Relief ?? true)
            {
                albedos[boulder] = ReliefPicture.Albedo(level.Content, "BP1436BOULDERROLL", boulder);
            }
            pebble = Load("BP005PEBBLE");
            rnd = new Random(Services.StableHash.Of(Id));
            peakClocks = new float[model.Peaks?.Length ?? 0];
            for (int i = 0; i < peakClocks.Length; i++)
            {
                peakClocks[i] = Range(2.0f, 6.0f);
            }
            nextFall = Range(2.0f, Interval);
        }

        /// <summary>The mean wait between falling rocks.</summary>
        private float Interval { get { return model.Pace > 0.0f ? model.Pace : 6.0f; } }

        private float Range(float a, float b) { return a + ((float)rnd.NextDouble() * (b - a)); }

        public override bool Present { get { return true; } }

        public override Rectangle Body { get { return Rectangle.Empty; } }

        public override Rectangle Bounds
        {
            get { return new Rectangle((int)model.MinX - 400, -4000, (int)(model.MaxX - model.MinX) + 800, 8000); }
        }

        public override KickResult Kicked(int fromSide) { return KickResult.Missed; }

        private float Ground(float x, float fromY)
        {
            return level.TerrainBelow(x, fromY);
        }

        public override void Update(float elapsed, UserControlledSprite player)
        {
            if (player == null)
            {
                return;
            }

            Rectangle him = player.CollisionRectangle;
            float hx = him.Center.X;
            if (!float.IsNaN(lastX) && Math.Abs(hx - lastX) > 0.5f)
            {
                heading = hx > lastX ? 1 : -1;
            }
            lastX = hx;
            bool inSpan = hx > model.MinX && hx < model.MaxX;
            Rectangle view = level.ViewWorld;

            if (inSpan)
            {
                Fall(elapsed, player, view);
                Peaks(elapsed, hx, view);
                Trickle(elapsed, view);
                Gusts(elapsed, view);
            }

            for (int i = stones.Count - 1; i >= 0; i--)
            {
                Stone s = stones[i];
                if (Move(s, elapsed) || Math.Abs(s.At.X - hx) > 2400.0f)
                {
                    Drop(i);
                    continue;
                }

                if (!s.Grit && Hit(s, him) && !player.IsDead() && !player.IsInvulnerable && s.Velocity.Length() > Hurts)
                {
                    int side = s.Velocity.X >= 0.0f ? 1 : -1;
                    Trace((s.Boulder ? "boulder" : "rock") + " strikes him at " + (int)s.At.X + "," + (int)s.At.Y);
                    player.TakeHit(new DamageInfo { Amount = s.Boulder ? model.Damage : Math.Max(1, model.Damage / 2), Direction = new Vector2(side, -0.5f),
                        Knockback = s.Boulder ? 380.0f : 240.0f, KnockUp = 220.0f, HitStopFrames = 3 });

                    if (!s.Boulder)
                    {
                        Break(s);
                        Drop(i);
                    }
                }
            }
        }

        /// <summary>A rock now and then, ahead of him or about him, under grit trickling for a moment first.</summary>
        private void Fall(float elapsed, UserControlledSprite player, Rectangle view)
        {
            if (!float.IsNaN(warnAt))
            {
                warnClock += elapsed;
                if (rnd.NextDouble() < elapsed * 18.0)
                {
                    AddGrit(new Vector2(warnAt + Range(-24.0f, 24.0f), view.Top - 10.0f), new Vector2(Range(-20.0f, 20.0f), Range(60.0f, 160.0f)));
                }

                if (warnClock >= Warning)
                {
                    int k = rnd.Next(rocks.Length);
                    Add(new Stone { At = new Vector2(warnAt, view.Top - 70.0f), Velocity = new Vector2(Range(-40.0f, 40.0f), Range(80.0f, 200.0f)), Picture = rocks[k],
                        Radius = rocks[k].Width * 0.42f, Scale = 1.0f, Spin = Range(-4.0f, 4.0f) });
                    Trace("a rock falls at " + (int)warnAt);
                    warnAt = float.NaN;
                }

                return;
            }

            nextFall -= elapsed;
            if (nextFall > 0.0f)
            {
                return;
            }

            nextFall = Range(Interval * 0.5f, Interval * 1.5f);
            //--- Mostly ahead of him where he is going, never straight onto his head.
            int ahead = heading;
            float x = player.CollisionRectangle.Center.X + (ahead * Range(170.0f, 620.0f) * (rnd.NextDouble() < 0.75 ? 1 : -1));
            if (x > model.MinX && x < model.MaxX && Ground(x, view.Top) < float.MaxValue)
            {
                warnAt = x;
                warnClock = 0.0f;
            }
        }

        /// <summary>Each peak lets a boulder go now and then while he is on its slopes, only while its top is out of view, so the boulder
        /// rolls into the frame already turning and never appears from nothing (Fabio, 2026-12-06).</summary>
        private void Peaks(float elapsed, float hx, Rectangle view)
        {
            if (model.Peaks == null)
            {
                return;
            }

            for (int i = 0; i < model.Peaks.Length; i++)
            {
                float px = model.Peaks[i];
                if (Math.Abs(px - hx) > 1500.0f || Math.Abs(px - hx) < 120.0f)
                {
                    continue;
                }

                peakClocks[i] -= elapsed;
                if (peakClocks[i] > 0.0f)
                {
                    continue;
                }

                int toward = hx < px ? -1 : 1;
                float r = boulder.Width * 0.46f;
                Vector2 at = new Vector2(px + (toward * 30.0f), Ground(px + (toward * 30.0f), -4000.0f) - r);
                Rectangle seen = view;
                seen.Inflate((int)(r * 2.0f), (int)(r * 2.0f));
                if (seen.Contains(at.ToPoint()))
                {
                    //--- Its top is in view: wait until it is not.
                    peakClocks[i] = 1.0f;
                    continue;
                }

                peakClocks[i] = Range(9.0f, 16.0f);
                Add(new Stone { At = at, Velocity = new Vector2(toward * 140.0f, 0.0f), Picture = boulder, Radius = r, Scale = 1.0f, Rolling = true, Boulder = true,
                    Angle = Range(0.0f, MathHelper.TwoPi) });
                Trace("a boulder rolls off the peak at " + (int)px + (toward < 0 ? " west" : " east"));
            }
        }

        /// <summary>Grit coming down the slopes in view, a few stones at a time.</summary>
        private void Trickle(float elapsed, Rectangle view)
        {
            nextGrit -= elapsed;
            if (nextGrit > 0.0f)
            {
                return;
            }

            nextGrit = Range(0.4f, 1.4f);
            float x = Range(view.Left, view.Right);
            float g = Ground(x, view.Top);
            if (g >= float.MaxValue || g > view.Bottom)
            {
                return;
            }

            float slope = Ground(x + 10.0f, g - 60.0f) - Ground(x - 10.0f, g - 60.0f);
            if (Math.Abs(slope) < 3.0f)
            {
                return;
            }

            for (int i = rnd.Next(2, 5); i > 0; i--)
            {
                AddGrit(new Vector2(x + Range(-12.0f, 12.0f), g - 6.0f), new Vector2(Math.Sign(slope) * Range(30.0f, 90.0f), Range(-60.0f, 0.0f)));
            }
        }

        /// <summary>The wind lifting packets of dust off the ground in view.</summary>
        private void Gusts(float elapsed, Rectangle view)
        {
            nextGust -= elapsed;
            if (nextGust > 0.0f)
            {
                return;
            }

            nextGust = Range(0.8f, 2.2f);
            float x = Range(view.Left, view.Right);
            float g = Ground(x, view.Top);
            if (g < float.MaxValue && g < view.Bottom)
            {
                level.Blow(new Vector2(x, g), Range(70.0f, 150.0f));
            }
        }

        private void Add(Stone s)
        {
            if (stones.Count < MostStones + MostGrit)
            {
                stones.Add(s);
            }
        }

        private void AddGrit(Vector2 at, Vector2 velocity)
        {
            int grit = 0;
            foreach (Stone s in stones)
            {
                grit += s.Grit ? 1 : 0;
            }

            if (grit < MostGrit)
            {
                stones.Add(new Stone { At = at, Velocity = velocity, Picture = pebble, Scale = Range(0.35f, 0.75f), Radius = 4.0f, Grit = true, Spin = Range(-8.0f, 8.0f) });
            }
        }

        /// <summary>A rock flown to pieces where it struck: its dust, and grit thrown out of it.</summary>
        private void Break(Stone s)
        {
            level.Puff(new Rectangle((int)(s.At.X - s.Radius), (int)(s.At.Y - s.Radius), (int)(s.Radius * 2), (int)(s.Radius * 2)));
            for (int i = 0; i < 6; i++)
            {
                AddGrit(s.At, new Vector2(Range(-160.0f, 160.0f), Range(-260.0f, -80.0f)));
            }
        }

        /// <summary>True when the stone is done with: broken, settled, or gone out of the world.</summary>
        private bool Move(Stone s, float elapsed)
        {
            s.Age += elapsed;
            if (s.Age > (s.Grit ? 3.0f : 18.0f))
            {
                if (!s.Grit)
                {
                    Break(s);
                }
                return true;
            }

            if (s.Rolling)
            {
                return Roll(s, elapsed);
            }

            s.Velocity.Y += Gravity * elapsed;
            s.At += s.Velocity * elapsed;
            s.Angle += s.Spin * elapsed;
            float g = Ground(s.At.X, s.At.Y - s.Radius - 30.0f);

            if (g >= float.MaxValue)
            {
                return s.At.Y > 3000.0f;
            }

            if (s.At.Y + s.Radius < g)
            {
                return false;
            }

            s.At.Y = g - s.Radius;
            float fall = s.Velocity.Y;
            s.Bounces++;

            if (s.Grit)
            {
                //--- Grit skips once or twice and lies still.
                s.Velocity = new Vector2(s.Velocity.X * 0.5f, -fall * 0.3f);
                return s.Bounces > 2;
            }

            Rectangle box = new Rectangle((int)(s.At.X - s.Radius), (int)(s.At.Y - s.Radius), (int)(s.Radius * 2), (int)(s.Radius * 2));
            level.Thud(box, fall * fall / (2.0f * Gravity));

            //--- The small ones burst at the first blow; the bigger bounce once, then roll off down the slope.
            if (s.Picture == rocks[2] || (s.Bounces > 1 && fall > 500.0f))
            {
                Break(s);
                return true;
            }

            if (fall < 260.0f || s.Bounces > 2)
            {
                s.Rolling = true;
                s.Velocity.Y = 0.0f;
            }
            else
            {
                s.Velocity = new Vector2(s.Velocity.X + (Slope(s.At.X, g) * 120.0f), -fall * 0.35f);
            }

            return false;
        }

        private float Slope(float x, float g)
        {
            return (Ground(x + 8.0f, g - 80.0f) - Ground(x - 8.0f, g - 80.0f)) / 16.0f;
        }

        /// <summary>A stone rolling on the line: the slope pulls it down, drag slows it, a drop off an edge sends it falling, and still too long it crumbles.</summary>
        private bool Roll(Stone s, float elapsed)
        {
            float here = Ground(s.At.X, s.At.Y - s.Radius - 30.0f);
            if (here >= float.MaxValue)
            {
                s.Rolling = false;
                return false;
            }

            float slope = Slope(s.At.X, here);
            float along = slope / (float)Math.Sqrt(1.0f + (slope * slope));
            s.Velocity.X += Pull * along * elapsed;
            s.Velocity.X -= Math.Sign(s.Velocity.X) * Math.Min(Math.Abs(s.Velocity.X), Drag * elapsed);
            s.Velocity.X = MathHelper.Clamp(s.Velocity.X, -620.0f, 620.0f);
            s.At.X += s.Velocity.X * elapsed;
            s.Angle += s.Velocity.X / s.Radius * elapsed;

            float next = Ground(s.At.X, s.At.Y - s.Radius - 30.0f);
            if (next >= float.MaxValue || next > here + s.Radius)
            {
                //--- Off an edge: it flies on and comes down below.
                s.Rolling = false;
                s.Velocity.Y = 0.0f;
                s.Bounces = 1;
                return false;
            }

            s.At.Y = next - s.Radius;
            s.Velocity.Y = (next - here) / Math.Max(elapsed, 1e-4f);

            if (Math.Abs(s.Velocity.X) < 12.0f)
            {
                s.Still += elapsed;
                if (s.Still > 1.4f)
                {
                    Break(s);
                    return true;
                }
            }
            else
            {
                s.Still = 0.0f;
            }

            if (s.At.X < model.MinX - 200.0f || s.At.X > model.MaxX + 200.0f)
            {
                Break(s);
                return true;
            }

            return false;
        }

        private static bool Hit(Stone s, Rectangle him)
        {
            float cx = MathHelper.Clamp(s.At.X, him.Left, him.Right);
            float cy = MathHelper.Clamp(s.At.Y, him.Top, him.Bottom);
            float r = s.Radius * 0.85f;
            return ((cx - s.At.X) * (cx - s.At.X)) + ((cy - s.At.Y) * (cy - s.At.Y)) < r * r;
        }

        /// <summary>A stone gone: its lit relief back to the idle ones for its picture.</summary>
        private void Drop(int i)
        {
            Stone s = stones[i];
            if (s.Lit != null)
            {
                Idle(s.Picture).Push(s.Lit);
                s.Lit = null;
            }

            stones.RemoveAt(i);
        }

        private Stack<ReliefPicture> Idle(Texture2D picture)
        {
            if (!idle.TryGetValue(picture, out Stack<ReliefPicture> stack))
            {
                stack = new Stack<ReliefPicture>();
                idle[picture] = stack;
            }

            return stack;
        }

        /// <summary>Lays each rock in the view lit at its angle; before the frame's sprite batch begins.</summary>
        public bool Prerender(GraphicsDevice device)
        {
            bool drew = false;
            Rectangle view = level.ViewWorld;
            view.Inflate(200, 200);
            foreach (Stone s in stones)
            {
                if (s.Grit || !albedos.TryGetValue(s.Picture, out Texture2D albedo) || !view.Contains((int)s.At.X, (int)s.At.Y))
                {
                    continue;
                }

                if (s.Lit == null)
                {
                    Stack<ReliefPicture> stack = Idle(s.Picture);
                    s.Lit = stack.Count > 0 ? stack.Pop() : new ReliefPicture(albedo, true);
                }

                s.Lit.Render(device, s.Angle, false);
                drew = true;
            }

            return drew;
        }

        public override void Draw(SpriteBatch batch)
        {
            //--- In front of the scenery, behind him, as the leaders are.
            int n = Serial % 8 * 64;
            foreach (Stone s in stones)
            {
                n++;
                float fade = s.Grit ? MathHelper.Clamp((3.0f - s.Age) / 0.6f, 0.0f, 1.0f) : 1.0f;
                Vector2 middle = new Vector2(s.Picture.Width / 2.0f, s.Picture.Height / 2.0f);
                if (s.Lit?.Picture != null)
                {
                    //--- Lit for its angle, so drawn unturned: the light stays at the upper left while it tumbles.
                    float k = s.Lit.Density;
                    batch.Draw(s.Lit.Picture, s.At, null, Color.White * fade, s.Angle, middle * k, s.Scale / k, SpriteEffects.None, Depths.Link(0.1254f, n));
                    continue;
                }

                batch.Draw(s.Picture, s.At, null, Color.White * fade, s.Angle, middle, s.Scale, SpriteEffects.None, Depths.Link(s.Grit ? 0.1252f : 0.1254f, n));
            }
        }

        public void Dispose()
        {
            foreach (Stone s in stones)
            {
                s.Lit?.Dispose();
                s.Lit = null;
            }

            foreach (Stack<ReliefPicture> stack in idle.Values)
            {
                while (stack.Count > 0)
                {
                    stack.Pop().Dispose();
                }
            }
        }
    }
}
