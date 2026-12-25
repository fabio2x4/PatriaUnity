using System;
using System.Collections.Generic;
using System.Runtime.CompilerServices;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Models;
using PMGuanabo2x4.Sprites;

namespace PMGuanabo2x4.Creatures
{
    /// <summary>
    /// A four-legged beast of the yard as a live cut-out rig, any coat: a goat now, a donkey or a calf later from the same parts.
    /// TextureName is the body (prefix + BODY); NECK, HEAD, EAR, TAIL, FORELEG, HINDLEG and prefix.rig.json beside them give the rest.
    /// It grazes, lifts its head and looks about, flicks its ears and tail, ambles a few steps between MinX and MaxX; within Startle
    /// of him it runs off a way and settles to grazing again (Startle below zero: it only looks up at him). Harmless, never in his way.
    /// A rig with ForeLow and HindLow parts (the horses) has jointed legs: FORELOW and HINDLOW hang from the legs' KneeAt and fold back
    /// at the knee and hock as each leg swings forward.
    /// A herd of those never piles up: no more than two stand over any one spot, so a third stops short of it.
    /// It turns round head first, its body bent through the turn (Turning.cs), stepping its feet round; a rig with FRONT and BACK pictures
    /// (the horses) has them fade in over it square on and out again; a rig's Scale prints it larger.
    /// </summary>
    public sealed class Animal : Walker
    {
        private enum Mind { Grazing, Looking, Ambling, Fleeing }

        private readonly Texture2D body, neck, head, ear, tail, fore, hind;
        private readonly Texture2D foreLow, hindLow;
        private readonly Texture2D frontView, backView;

        //--- The saddle and stirrup of a horse its rig calls Saddled (Maceo's golden horse, tied at the rancho), as HorseRig lays them.
        private readonly Texture2D saddle, stirrup;
        private readonly RigFile rig;
        private readonly Random rnd;
        private readonly float depth;
        private readonly float lift;
        private readonly float legLength;
        private readonly float rigScale;
        private readonly float walk, run, flee;
        private readonly float minX, maxX;
        private readonly int slot;

        //--- Each animal its own slot in its depth's layer, so two at one place never trade parts frame to frame.
        private static int slots;
        private const int Slots = 24;

        //--- The jointed beasts of each chapter, so each can see where the others stand.
        private static readonly ConditionalWeakTable<Level, List<Animal>> herds = new ConditionalWeakTable<Level, List<Animal>>();
        private readonly List<Animal> herd;

        //--- How many others may stand over any one spot of it (Fabio, 2026-11-24: never more than two horses in one place).
        private const int Crowd = 1;

        //--- What of its length counts as its spot: the middle of it, so noses and tails may still pass.
        private const float Spot = 0.8f;

        private Mind mind;
        private float clock;
        private float next;
        private float goal;
        private int facing;
        private float gait;
        private float speed;
        private float time;

        private Spring neckAngle;
        private Spring headAngle;
        private float crop;
        private readonly float[] earAngle = { 0.0f, 0.0f };
        private readonly float[] earIn = { 1.0f, 2.0f };
        private float tailAngle;
        private float wagLeft;
        private float wagIn;
        private float breath;
        private float settle;

        //--- Its turn, head first (Turning.cs).
        private readonly Turning turn;

        /// <summary>Seconds the middle of a beast takes to come round; the head leads it by Lead of that, the tail follows.</summary>
        private const float TurnSeconds = 0.75f, Lead = 0.4f;

        /// <summary>How much larger it is drawn come round square on to the view, smaller with its back to it.</summary>
        private const float Swell = 0.04f;

        public Animal(Level level, CreatureModel model)
            : base(level, model)
        {
            string name = string.IsNullOrWhiteSpace(model.TextureName) ? "BP871GOATBODY" : model.TextureName;
            string prefix = name.EndsWith("BODY") ? name.Substring(0, name.Length - 4) : name;
            body = Load(prefix + "BODY");
            neck = Load(prefix + "NECK");
            head = Load(prefix + "HEAD");
            ear = Load(prefix + "EAR");
            tail = Load(prefix + "TAIL");
            fore = Load(prefix + "FORELEG");
            hind = Load(prefix + "HINDLEG");
            rig = new RigFile(prefix);
            if (rig.Has("ForeLow") && rig.Has("HindLow"))
            {
                foreLow = Load(prefix + "FORELOW");
                hindLow = Load(prefix + "HINDLOW");
                legLength = rig.From("Foreleg", "KneeAt").Length() + rig.From("ForeLow", "FootAt").Length();
            }
            else
            {
                legLength = (rig["Foreleg", "FootAt"] - rig["Foreleg", "Origin"]).Length();
            }
            frontView = LoadIf(prefix + "FRONT");
            backView = LoadIf(prefix + "BACK");
            rigScale = rig.Number("Scale", 1.0f);
            if ((model.Saddled || rig.Number("Saddled", 0.0f) > 0.0f) && rig.Has("Saddle"))
            {
                saddle = Load(rig.Name("SaddlePicture"));
                stirrup = Load(rig.Name("StirrupPicture"));
            }
            walk = rig.Number("Walk", 36.0f);
            run = model.Pace > 0.0f ? model.Pace : rig.Number("Run", 240.0f);
            flee = rig.Number("Flee", 420.0f);

            depth = model.Depth > 0.0f && model.Depth < 1.0f ? model.Depth : 1.0f;
            facing = model.FlipX ? -1 : 1;
            rnd = new Random((int)(Fnv(Id) & 0x7FFFFFFF));
            slot = slots++ % Slots;
            turn = new Turning(facing, TurnSeconds, Lead, slot);
            minX = model.MaxX > model.MinX ? model.MinX : model.Position.X - 160.0f;
            maxX = model.MaxX > model.MinX ? model.MaxX : model.Position.X + 160.0f;

            //--- Where the file puts it over the ground it stands on is kept as it walks.
            float under = level.TerrainBelow(Root.X, Root.Y - 80.0f);
            lift = under < float.MaxValue ? Root.Y - under : 0.0f;

            if (foreLow != null)
            {
                herd = herds.GetOrCreateValue(level);
                herd.Add(this);
            }

            mind = rnd.NextDouble() < 0.6 ? Mind.Grazing : Mind.Looking;
            next = Range(2.0f, 7.0f);
            neckAngle = new Spring(mind == Mind.Grazing ? Graze : 0.0f);
            headAngle = new Spring(mind == Mind.Grazing ? GrazeHead : 0.0f);
            wagIn = Range(1.0f, 6.0f);
            breath = Range(0.0f, MathHelper.TwoPi);
        }

        private float Graze { get { return rig.Number("Graze", 1.45f); } }

        private float GrazeHead { get { return rig.Number("GrazeHead", -0.3f); } }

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

        private float S { get { return Scale * depth * rigScale; } }

        private Texture2D LoadIf(string name)
        {
            try
            {
                return Load(name);
            }
            catch (Exception)
            {
                return null;
            }
        }

        public override bool Present { get { return true; } }

        /// <summary>Its back, standing: about two legs' length.</summary>
        protected override float Height { get { return legLength * 2.0f * S; } }

        /// <summary>It stands on a plane in depth, where his boxes and ledges are not: the terrain alone, at the height over it the file gives.</summary>
        protected override float GroundFrom(float x, float fromY)
        {
            float y = level.TerrainBelow(x, fromY - lift);
            return y < float.MaxValue ? y + lift : float.MaxValue;
        }

        /// <summary>Where no terrain line runs under it, its own plane goes on at the height it stands at: open ground, never an edge.</summary>
        protected override float FaceFrom(float x, float fromY)
        {
            float y = GroundFrom(x, fromY);
            return y < float.MaxValue ? y : Root.Y;
        }

        public override Rectangle Body { get { return Rectangle.Empty; } }

        public override bool Reached(Rectangle reach) { return false; }

        public override KickResult Kicked(int fromSide) { return KickResult.Missed; }

        public override Rectangle Bounds
        {
            get
            {
                Vector2 at = Apparent(Vector2.Zero);
                int r = (int)(Math.Max(body.Width, body.Height + legLength) * S * 1.5f) + 20;
                return new Rectangle((int)at.X - r, (int)at.Y - r, r * 2, r + 10);
            }
        }

        public override void Update(float elapsed, UserControlledSprite player)
        {
            if (elapsed <= 0.0f)
            {
                return;
            }

            time += elapsed;
            clock += elapsed;
            settle = Math.Max(0.0f, settle - elapsed);
            breath += elapsed * MathHelper.TwoPi / 2.2f;
            float him = player.CollisionRectangle.Center.X;
            float dx = him - Apparent(Vector2.Zero).X;
            bool near = Math.Abs(dx) < (model.Startle > 0.0f ? model.Startle : 220.0f);

            //--- Too near: off at a run away from him, as far as its ground lets it; a penned one only looks up.
            if (near && mind != Mind.Fleeing)
            {
                if (model.Startle >= 0.0f && settle <= 0.0f)
                {
                    int away = dx > 0.0f ? -1 : 1;
                    float to = MathHelper.Clamp(Root.X + (away * Range(flee * 0.7f, flee)), minX, maxX);
                    if (Math.Abs(to - Root.X) > 40.0f)
                    {
                        mind = Mind.Fleeing;
                        goal = to;
                        clock = 0.0f;
                        Trace("takes fright and runs to " + (int)goal);
                    }
                    else if (mind != Mind.Looking)
                    {
                        Look(dx);
                    }
                }
                else if (mind != Mind.Looking)
                {
                    Look(dx);
                }
            }

            float neckWant = 0.0f, headWant = 0.0f, want = 0.0f;
            switch (mind)
            {
                case Mind.Grazing:
                    //--- Cropping: the head jerks a little at each bite, the jaw hidden in it.
                    crop += elapsed * 3.1f;
                    neckWant = Graze + (0.04f * (float)Math.Sin(time * 0.7f));
                    headWant = GrazeHead + (0.07f * Math.Max(0.0f, (float)Math.Sin(crop)));
                    if (clock >= next)
                    {
                        Decide();
                    }
                    break;

                case Mind.Looking:
                    //--- Head up, turning a little, chewing.
                    neckWant = -0.12f + (0.05f * (float)Math.Sin(time * 0.9f));
                    headWant = 0.06f * (float)Math.Sin(time * 1.3f);
                    if (clock >= next && !near)
                    {
                        Decide();
                    }
                    break;

                case Mind.Ambling:
                    want = walk;
                    neckWant = 0.35f;
                    headWant = 0.05f;
                    if (Step(goal, walk, elapsed))
                    {
                        mind = Mind.Grazing;
                        clock = 0.0f;
                        next = Range(4.0f, 10.0f);
                    }
                    break;

                case Mind.Fleeing:
                    want = run;
                    neckWant = -0.2f;
                    headWant = -0.1f;
                    if (Step(goal, run, elapsed))
                    {
                        Trace("stops at " + (int)Root.X + " and looks back");
                        Look(dx);
                        next = Range(2.5f, 5.0f);
                        settle = Range(1.5f, 3.0f);
                    }
                    break;
            }

            Settle(elapsed);
            speed = Ease(speed, want, 6.0f, elapsed);
            neckAngle.Step(neckWant, mind == Mind.Fleeing ? 2.4f : 1.2f, 0.8f, elapsed);
            headAngle.Step(headWant, 1.8f, 0.7f, elapsed);

            //--- Ears on their own clocks, both back when it runs; the tail wags in short bursts, up when it runs.
            for (int k = 0; k < 2; k++)
            {
                earIn[k] -= elapsed;
                if (earIn[k] <= 0.0f)
                {
                    earIn[k] = Range(0.6f, 4.0f);
                    earAngle[k] = Range(-0.4f, 0.5f);
                }
            }

            wagIn -= elapsed;
            if (wagIn <= 0.0f)
            {
                wagLeft = Range(0.4f, 1.1f);
                wagIn = Range(2.0f, 8.0f);
            }
            wagLeft = Math.Max(0.0f, wagLeft - elapsed);
            float tailWant = mind == Mind.Fleeing ? -0.9f : wagLeft > 0.0f ? -0.5f + (0.35f * (float)Math.Sin(time * 28.0f)) : 0.0f;
            tailAngle = Ease(tailAngle, tailWant, 14.0f, elapsed);
            ComeRound(elapsed);
        }

        /// <summary>Comes round to its facing head first (Turning), stepping its feet round as it does.</summary>
        private void ComeRound(float elapsed)
        {
            turn.Face(facing);
            turn.Step(elapsed);
            if (turn.Busy && speed < walk)
            {
                gait += elapsed * 5.0f * turn.Stepping;
            }
        }

        private void Look(float dx)
        {
            mind = Mind.Looking;
            clock = 0.0f;
            next = Range(2.0f, 5.0f);
            facing = dx > 0.0f ? 1 : -1;
        }

        /// <summary>Back to grazing, or a look about, or a few steps to fresh grass.</summary>
        private void Decide()
        {
            clock = 0.0f;
            double roll = rnd.NextDouble();
            if (roll < 0.35)
            {
                goal = MathHelper.Clamp(Root.X + (Range(40.0f, 140.0f) * (rnd.Next(2) == 0 ? -1 : 1)), minX, maxX);
                if (Math.Abs(goal - Root.X) > 20.0f)
                {
                    mind = Mind.Ambling;
                    return;
                }
            }

            mind = roll < 0.7 ? Mind.Grazing : Mind.Looking;
            next = mind == Mind.Grazing ? Range(4.0f, 11.0f) : Range(1.5f, 4.0f);
        }

        /// <summary>A step toward x on its ground; true once it is there, or once the herd stands in its way.</summary>
        private bool Step(float x, float pace, float elapsed)
        {
            float dx = x - Root.X;
            float step = Math.Max(speed, pace * 0.25f) * elapsed;
            int way = dx > 0.0f ? 1 : dx < 0.0f ? -1 : facing;
            float to = Math.Abs(dx) <= step ? x : Root.X + (way * step);

            if (!Room(to, way))
            {
                Trace("stops short at " + (int)Root.X + ": two of the herd stand there");
                speed = 0.0f;
                return true;
            }

            if (Math.Abs(dx) <= step)
            {
                Stride(dx);
                return true;
            }

            facing = way;
            float went = Math.Abs(Stride(to - Root.X));

            //--- The legs turn over by the ground covered: a stride is about a leg's length.
            gait += went / (legLength * 0.55f * S);
            if (Blocked)
            {
                Trace("stops at a face at " + (int)Root.X);
            }

            return Blocked;
        }

        /// <summary>The middle of what it covers along x standing at x facing that way, from its tail to the front of its neck.</summary>
        private void Covers(float x, int face, out float a, out float b)
        {
            float s = S;
            float tail = rig["Body", "Origin"].X * s;
            float nose = ((body.Width - rig["Body", "Origin"].X) * s) + (neck.Width * s * 0.5f);
            float mid = x + (face * (nose - tail) * 0.5f);
            float half = (tail + nose) * 0.5f * Spot;
            a = mid - half;
            b = mid + half;
        }

        /// <summary>True when, standing at x, no more than Crowd others would be over any one spot of it, or no more than are now.</summary>
        private bool Room(float x, int face)
        {
            return herd == null || Others(x, face) <= Math.Max(Crowd, Others(Root.X, facing));
        }

        /// <summary>The most others over any one spot of it, were it at x.</summary>
        private int Others(float x, int face)
        {
            Covers(x, face, out float a, out float b);
            List<float> ins = new List<float>(), outs = new List<float>();
            for (int i = 0; i < herd.Count; i++)
            {
                Animal other = herd[i];
                if (other == this || other.depth != depth)
                {
                    continue;
                }

                other.Covers(other.Root.X, other.facing, out float oa, out float ob);
                if (ob > a && oa < b)
                {
                    ins.Add(Math.Max(a, oa));
                    outs.Add(Math.Min(b, ob));
                }
            }

            //--- The most at once is reached where one of them begins.
            int most = 0;
            for (int j = 0; j < ins.Count; j++)
            {
                int over = 0;
                for (int k = 0; k < ins.Count; k++)
                {
                    if (ins[k] <= ins[j] && outs[k] > ins[j])
                    {
                        over++;
                    }
                }
                most = Math.Max(most, over);
            }
            return most;
        }

        /// <summary>A point as seen from the ground under its middle, already turned (x east): slid for its depth.</summary>
        private Vector2 Apparent(Vector2 local)
        {
            Vector2 at = Root + local;
            if (depth >= 1.0f)
            {
                return at;
            }

            float centre = level.CameraX + (DepthProp.ViewWidth * 0.5f);
            return new Vector2((at.X * depth) + (centre * (1.0f - depth)), at.Y + (level.ParallaxY * (1.0f - depth)));
        }

        /// <summary>Half the body's length either side of its pivot, in its pixels: what u counts from its middle.</summary>
        private float Half { get { return Math.Max(rig["Body", "Origin"].X, body.Width - rig["Body", "Origin"].X); } }

        /// <summary>A vector in a part's own east-facing pixels as seen at u along the body: its length along the way shortened and turned.</summary>
        private Vector2 Seen(Vector2 v, float u)
        {
            return new Vector2(v.X * turn.East(u), v.Y);
        }

        /// <summary>A part at a point already seen. Turning, what lies along its way is seen as long as the point at u faces east: a part
        /// lying along x (neck, head) is shortened along its length, a leg hanging down along its own, each by the angle it lies at.</summary>
        private void DrawPart(SpriteBatch batch, Texture2D texture, Vector2 local, Vector2 origin, float angle, float layer, Color ink, float u, float s,
                              bool hangs = false)
        {
            float e = turn.East(u);
            float ac = Math.Abs(e);
            float sa = (float)Math.Sin(angle), ca = (float)Math.Cos(angle);
            Vector2 scale = new Vector2(s);
            if (ac < 0.999f)
            {
                if (hangs)
                {
                    angle = (float)Math.Atan2(sa * ac, ca);
                    scale.Y *= (float)Math.Sqrt((sa * sa * ac * ac) + (ca * ca));
                }
                else
                {
                    angle = (float)Math.Atan2(sa, ca * ac);
                    scale.X *= (float)Math.Sqrt((ca * ca * ac * ac) + (sa * sa));
                }
            }
            if (e >= 0.0f)
            {
                batch.Draw(texture, Apparent(local), null, ink, angle, origin, scale, SpriteEffects.None, layer);
            }
            else
            {
                batch.Draw(texture, Apparent(local), null, ink, -angle, new Vector2(texture.Width - origin.X, origin.Y), scale, SpriteEffects.FlipHorizontally, layer);
            }
        }

        /// <summary>Square on, part way round: its front or back picture over the rig as much as show has it, a soft shadow under it.</summary>
        private void DrawSquare(SpriteBatch batch, Texture2D view, float asn, float layer, Color ink, float show, float s)
        {
            Vector2 at = Apparent(Vector2.Zero);
            Vector2 scale = new Vector2(s * (0.8f + (0.2f * asn)), s);
            batch.Draw(view, at, null, ink * show, 0.0f, new Vector2(view.Width * 0.5f, view.Height - 4.0f), scale, SpriteEffects.None, layer - 0.0000005f);
            Texture2D blot = Game2x4.DropShadow;
            if (blot != null && show >= 0.99f)
            {
                batch.Draw(blot, at, null, Color.Black * (0.4f * ink.R / 255.0f), 0.0f, new Vector2(blot.Width * 0.5f, blot.Height * 0.5f),
                           new Vector2(70.0f * s / blot.Width, 12.0f * s / blot.Height), SpriteEffects.None, layer + 0.0000098f);
            }
        }

        public override void Draw(SpriteBatch batch)
        {
            //--- Come round toward the view it is a little nearer, with its back to it a little further.
            float s = S * (1.0f + (Swell * turn.Toward(0.0f)));
            //--- On the plane its place on the tread orders it, 0.000016 a pixel back, wider than its parts' spread.
            float layer = depth < 1.0f ? level.BehindDepth(depth) - 0.0003f + (slot * 0.00001f)
                : model.Back > 0.0f ? 0.1462f + (model.Back * 0.000016f) : 0.1462f + (slot * 0.00001f);
            //--- A hair of its own besides: one told how far back it stands may land on another's slot.
            layer += slot % 4 * 0.000000025f;
            Color ink = Color.White;
            if (depth < 1.0f)
            {
                ink = Color.Lerp(ink, level.HazeNow, MathHelper.Clamp((1.0f - depth) * 1.2f, 0.0f, 0.85f) * level.HazeStrengthNow);
            }
            Color far = Color.Lerp(ink, Color.Black, 0.3f);

            //--- Square on, its front or back picture fades in over the rig and out again (no cut to it); the rig's head, already round,
            //--- fades out under it.
            float show = frontView != null && backView != null ? turn.Square() : 0.0f;
            Texture2D view = turn.Toward(0.0f) > 0.0f ? frontView : backView;
            Color face = ink * (1.0f - show), farFace = far * (1.0f - show);
            if (show >= 0.99f)
            {
                DrawSquare(batch, view, Math.Abs(turn.Toward(0.0f)), layer, ink, 1.0f, s);
                return;
            }

            //--- The stride: diagonal pairs together, wider and quicker at a run, the body bobbing over them; it steps round as it turns.
            float pace = MathHelper.Clamp(speed / Math.Max(1.0f, run), 0.0f, 1.0f);
            float moving = Math.Max(MathHelper.Clamp(speed / Math.Max(1.0f, walk * 0.5f), 0.0f, 1.0f), 0.6f * turn.Stepping);
            float swing = moving * (0.32f + (0.25f * pace));
            float a = (float)Math.Sin(gait), b = (float)Math.Sin(gait + Math.PI);
            float bob = (moving * (1.0f + (5.0f * pace)) * Math.Abs((float)Math.Cos(gait))) - (0.6f * (float)Math.Sin(breath));
            float drop = legLength * s * (1.0f - (float)Math.Cos(swing * a));

            Vector2 bodyOrigin = rig["Body", "Origin"];
            float half = Half;
            float U(float x) { return x / half; }
            //--- A point of the body as seen: along the body bent by the turn.
            Vector2 OnBody(string point) { Vector2 v = rig["Body", point] - bodyOrigin; return new Vector2(turn.Along(v.X, half) * s, (v.Y * s) + drop - bob); }
            float UOf(string point) { return U(rig["Body", point].X - bodyOrigin.X); }
            //--- Its legs part either side of its middle as it comes round: the near pair to the view's side of it, the far pair the other.
            Vector2 Side(Vector2 v, float lat, float u) { return new Vector2(v.X - (lat * s * turn.Toward(u)), v.Y); }

            float uNeck = Math.Min(1.0f, UOf("NeckAt") + 0.15f), uHead = 1.0f;
            Vector2 shoulder = OnBody("NeckAt");
            float neckTurn = neckAngle.Value;
            Vector2 poll = shoulder + Seen(Turn(rig.From("Neck", "HeadAt") * s, neckTurn), uNeck);
            float headTurn = neckTurn + headAngle.Value;
            Vector2 OnHead(string point) { return poll + Seen(Turn(rig.From("Head", point) * s, headTurn), uHead); }

            //--- A jointed leg folds at the knee or hock while it swings forward, off the ground: a leg on sin(gait) goes forward while
            //--- cos(gait) is below zero, its pair on the other half.
            float c = (float)Math.Cos(gait);
            float liftA = moving * Math.Max(0.0f, -c), liftB = moving * Math.Max(0.0f, c);
            float foreFold = rig.Number("ForeFold", 0.9f) * (0.6f + (0.4f * pace)), hindFold = rig.Number("HindFold", 0.6f) * (0.6f + (0.4f * pace));

            //--- Where each hoof is, for its shadow.
            Vector2[] hooves = new Vector2[4];
            int hoof = 0;

            void Leg(Texture2D upper, Texture2D lower, string part, string low, string at, float lat, float angle, float fold, float depthAt, Color tint)
            {
                float u = UOf(at);
                Vector2 top = Side(OnBody(at), lat, u);
                DrawPart(batch, upper, top, rig[part, "Origin"], angle, depthAt, tint, u, s, true);
                if (lower != null)
                {
                    Vector2 knee = top + Seen(Turn(rig.From(part, "KneeAt") * s, angle), u);
                    DrawPart(batch, lower, knee, rig[low, "Origin"], angle + fold, depthAt + 0.0000005f, tint, u, s, true);
                    hooves[hoof++] = knee + Seen(Turn(rig.From(low, "FootAt") * s, angle + fold), u);
                }
            }

            //--- Back to front: far ear, far legs, tail, neck, body, near legs, head, near ear.
            DrawPart(batch, ear, OnHead("FarEarAt"), rig["Ear", "Origin"], headTurn + earAngle[1], layer + 0.000009f, farFace, uHead, s);
            Leg(hind, hindLow, "Hindleg", "HindLow", "FarHindAt", -Lateral, a * swing, hindFold * liftA, layer + 0.000008f, far);
            Leg(fore, foreLow, "Foreleg", "ForeLow", "FarForeAt", -Lateral, b * swing, foreFold * liftB, layer + 0.0000074f, far);
            DrawPart(batch, tail, OnBody("TailAt"), rig["Tail", "Origin"], tailAngle, layer + 0.000007f, ink, -1.0f, s);
            DrawPart(batch, neck, shoulder, rig["Neck", "Origin"], neckTurn, layer + 0.000006f, face, uNeck, s);
            //--- The body bent round as it turns, its picture in upright strips each turned by its place (TurnedPicture).
            TurnedPicture.Draw(batch, body, new Rectangle(0, 0, body.Width, body.Height), bodyOrigin, 1, turn, Apparent(new Vector2(0.0f, drop - bob)), s, 0.0f,
                               ink, layer + 0.000005f, 0.0000004f);
            if (saddle != null)
            {
                Vector2 OnSaddle(string point)
                {
                    Vector2 v = rig["Body", "SaddleAt"] + rig.From("Saddle", point) - bodyOrigin;
                    return new Vector2(turn.Along(v.X, half) * s, (v.Y * s) + drop - bob);
                }
                float us = UOf("SaddleAt");
                DrawPart(batch, saddle, OnBody("SaddleAt"), rig["Saddle", "Origin"], 0.0f, layer + 0.0000047f, ink, us, s);
                Vector2 bar = OnSaddle("BarAt"), hang = OnSaddle("HangAt");
                HorseRig.DrawRein(batch, Apparent(bar), Apparent(hang), 0.0f, 0.0f, new Color(24, 17, 12), 3.6f * s, layer + 0.0000044f);
                HorseRig.DrawRein(batch, Apparent(bar), Apparent(hang), 0.0f, 0.0f, new Color(120, 72, 44), 1.8f * s, layer + 0.0000043f);
                DrawPart(batch, stirrup, hang, rig["Stirrup", "Origin"], 0.0f, layer + 0.0000042f, ink, us, s, true);
            }
            Leg(hind, hindLow, "Hindleg", "HindLow", "HindAt", Lateral, b * swing, hindFold * liftB, layer + 0.000004f, ink);
            Leg(fore, foreLow, "Foreleg", "ForeLow", "ForeAt", Lateral, a * swing, foreFold * liftA, layer + 0.0000034f, ink);
            DrawPart(batch, head, poll, rig["Head", "Origin"], headTurn, layer + 0.000002f, face, uHead, s);
            DrawPart(batch, ear, OnHead("EarAt"), rig["Ear", "Origin"], headTurn + earAngle[0], layer + 0.000001f, face, uHead, s);

            if (hoof == 4)
            {
                DrawShadows(batch, hooves, layer + 0.0000098f, ink, s);
            }

            if (show > 0.0f)
            {
                DrawSquare(batch, view, Math.Abs(turn.Toward(0.0f)), layer, ink, show, s);
            }
        }

        /// <summary>How far each pair of legs stands out from its middle, in its own pixels, seen as it comes round.</summary>
        private const float Lateral = 11.0f;

        /// <summary>
        /// Its shadow on the ground under it, behind all of it: soft under the belly, and dark under each hoof, smaller and paler as the
        /// hoof is lifted, so it stands on the ground rather than over it.
        /// </summary>
        private void DrawShadows(SpriteBatch batch, Vector2[] hooves, float layer, Color ink, float s)
        {
            Texture2D blot = Game2x4.DropShadow;
            if (blot == null)
            {
                return;
            }

            Vector2 origin = new Vector2(blot.Width * 0.5f, blot.Height * 0.5f);
            float strength = ink.R / 255.0f;
            //--- Seen end on, its belly's shadow is round under it, not a line.
            float ac = Math.Max(0.35f, Math.Abs(turn.East(0.0f)));
            Vector2 belly = Apparent(new Vector2(turn.Along((body.Width * 0.5f) - rig["Body", "Origin"].X, Half) * s, 0.0f));
            Vector2 under = new Vector2(body.Width * s * 0.95f * ac / blot.Width, 14.0f * s / blot.Height);
            batch.Draw(blot, belly, null, Color.Black * (0.3f * strength), 0.0f, origin, under, SpriteEffects.None, layer);

            for (int i = 0; i < hooves.Length; i++)
            {
                float lifted = MathHelper.Clamp(-hooves[i].Y / (legLength * s * 0.5f), 0.0f, 1.0f);
                float k = 1.0f - (0.5f * lifted);
                Vector2 spot = Apparent(new Vector2(hooves[i].X, 0.0f));
                Vector2 size = new Vector2(26.0f * s * k / blot.Width, 7.0f * s * k / blot.Height);
                batch.Draw(blot, spot, null, Color.Black * (0.5f * (1.0f - lifted) * strength), 0.0f, origin, size, SpriteEffects.None, layer - 0.0000002f);
            }
        }
    }
}
