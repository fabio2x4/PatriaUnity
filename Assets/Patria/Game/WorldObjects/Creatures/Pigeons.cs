using System;
using System.Collections.Generic;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Models;
using PMGuanabo2x4.Sprites;

namespace PMGuanabo2x4.Creatures
{
    /// <summary>
    /// Pigeons on a square's flags (the square before L2's church, 2026-11-20): cut-out rigs played live, each bird on its own clocks.
    /// They walk with the pigeon's bob (the head held still in the air while the body walks under it, then thrust forward), peck in
    /// short runs, stand and turn their heads, preen, turn round; a cock puffs himself up and bows and turns about a hen, who walks off.
    /// When he comes near (nearer when he runs) or a stone falls among them, the nearest flushes and the rest go with it a beat apart:
    /// up on clapping wings, a glide, and down again together further off on the square, away from him; with no room left on it, out of
    /// the view, to come back down once he is gone. Harmless, never in his way.
    /// Area [x, y, w, h] is the ground they keep to: x along his way, y how far back on the plane. Figures name each bird's plumage
    /// (Content/Images/prefix.rig.json, tools/ballpen/square.py) and where it starts from Position. A rig's numbers make other birds of it
    /// (L3's sandpipers, shorebirds.py): Bob 0 walks without the head bob, Display 0 never courts, Pace and Steps quicken the walk.
    /// </summary>
    public sealed class Pigeons : Creature
    {
        private const float Startle = 165.0f;
        private const float StartleRunning = 270.0f;

        private enum Doing { Stand, Walk, Peck, Preen, Display, Fly, Away, Settle }

        private sealed class Bird
        {
            public Texture2D Body, Head, Wing, Leg, Shadow;
            public RigFile Rig;
            public Vector2 At;          //--- Where it stands on the plane: x along his way, y its ground.
            public float Height;        //--- Over its ground, in flight.
            public int Facing = 1;
            public float Turn = 1.0f;   //--- Its facing as drawn, -1 to 1; through 0 it is turning round.
            public bool Cock;
            public Doing Doing;
            public float Left;          //--- Seconds left of what it is doing.
            public Vector2 Goal;
            public float Pace;
            public float StepPhase;
            public float HeadDx, HeadAngle, HeadWant;
            public Spring HeadSpring;
            public float Pecks, PeckClock;
            public float Puff;
            public float Pitch;
            public float WingFold;      //--- 1 folded, 0 spread.
            public float Flap, FlapHz;
            public float WingY;
            //--- A flight: from, to, how high, how long, how far along.
            public Vector2 From, To;
            public float Apex, Duration, Clock;
            public float FlushIn = -1.0f;
            public float AwayLeft;
            public float Layer;
            public float Ground;        //--- The ground under it as drawn, for its shadow, in flight.
        }

        private readonly List<Bird> birds = new List<Bird>();
        private readonly Random rnd;
        private readonly Rectangle area;
        private float lastHeX = float.NaN;
        private float heSpeed;
        private float heX;

        public Pigeons(Level level, CreatureModel model)
            : base(level, model)
        {
            rnd = new Random((int)(Fnv(Id) & 0x7FFFFFFF));
            int[] a = model.Area ?? new[] { model.Position.X - 300, model.Position.Y - 60, 600, 80 };
            area = new Rectangle(a[0], a[1], a[2], a[3]);

            var rigs = new Dictionary<string, RigFile>();
            foreach (FigureModel f in model.Figures ?? new List<FigureModel>())
            {
                if (!rigs.TryGetValue(f.Rig, out RigFile rig))
                {
                    rig = rigs[f.Rig] = new RigFile(f.Rig);
                }

                var b = new Bird
                {
                    Body = Load(f.Rig + "BODY"),
                    Head = Load(f.Rig + "HEAD"),
                    Wing = Load(f.Rig + "WING"),
                    Leg = Load(rig.Name("Leg")),
                    Shadow = Load(rig.Name("Shadow")),
                    Rig = rig,
                    At = new Vector2(model.Position.X + f.At.X, model.Position.Y + f.At.Y),
                    Facing = f.FlipX ? -1 : 1,
                    Cock = rnd.NextDouble() < 0.5,
                    WingFold = 1.0f,
                };
                b.Turn = b.Facing;
                b.Ground = b.At.Y;
                b.Pace = Range(30.0f, 44.0f) * rig.Number("Pace", 1.0f);
                Choose(b, Range(0.2f, 3.0f));
                birds.Add(b);
            }
        }

        private static uint Fnv(string text)
        {
            uint h = 2166136261;
            foreach (char c in text ?? string.Empty)
            {
                h = (h ^ c) * 16777619;
            }
            return h;
        }

        private float Range(float a, float b)
        {
            return a + ((float)rnd.NextDouble() * (b - a));
        }

        public override bool Present { get { return true; } }

        public override Rectangle Body { get { return Rectangle.Empty; } }

        public override bool Reached(Rectangle reach) { return false; }

        public override KickResult Kicked(int fromSide) { return KickResult.Missed; }

        public override Rectangle Bounds
        {
            get
            {
                Rectangle r = area;
                r.Inflate(900, 700);
                return r;
            }
        }

        public override void Hear(Vector2 at)
        {
            foreach (Bird b in birds)
            {
                if (b.Doing != Doing.Fly && b.Doing != Doing.Away && Vector2.Distance(at, b.At) < 240.0f)
                {
                    Flush(b, at.X, "at a stone");
                    return;
                }
            }
        }

        /// <summary>The next thing a bird on the ground does, after a while standing.</summary>
        private void Choose(Bird b, float standFor = -1.0f)
        {
            if (standFor > 0.0f)
            {
                b.Doing = Doing.Stand;
                b.Left = standFor;
                return;
            }

            double r = rnd.NextDouble();
            if (r < 0.42)
            {
                Walk(b, b.At + new Vector2(Range(40.0f, 150.0f) * (rnd.NextDouble() < 0.6 ? b.Facing : -b.Facing), Range(-22.0f, 22.0f)));
            }
            else if (r < 0.72)
            {
                b.Doing = Doing.Peck;
                b.Pecks = rnd.Next(1, 5);
                b.PeckClock = 0.0f;
                b.Left = 99.0f;
            }
            else if (r < 0.86)
            {
                b.Doing = Doing.Stand;
                b.Left = Range(0.8f, 3.0f);
            }
            else if (r < 0.95)
            {
                b.Doing = Doing.Preen;
                b.Left = Range(1.2f, 3.5f);
            }
            else if (b.Cock && b.Rig.Number("Display", 1.0f) > 0.0f)
            {
                b.Doing = Doing.Display;
                b.Left = Range(3.0f, 6.0f);
                //--- The hen nearest him walks off from him.
                Bird hen = Nearest(b, x => !x.Cock && x.Doing != Doing.Fly && x.Doing != Doing.Away);
                if (hen != null && Vector2.Distance(hen.At, b.At) < 160.0f)
                {
                    Walk(hen, hen.At + new Vector2(Math.Sign(hen.At.X - b.At.X + 0.1f) * Range(60.0f, 120.0f), Range(-12.0f, 12.0f)));
                    b.Goal = hen.At;
                }
            }
            else
            {
                b.Doing = Doing.Stand;
                b.Left = Range(0.5f, 2.0f);
            }
        }

        private Bird Nearest(Bird to, Func<Bird, bool> which)
        {
            Bird best = null;
            float d = float.MaxValue;
            foreach (Bird b in birds)
            {
                if (b != to && which(b) && Vector2.Distance(b.At, to.At) < d)
                {
                    d = Vector2.Distance(b.At, to.At);
                    best = b;
                }
            }
            return best;
        }

        private Vector2 Clamp(Vector2 p)
        {
            return new Vector2(MathHelper.Clamp(p.X, area.Left + 10, area.Right - 10), MathHelper.Clamp(p.Y, area.Top + 4, area.Bottom));
        }

        private void Walk(Bird b, Vector2 goal)
        {
            //--- Not onto another's back.
            goal = Clamp(goal);
            foreach (Bird o in birds)
            {
                if (o != b && Vector2.Distance(o.At, goal) < 16.0f)
                {
                    goal.X += 22.0f * Math.Sign(goal.X - o.At.X + 0.1f);
                }
            }

            b.Goal = Clamp(goal);
            b.Doing = Doing.Walk;
            b.Left = 12.0f;
            b.Pace = Range(30.0f, 46.0f) * b.Rig.Number("Pace", 1.0f);
        }

        /// <summary>One bird takes fright: it goes, and the rest of the flock after it, each a beat later, all to land together away from him.</summary>
        private void Flush(Bird first, float fromX, string why)
        {
            Trace("flush " + why + ", from " + (int)fromX);
            //--- Where they come down: somewhere on the square well away from him, on the far side if there is room there, else back past
            //--- him; with nowhere far enough, out of the view, the far side's way, high.
            float room = Math.Sign(first.At.X - fromX + 0.1f);
            float x = 0.0f, best = -1.0f;
            for (int i = 0; i < 10; i++)
            {
                float c = Range(area.Left + 40, area.Right - 40);
                float score = Math.Abs(c - fromX) + (Math.Sign(c - fromX) == room ? 200.0f : 0.0f) - (Math.Abs(c - first.At.X) < 250.0f ? 400.0f : 0.0f);
                if (Math.Abs(c - fromX) > 380.0f && score > best)
                {
                    best = score;
                    x = c;
                }
            }
            bool away = best < 0.0f;

            Vector2 centre = new Vector2(x, Range(area.Top + 14, area.Bottom - 8));
            foreach (Bird b in birds)
            {
                if (b.Doing == Doing.Fly || b.Doing == Doing.Away || b.FlushIn >= 0.0f)
                {
                    continue;
                }

                float d = Math.Abs(b.At.X - first.At.X);
                b.FlushIn = b == first ? 0.0f : Range(0.04f, 0.18f) + (d * 0.0012f);
                b.To = away ? new Vector2(first.At.X + (room * Range(1100.0f, 1400.0f)), b.At.Y) : Clamp(centre + new Vector2(Range(-70.0f, 70.0f), Range(-16.0f, 16.0f)));
                b.AwayLeft = away ? Range(7.0f, 14.0f) : 0.0f;
            }
        }

        private void TakeOff(Bird b)
        {
            b.FlushIn = -1.0f;
            b.Doing = Doing.Fly;
            b.From = b.At;
            float dx = b.To.X - b.From.X;
            b.Facing = Math.Sign(dx + 0.01f);
            b.Apex = b.AwayLeft > 0.0f ? Range(700.0f, 900.0f) : Range(90.0f, 170.0f) + (Math.Abs(dx) * 0.12f);
            b.Duration = Math.Max(1.0f, Math.Abs(dx) / Range(230.0f, 300.0f));
            b.Clock = 0.0f;
            b.FlapHz = Range(9.0f, 11.5f);
            b.Flap = Range(0.0f, MathHelper.TwoPi);
        }

        public override void Update(float elapsed, UserControlledSprite player)
        {
            if (elapsed <= 0.0f)
            {
                return;
            }

            heX = player.CollisionRectangle.Center.X;
            if (!float.IsNaN(lastHeX))
            {
                heSpeed = MathHelper.Lerp(heSpeed, Math.Abs(heX - lastHeX) / elapsed, Math.Min(1.0f, elapsed * 8.0f));
            }
            lastHeX = heX;

            float reach = heSpeed > 300.0f ? StartleRunning : Startle;
            foreach (Bird b in birds)
            {
                if (b.Doing != Doing.Fly && b.Doing != Doing.Away && b.FlushIn < 0.0f && Math.Abs(heX - b.At.X) < reach)
                {
                    Flush(b, heX, heSpeed > 300.0f ? "as he runs at them" : "as he comes near");
                    break;
                }
            }

            foreach (Bird b in birds)
            {
                UpdateBird(b, elapsed);
            }
        }

        private void UpdateBird(Bird b, float elapsed)
        {
            if (b.FlushIn >= 0.0f)
            {
                b.FlushIn -= elapsed;
                if (b.FlushIn < 0.0f)
                {
                    TakeOff(b);
                }
            }

            //--- Turning round: the bird is drawn narrower through the turn.
            b.Turn = MathHelper.Clamp(b.Turn + (Math.Sign(b.Facing - b.Turn) * elapsed * 9.0f), -1.0f, 1.0f);
            if (Math.Abs(b.Turn - b.Facing) < elapsed * 9.0f)
            {
                b.Turn = b.Facing;
            }

            float headWant = 0.0f;
            float headDxWant = 0.0f;
            b.Puff = Ease(b.Puff, b.Doing == Doing.Display ? 1.0f : 0.0f, 3.0f, elapsed);
            b.WingFold = Ease(b.WingFold, b.Doing == Doing.Fly || b.Doing == Doing.Away ? 0.0f : 1.0f, 10.0f, elapsed);
            b.Pitch = Ease(b.Pitch, 0.0f, 6.0f, elapsed);

            switch (b.Doing)
            {
                case Doing.Stand:
                    b.HeadDx = Ease(b.HeadDx, 0.0f, 10.0f, elapsed);
                    b.Left -= elapsed;
                    if (rnd.NextDouble() < elapsed * 1.6)
                    {
                        b.HeadWant = Range(-0.25f, 0.2f);
                    }
                    if (rnd.NextDouble() < elapsed * 0.25)
                    {
                        b.Facing = -b.Facing;
                    }
                    headWant = b.HeadWant;
                    if (b.Left <= 0.0f)
                    {
                        Choose(b);
                    }
                    break;

                case Doing.Walk:
                    {
                        Vector2 d = b.Goal - b.At;
                        if (Math.Abs(d.X) > 2.0f)
                        {
                            b.Facing = Math.Sign(d.X);
                        }
                        float step = b.Pace * elapsed;
                        if (d.Length() <= step || (b.Left -= elapsed) <= 0.0f)
                        {
                            b.At = b.Goal;
                            Choose(b, rnd.NextDouble() < 0.5 ? Range(0.3f, 1.5f) : -1.0f);
                            break;
                        }
                        b.At += Vector2.Normalize(d) * step;
                        //--- The bob: the head holds still in the air for most of a step while the body walks under it, then is thrust ahead.
                        float cycle = 1.0f / b.Rig.Number("Steps", 4.2f);
                        float hold = 0.62f;
                        b.StepPhase = (b.StepPhase + (elapsed / cycle)) % 1.0f;
                        float reachPx = b.Pace * cycle * hold * 0.5f / Scale * b.Rig.Number("Bob", 1.0f);
                        b.HeadDx = b.StepPhase < hold
                            ? reachPx * (1.0f - (2.0f * b.StepPhase / hold))
                            : reachPx * (-1.0f + (2.0f * (b.StepPhase - hold) / (1.0f - hold)));
                        headWant = 0.05f;
                    }
                    break;

                case Doing.Peck:
                    {
                        b.PeckClock += elapsed;
                        //--- Down quick, a beat at the ground, back up, a pause that varies; then the next.
                        const float down = 0.08f, at = 0.06f, up = 0.12f;
                        float t = b.PeckClock;
                        float k = t < down ? t / down : t < down + at ? 1.0f : t < down + at + up ? 1.0f - ((t - down - at) / up) : 0.0f;
                        k = Smooth(MathHelper.Clamp(k, 0.0f, 1.0f));
                        b.HeadAngle = 1.55f * k;
                        b.HeadDx = 7.0f * k;
                        if (t > down + at + up + Range(0.05f, 0.08f) + (b.Pecks <= 1 ? 0.0f : Range(0.0f, 0.4f)))
                        {
                            b.PeckClock = 0.0f;
                            b.Pecks--;
                            if (b.Pecks <= 0)
                            {
                                Choose(b, Range(0.2f, 1.4f));
                            }
                        }
                    }
                    break;

                case Doing.Preen:
                    b.Left -= elapsed;
                    headWant = -1.9f + (0.18f * (float)Math.Sin(b.Left * 17.0f)) + (0.1f * (float)Math.Sin(b.Left * 5.3f));
                    headDxWant = -4.0f;
                    b.HeadDx = Ease(b.HeadDx, headDxWant, 6.0f, elapsed);
                    if (b.Left <= 0.0f)
                    {
                        Choose(b, Range(0.3f, 1.2f));
                    }
                    break;

                case Doing.Display:
                    {
                        b.Left -= elapsed;
                        //--- Puffed, bowing low again and again, turning about as he goes, toward the hen.
                        float bow = (float)Math.Max(0.0, Math.Sin(b.Left * MathHelper.TwoPi * 1.3f));
                        headWant = 0.75f * bow;
                        b.HeadDx = Ease(b.HeadDx, -3.0f * bow, 10.0f, elapsed);
                        if (rnd.NextDouble() < elapsed * 0.7)
                        {
                            b.Facing = -b.Facing;
                        }
                        Vector2 d = b.Goal - b.At;
                        if (d.Length() > 30.0f)
                        {
                            b.At += Vector2.Normalize(d) * 14.0f * elapsed;
                        }
                        if (b.Left <= 0.0f)
                        {
                            Choose(b, Range(0.5f, 1.5f));
                        }
                    }
                    break;

                case Doing.Fly:
                    Fly(b, elapsed);
                    break;

                case Doing.Away:
                    b.AwayLeft -= elapsed;
                    if (b.AwayLeft <= 0.0f && Math.Abs(heX - area.Center.X) > (area.Width * 0.5f) + 300.0f)
                    {
                        //--- Back down from high out of the view onto the square, from the side away from him, as though halfway along a flight.
                        Vector2 land = Clamp(new Vector2(Range(area.Left + 40, area.Right - 40), Range(area.Top + 8, area.Bottom - 6)));
                        float from = Math.Sign(land.X - heX + 0.1f);
                        b.At = new Vector2(land.X + (from * 1400.0f), land.Y);
                        b.To = land;
                        b.AwayLeft = 0.0f;
                        TakeOff(b);
                        b.Clock = 0.5f * b.Duration;
                        Trace("comes back down to " + (int)land.X);
                    }
                    break;

                case Doing.Settle:
                    b.Left -= elapsed;
                    headWant = -0.12f;
                    if (b.Left <= 0.0f)
                    {
                        Choose(b, Range(0.8f, 2.5f));
                    }
                    break;
            }

            if (b.Doing != Doing.Peck)
            {
                b.HeadAngle = b.HeadSpring.Step(headWant, b.Doing == Doing.Preen ? 2.5f : 3.5f, 0.75f, elapsed);
            }
            else
            {
                b.HeadSpring = new Spring(b.HeadAngle);
            }

            //--- Nearer than his line it is drawn in front of him; in the air, in front of all.
            b.Layer = b.Doing == Doing.Fly ? 0.0119f : b.At.Y > model.Position.Y + 2.0f ? 0.0185f - (b.At.Y * 0.000001f) : Gathering.LayerAt(b.At.Y);
            //--- Each bird a band of its own, wider than its parts are apart.
            b.Layer -= birds.IndexOf(b) * 0.0000004f;
        }

        private void Fly(Bird b, float elapsed)
        {
            b.Clock += elapsed;
            float t = MathHelper.Clamp(b.Clock / b.Duration, 0.0f, 1.0f);
            //--- Up fast off the ground, a long glide, and down: the arc's top early.
            float u = (float)Math.Pow(t, 0.75);
            float h = b.Apex * (float)Math.Sin(Math.PI * u);
            float x = MathHelper.Lerp(b.From.X, b.To.X, Smooth(t) * 0.5f + t * 0.5f);
            float y = MathHelper.Lerp(b.From.Y, b.To.Y, t);
            float rise = h - b.Height;
            b.At = new Vector2(x, y);
            b.Ground = y;
            b.Height = h;
            b.Pitch = MathHelper.Clamp(-rise / Math.Max(1.0f, elapsed) * 0.0022f, -0.55f, 0.45f);

            //--- The wings: clapping hard off the ground and into the landing, held up in a glide between, a few beats now and then.
            bool beating = t < 0.38f || t > 0.82f || (float)Math.Sin(b.Clock * 2.3f + b.FlapHz) > 0.7f;
            if (beating)
            {
                b.Flap += elapsed * MathHelper.TwoPi * (t > 0.82f ? b.FlapHz * 0.75f : b.FlapHz);
                b.WingY = (float)Math.Sin(b.Flap);
            }
            else
            {
                b.WingY = Ease(b.WingY, 0.75f, 6.0f, elapsed);
            }

            if (t >= 1.0f)
            {
                if (b.AwayLeft > 0.0f)
                {
                    b.Doing = Doing.Away;
                    Trace("goes out of the view");
                    return;
                }

                b.Height = 0.0f;
                b.Doing = Doing.Settle;
                b.Left = Range(1.0f, 2.5f);
                b.Facing = rnd.NextDouble() < 0.7 ? b.Facing : -b.Facing;
            }
        }

        public override void Draw(SpriteBatch batch)
        {
            foreach (Bird b in birds)
            {
                if (b.Doing != Doing.Away)
                {
                    DrawBird(b, batch);
                }
            }
        }

        /// <summary>The square of the world a bird fits in, its wings up, and what of it is under its feet; and how high its shadow is lost.</summary>
        private const float CastSize = 110.0f, CastUnder = 40.0f, CastLost = 400.0f;

        public override void DrawCasts(SpriteBatch batch)
        {
            foreach (Bird b in birds)
            {
                if (b.Doing == Doing.Away)
                {
                    continue;
                }

                var at = new Vector2(b.At.X + SquareStage.Slide(b.At.X, b.Ground) - (CastSize * 0.5f), b.At.Y - b.Height + CastUnder - CastSize);

                if (level.BeginCaster(at, CastSize, b.Ground, 1.0f - (b.Height / CastLost)))
                {
                    DrawBird(b, batch);
                    level.EndCaster();
                }
            }
        }

        private void Part(SpriteBatch batch, Bird b, Texture2D tex, Vector2 origin, Vector2 at, float angle, float layer, Color ink, Vector2 stretch)
        {
            float sx = Math.Max(0.12f, Math.Abs(b.Turn));
            Vector2 scale = new Vector2(Scale * sx * stretch.X, Scale * Math.Abs(stretch.Y));
            SpriteEffects fx = (b.Turn >= 0.0f ? SpriteEffects.None : SpriteEffects.FlipHorizontally) | (stretch.Y < 0.0f ? SpriteEffects.FlipVertically : SpriteEffects.None);
            Vector2 o = new Vector2(b.Turn >= 0.0f ? origin.X : tex.Width - origin.X, stretch.Y < 0.0f ? tex.Height - origin.Y : origin.Y);
            batch.Draw(tex, at, null, ink, b.Turn >= 0.0f ? angle : -angle, o, scale, fx, layer);
        }

        private void DrawBird(Bird b, SpriteBatch batch)
        {
            RigFile r = b.Rig;
            float s = Scale;
            float side = b.Turn >= 0.0f ? 1.0f : -1.0f;
            float sx = Math.Max(0.12f, Math.Abs(b.Turn));
            Vector2 W(Vector2 local) { return new Vector2(local.X * side * sx, local.Y); }

            bool flying = b.Doing == Doing.Fly;
            float legs = (r["Leg", "FootAt"].Y - r["Leg", "Origin"].Y) * s;
            float puff = 1.0f + (0.12f * b.Puff);
            float slide = SquareStage.Slide(b.At.X, b.Ground);
            Vector2 hip = b.At + new Vector2(slide, -legs - b.Height);
            Vector2 OnBody(string point) { return hip + W(Turn(r.From("Body", point) * s * puff, b.Pitch)); }
            Color ink = Color.White;
            Color far = Color.Lerp(ink, Color.Black, 0.3f);
            float layer = b.Layer;

            //--- Its blot on the flags, paler and smaller the higher it is; at half where the light throws its shadow too, as his is.
            float lift = MathHelper.Clamp(b.Height / 220.0f, 0.0f, 1.0f);
            if (lift < 0.98f && !level.Casting)
            {
                Vector2 sh = r["Shadow", "Origin"];
                batch.Draw(b.Shadow, new Vector2(b.At.X + slide, b.Ground), null, Color.White * (0.85f * (1.0f - lift) * MathHelper.Lerp(1.0f, 0.5f, SquareStage.Share)), 0.0f, sh, s * (1.0f - (0.5f * lift)), SpriteEffects.None,
                           Gathering.LayerAt(b.Ground) + 0.0000004f);
            }

            Vector2 shoulder = OnBody("ShoulderAt");
            Vector2 wingOrigin = r["Wing", "Origin"];
            float wingAngle = b.Pitch - 0.25f;
            if (flying || b.WingFold < 0.95f)
            {
                float wy = flying ? b.WingY : 0.6f * (1.0f - b.WingFold);
                Part(batch, b, b.Wing, wingOrigin, shoulder + W(new Vector2(-2.0f * s, 0.0f)), wingAngle - 0.12f, layer + 0.0000003f, far, new Vector2(1.0f, wy * puff));
            }

            if (!flying || b.Height < 6.0f)
            {
                float swing = b.Doing == Doing.Walk ? 0.38f * (float)Math.Sin(b.StepPhase * MathHelper.TwoPi) : 0.0f;
                Part(batch, b, b.Leg, r["Leg", "Origin"], OnBody("FarLegAt"), -swing, layer + 0.00000025f, far, Vector2.One);
                Part(batch, b, b.Leg, r["Leg", "Origin"], OnBody("LegAt"), swing, layer + 0.00000015f, ink, Vector2.One);
            }

            Part(batch, b, b.Body, r["Body", "Origin"], hip, b.Pitch, layer + 0.0000002f, ink, new Vector2(puff, puff));
            Vector2 neck = OnBody("NeckAt") + W(new Vector2(b.HeadDx * s, 0.0f));
            Part(batch, b, b.Head, r["Head", "Origin"], neck, b.Pitch + b.HeadAngle, layer + 0.0000001f, ink, new Vector2(puff, puff));

            if (flying || b.WingFold < 0.95f)
            {
                float wy = flying ? b.WingY : 0.6f * (1.0f - b.WingFold);
                Part(batch, b, b.Wing, wingOrigin, shoulder, wingAngle, layer, ink, new Vector2(1.0f, wy));
            }
        }
    }
}
