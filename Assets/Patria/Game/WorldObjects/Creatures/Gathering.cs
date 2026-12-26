using System;
using System.Collections.Generic;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Models;
using PMGuanabo2x4.Sprites;

namespace PMGuanabo2x4.Creatures
{
    /// <summary>
    /// People standing talking on a square (the square before L2's church, 2026-11-20): cut-out rigs played live, never a loop, as the
    /// ox is. The talk goes round: one speaks a while, his near hand making its points in beats of its own length, his head going with
    /// the words, then a pause and another takes it up. The others listen: they nod in short runs, shift their weight, put a hand to the
    /// chin now and then; after a good word they all laugh. Every one of them breathes and sways on clocks of its own, seeded by its
    /// Id, so no two move together and nothing repeats. As he walks by they fall quiet and those facing him lift their heads to him;
    /// past him, they take it up again. Harmless and out of his way: no body to stop him or to kick.
    /// Figures name each one's rig (Content/Images/prefix.rig.json, tools/ballpen/square.py), its place from Position (the ground under
    /// the group's middle) and its facing; the parts are prefix + LEGS, TORSO, HEAD, ARM, FOREARM, and a cane where the rig names one.
    /// </summary>
    public sealed class Gathering : Creature
    {
        //--- How near he comes, from the nearest of them, before they fall quiet; how far off before they talk again.
        private const float Hush = 210.0f;
        private const float Resume = 330.0f;

        private sealed class Person
        {
            public Texture2D Legs, Torso, Head, Arm, Forearm, Cane;
            public RigFile Rig;
            public Vector2 At;
            public int Facing;
            public float RestUpper, RestFore, RestFarUpper, RestFarFore, RestLean, RestForeLen, RestFarForeLen, NodScale;
            public Vector2 CaneTip;

            public Spring Lean, Sway, HeadTurn, Upper, Fore, FarUpper, FarFore, ForeLen, FarForeLen;
            public float Breath, BreathRate = 1.0f / 4.0f, BreathClock;

            //--- Weight from one foot to the other: where the hips go, how the torso answers, when next.
            public float SwayWant, LeanWant, ShiftIn;
            //--- The head's own drift, a speaker's beats with the words, a listener's runs of nods.
            public float HeadWant, HeadIn, NodPhase, NodsLeft, NodIn;
            //--- A speaker's near hand: where it is going, how fast, when the next beat comes; whether the far hand joins in.
            public float UpperWant, ForeWant, LenWant, BeatHz = 3.0f, BeatIn, FarJoins;
            //--- A listener's hand to the chin, and for how long.
            public float TouchIn, TouchLeft;
            //--- A laugh: how long ago it began, and how strong.
            public float Laughed = -1.0f, LaughStrength;
            public bool Speaking;
            public float Layer;
        }

        private readonly List<Person> people = new List<Person>();
        private readonly Random rnd;
        private float time;

        private int speaker = -1;
        private int lastSpeaker = -1;
        private float turnLeft;
        private float pause = 1.0f;
        private bool hushed;
        private float hushLeft;
        private float span;

        public Gathering(Level level, CreatureModel model)
            : base(level, model)
        {
            rnd = new Random((int)Fnv(Id));

            foreach (FigureModel f in model.Figures ?? new List<FigureModel>())
            {
                var rig = new RigFile(f.Rig);
                var p = new Person
                {
                    Legs = Load(f.Rig + "LEGS"),
                    Torso = Load(f.Rig + "TORSO"),
                    Head = Load(f.Rig + "HEAD"),
                    Arm = Load(f.Rig + "ARM"),
                    Forearm = Load(f.Rig + "FOREARM"),
                    Rig = rig,
                    At = new Vector2(f.At.X, f.At.Y),
                    Facing = f.FlipX ? -1 : 1,
                    RestUpper = rig.Number("Rest.Upper", 0.05f),
                    RestFore = rig.Number("Rest.Fore", -0.2f),
                    RestFarUpper = rig.Number("Rest.FarUpper", 0.0f),
                    RestFarFore = rig.Number("Rest.FarFore", -0.2f),
                    RestLean = rig.Number("Rest.Lean", 0.0f),
                    RestForeLen = rig.Number("Rest.ForeLen", 1.0f),
                    RestFarForeLen = rig.Number("Rest.FarForeLen", 1.0f),
                    NodScale = rig.Number("Nod", 1.0f),
                };

                string cane = rig.Name("Cane");
                if (cane != null)
                {
                    p.Cane = Load(cane);
                    p.CaneTip = new Vector2(rig.Number("CaneTip.X", 40.0f), rig.Number("CaneTip.Y", 0.0f));
                }

                p.Lean = new Spring(p.RestLean);
                p.Upper = new Spring(p.RestUpper);
                p.Fore = new Spring(p.RestFore);
                p.FarUpper = new Spring(p.RestFarUpper);
                p.FarFore = new Spring(p.RestFarFore);
                p.ForeLen = new Spring(p.RestForeLen);
                p.FarForeLen = new Spring(p.RestFarForeLen);
                p.UpperWant = p.RestUpper;
                p.ForeWant = p.RestFore;
                p.LenWant = p.RestForeLen;
                p.Breath = Range(0.0f, MathHelper.TwoPi);
                p.BreathRate = 1.0f / Range(3.4f, 4.6f);
                p.ShiftIn = Range(1.0f, 8.0f);
                p.HeadIn = Range(0.5f, 3.0f);
                p.NodIn = Range(1.0f, 6.0f);
                p.TouchIn = Range(8.0f, 30.0f);
                people.Add(p);
                span = Math.Max(span, Math.Abs(f.At.X));
            }

            //--- Back to front by where each stands on the plane, so the nearer covers the further.
            var order = new List<Person>(people);
            order.Sort((a, b) => a.At.Y.CompareTo(b.At.Y));
            for (int i = 0; i < order.Count; i++)
            {
                order[i].Layer = LayerAt(Root.Y + order[i].At.Y) - (i * 0.0000004f);
            }

            turnLeft = Range(0.5f, 2.0f);
        }

        /// <summary>The draw depth of something standing on the plane at ground y, among the creatures: the further back, the deeper.</summary>
        internal static float LayerAt(float y)
        {
            return 0.1459f - (MathHelper.Clamp(y - 420.0f, 0.0f, 320.0f) * 0.000003f);
        }

        private static uint Fnv(string text)
        {
            uint h = 2166136261;
            foreach (char c in text ?? string.Empty)
            {
                h = (h ^ c) * 16777619;
            }
            return h & 0x7FFFFFFF;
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
                int w = (int)(span + (200 * Scale));
                return new Rectangle((int)Root.X - w, (int)(Root.Y - (520 * Scale)), w * 2, (int)(600 * Scale));
            }
        }

        /// <summary>A stone knocked down near them: they stop, and look.</summary>
        public override void Hear(Vector2 at)
        {
            if (Math.Abs(at.X - Root.X) < 400.0f)
            {
                Quiet("hear a stone fall");
                hushLeft = Range(2.0f, 3.5f);
            }
        }

        private void Quiet(string why)
        {
            if (!hushed)
            {
                Trace("fall quiet: " + why);
            }

            hushed = true;
            speaker = -1;
            foreach (Person p in people)
            {
                p.Speaking = false;
            }
        }

        public override void Update(float elapsed, UserControlledSprite player)
        {
            if (elapsed <= 0.0f || people.Count == 0)
            {
                return;
            }

            time += elapsed;
            float hx = player.CollisionRectangle.Center.X;
            float near = float.MaxValue;
            foreach (Person p in people)
            {
                near = Math.Min(near, Math.Abs(hx - (Root.X + p.At.X)));
            }

            if (near < Hush)
            {
                Quiet("he comes by, " + (int)near + " away");
                hushLeft = Range(1.0f, 2.5f);
            }
            else if (hushed && near > Resume)
            {
                hushLeft -= elapsed;
                if (hushLeft <= 0.0f)
                {
                    hushed = false;
                    pause = Range(0.3f, 1.2f);
                    Trace("take up their talk again");
                }
            }

            if (!hushed)
            {
                Converse(elapsed);
            }

            for (int i = 0; i < people.Count; i++)
            {
                UpdatePerson(people[i], elapsed, hx);
            }
        }

        /// <summary>Whose turn it is: a speaker holds it a while, then a pause, and another takes it up; now and then a laugh between.</summary>
        private void Converse(float elapsed)
        {
            if (speaker >= 0)
            {
                turnLeft -= elapsed;
                if (turnLeft <= 0.0f)
                {
                    people[speaker].Speaking = false;
                    lastSpeaker = speaker;
                    speaker = -1;
                    pause = Range(0.4f, 1.8f);

                    if (people.Count > 1 && rnd.NextDouble() < 0.22)
                    {
                        Trace("laugh");
                        foreach (Person p in people)
                        {
                            p.Laughed = -Range(0.0f, 0.35f);
                            p.LaughStrength = Range(0.6f, 1.0f);
                        }
                        pause += 1.5f;
                    }
                }
                return;
            }

            pause -= elapsed;
            if (pause > 0.0f)
            {
                return;
            }

            //--- Mostly someone else; now and then the same one goes on.
            int next = rnd.Next(people.Count);
            if (next == lastSpeaker && people.Count > 1 && rnd.NextDouble() < 0.75)
            {
                next = (next + 1 + rnd.Next(people.Count - 1)) % people.Count;
            }

            speaker = next;
            people[speaker].Speaking = true;
            people[speaker].BeatIn = 0.0f;
            turnLeft = Range(2.5f, 8.5f);
        }

        private void UpdatePerson(Person p, float elapsed, float hx)
        {
            //--- Breathing, its rate drifting.
            p.BreathClock += elapsed;
            p.BreathRate = MathHelper.Lerp(p.BreathRate, 1.0f / (3.6f + (0.7f * (float)Math.Sin(p.BreathClock * 0.09f))), Math.Min(1.0f, elapsed));
            p.Breath += elapsed * MathHelper.TwoPi * (p.Speaking ? p.BreathRate * 1.3f : p.BreathRate);

            //--- The weight from one foot to the other, now and then.
            p.ShiftIn -= elapsed;
            if (p.ShiftIn <= 0.0f)
            {
                p.SwayWant = Range(-2.5f, 2.5f);
                p.LeanWant = Range(-0.025f, 0.025f);
                p.ShiftIn = Range(3.0f, 11.0f);
            }

            //--- A laugh: the head goes back, the shoulders shake, dying away over about two seconds.
            float laugh = 0.0f, shake = 0.0f;
            if (p.Laughed > -10.0f)
            {
                p.Laughed += elapsed;
                if (p.Laughed > 0.0f)
                {
                    float env = p.LaughStrength * (float)Math.Exp(-1.6f * p.Laughed) * Math.Min(1.0f, p.Laughed * 6.0f);
                    laugh = env;
                    shake = env * (float)Math.Sin(p.Laughed * 21.0f);
                    if (p.Laughed > 3.0f)
                    {
                        p.Laughed = -100.0f;
                    }
                }
            }

            bool facesHim = Math.Sign(hx - (Root.X + p.At.X)) == p.Facing;
            UpdateHead(p, elapsed, laugh, shake, facesHim);
            UpdateHands(p, elapsed, laugh);

            float lean = p.RestLean + p.LeanWant + (p.Speaking ? -0.02f : 0.0f) + (0.03f * shake) - (0.04f * laugh);
            p.Lean.Step(lean, 0.7f, 0.9f, elapsed);
            p.Sway.Step(p.SwayWant, 0.45f, 1.0f, elapsed);
        }

        private void UpdateHead(Person p, float elapsed, float laugh, float shake, bool facesHim)
        {
            p.HeadIn -= elapsed;
            if (p.HeadIn <= 0.0f)
            {
                //--- A speaker's head goes with the words, in quick small turns; a listener's drifts slowly.
                p.HeadWant = p.Speaking ? Range(-0.07f, 0.06f) : Range(-0.04f, 0.05f);
                p.HeadIn = p.Speaking ? Range(0.18f, 0.55f) : Range(1.0f, 4.0f);
            }

            float nod = 0.0f;
            if (!p.Speaking && !hushed)
            {
                p.NodIn -= elapsed;
                if (p.NodIn <= 0.0f && p.NodsLeft <= 0.0f)
                {
                    p.NodsLeft = rnd.Next(1, 4);
                    p.NodPhase = 0.0f;
                    p.NodIn = Range(2.0f, 7.0f);
                }

                if (p.NodsLeft > 0.0f)
                {
                    float before = p.NodPhase;
                    p.NodPhase += elapsed * MathHelper.TwoPi * 2.2f;
                    if (Math.Floor(p.NodPhase / MathHelper.TwoPi) > Math.Floor(before / MathHelper.TwoPi))
                    {
                        p.NodsLeft--;
                    }
                    nod = 0.1f * p.NodScale * Math.Max(0.0f, (float)Math.Sin(p.NodPhase));
                }
            }

            //--- Quiet as he passes, those facing him lift their heads to him; the others only stop.
            float look = hushed && facesHim ? -0.08f : 0.0f;
            float want = (p.HeadWant * p.NodScale) + nod + look - (0.16f * laugh) + (0.03f * shake);
            p.HeadTurn.Step(want, p.Speaking ? 2.4f : 1.6f, 0.8f, elapsed);
        }

        private void UpdateHands(Person p, float elapsed, float laugh)
        {
            float upper = p.RestUpper, fore = p.RestFore, len = p.RestForeLen;
            float farUpper = p.RestFarUpper, farFore = p.RestFarFore, farLen = p.RestFarForeLen;
            float hz = 1.4f, damping = 0.9f;

            if (p.Speaking)
            {
                p.BeatIn -= elapsed;
                if (p.BeatIn <= 0.0f)
                {
                    NextBeat(p);
                }

                upper = p.UpperWant;
                fore = p.ForeWant;
                len = p.LenWant;
                hz = p.BeatHz;
                damping = 0.62f;

                //--- Sometimes the other hand comes up too, unless it holds a cane.
                if (p.FarJoins > 0.0f && p.Cane == null)
                {
                    farUpper = MathHelper.Lerp(p.RestFarUpper, p.UpperWant * 0.7f, p.FarJoins);
                    farFore = MathHelper.Lerp(p.RestFarFore, p.ForeWant * 0.8f, p.FarJoins);
                    farLen = MathHelper.Lerp(p.RestFarForeLen, 0.9f, p.FarJoins);
                }
            }
            else
            {
                //--- A listener's hand to the chin a while, now and then.
                p.TouchIn -= elapsed;
                if (p.TouchIn <= 0.0f && p.TouchLeft <= 0.0f && !hushed)
                {
                    p.TouchLeft = Range(1.4f, 3.2f);
                    p.TouchIn = Range(12.0f, 30.0f);
                    Trace("puts a hand to the chin");
                }

                if (p.TouchLeft > 0.0f)
                {
                    p.TouchLeft -= elapsed;
                    upper = -0.42f;
                    fore = -2.25f;
                    len = 0.85f;
                    hz = 1.2f;
                }
            }

            if (laugh > 0.05f)
            {
                upper = MathHelper.Lerp(upper, -0.08f, Math.Min(1.0f, laugh * 1.5f));
                fore = MathHelper.Lerp(fore, -1.3f, Math.Min(1.0f, laugh * 1.5f));
                len = MathHelper.Lerp(len, 0.75f, Math.Min(1.0f, laugh * 1.5f));
            }

            p.Upper.Step(upper, hz, damping, elapsed);
            p.Fore.Step(fore, hz * 1.15f, damping, elapsed);
            p.ForeLen.Step(len, hz, 1.0f, elapsed);
            p.FarUpper.Step(farUpper, 1.3f, 0.9f, elapsed);
            p.FarFore.Step(farFore, 1.4f, 0.9f, elapsed);
            p.FarForeLen.Step(farLen, 1.3f, 1.0f, elapsed);
        }

        /// <summary>A speaker's next beat: an open hand, a point, a low turn of the wrist, a little stroke on the last, or the hand let fall.</summary>
        private void NextBeat(Person p)
        {
            double r = rnd.NextDouble();
            if (r < 0.36)
            {
                //--- The hand open before him, the elbow by his side.
                p.UpperWant = Range(-0.5f, -0.18f);
                p.ForeWant = Range(-1.35f, -0.8f);
            }
            else if (r < 0.44)
            {
                //--- Now and then a reach toward the other, never a straight arm.
                p.UpperWant = Range(-0.75f, -0.55f);
                p.ForeWant = Range(-0.75f, -0.4f);
            }
            else if (r < 0.68)
            {
                //--- Low, a turn of the wrist at the waist.
                p.UpperWant = Range(-0.22f, -0.02f);
                p.ForeWant = Range(-1.55f, -1.0f);
            }
            else if (r < 0.9)
            {
                //--- The stroke: the forearm dips and comes back where it was, quick.
                p.ForeWant += Range(0.15f, 0.35f) * (p.ForeWant < -0.8f ? 1.0f : -1.0f);
                p.BeatHz = Range(4.0f, 5.5f);
                p.BeatIn = Range(0.14f, 0.3f);
                return;
            }
            else
            {
                p.UpperWant = p.RestUpper;
                p.ForeWant = p.RestFore;
                p.LenWant = p.RestForeLen;
                p.BeatHz = Range(1.2f, 1.8f);
                p.BeatIn = Range(0.8f, 1.8f);
                p.FarJoins = 0.0f;
                return;
            }

            p.LenWant = Range(0.75f, 1.0f);
            p.BeatHz = Range(2.0f, 3.2f);
            p.BeatIn = Range(0.3f, 1.0f);
            p.FarJoins = rnd.NextDouble() < 0.25 ? Range(0.4f, 0.9f) : 0.0f;
        }

        private void DrawPart(SpriteBatch batch, Person p, Texture2D texture, Vector2 origin, Vector2 world, float angle, float layer, Color ink, float stretchY = 1.0f)
        {
            Vector2 scale = new Vector2(Scale, Scale * stretchY);
            if (p.Facing > 0)
            {
                batch.Draw(texture, world, null, ink, angle, origin, scale, SpriteEffects.None, layer);
            }
            else
            {
                batch.Draw(texture, world, null, ink, -angle, new Vector2(texture.Width - origin.X, origin.Y), scale, SpriteEffects.FlipHorizontally, layer);
            }
        }

        public override void Draw(SpriteBatch batch)
        {
            foreach (Person p in people)
            {
                DrawPerson(batch, p);
            }
        }

        /// <summary>The square of the world one of them fits in, a hand out or a basket on the head, and what of it is under the feet.</summary>
        private const float CastSize = 200.0f, CastUnder = 12.0f;

        public override void DrawCasts(SpriteBatch batch)
        {
            foreach (Person p in people)
            {
                Vector2 feet = Root + p.At;
                feet.X += SquareStage.Slide(feet.X, feet.Y);

                if (level.BeginCaster(new Vector2(feet.X - (CastSize * 0.5f), feet.Y + CastUnder - CastSize), CastSize, feet.Y, 1.0f))
                {
                    DrawPerson(batch, p);
                    level.EndCaster();
                }
            }
        }

        private void DrawPerson(SpriteBatch batch, Person p)
        {
            float s = Scale;
            RigFile r = p.Rig;
            Vector2 feet = Root + p.At;
            feet.X += SquareStage.Slide(feet.X, feet.Y);
            Vector2 W(Vector2 local) { return feet + new Vector2(local.X * p.Facing, local.Y); }

            float lean = p.Lean.Value;
            float breathe = 1.0f + (0.009f * (float)Math.Sin(p.Breath));
            //--- The hips shift over the feet; the torso turns about them, breathing.
            Vector2 hip = (r.From("Legs", "HipAt") * s) + new Vector2(p.Sway.Value * 0.5f, 0.0f);
            Vector2 OnTorso(string point) { Vector2 v = r.From("Torso", point) * s; return hip + Turn(new Vector2(v.X, v.Y * breathe), lean); }
            Vector2 neck = OnTorso("NeckAt");
            Vector2 shoulder = OnTorso("ShoulderAt");
            Vector2 farShoulder = OnTorso("FarShoulderAt");

            Color ink = Color.White;
            Color far = Color.Lerp(ink, Color.Black, 0.28f);
            float layer = p.Layer;

            Vector2 elbowOf(Vector2 sh, float upper) { return sh + Turn(r.From("Arm", "ElbowAt") * s, upper); }
            Vector2 handOf(Vector2 elbow, float angle, float len) { Vector2 v = r.From("Forearm", "HandAt") * s; return elbow + Turn(new Vector2(v.X, v.Y * len), angle); }

            //--- Back to front: the far arm (and the cane in its hand), the legs, the torso, the head, the near forearm, the near upper arm.
            float fu = lean + p.FarUpper.Value, ff = fu + p.FarFore.Value;
            Vector2 farElbow = elbowOf(farShoulder, fu);
            DrawPart(batch, p, p.Forearm, r["Forearm", "Origin"], W(farElbow), ff, layer + 0.00000035f, far, p.FarForeLen.Value);
            DrawPart(batch, p, p.Arm, r["Arm", "Origin"], W(farShoulder), fu, layer + 0.0000003f, far);

            if (p.Cane != null)
            {
                Vector2 tip = p.CaneTip * s;
                Vector2 grip = handOf(farElbow, ff, p.FarForeLen.Value) - (Turn(new Vector2(0.0f, 14.0f), ff) * s);
                Vector2 d = grip - tip;
                Vector2 origin = r["Cane", "Origin"];
                float length = (origin.Y - r["Cane", "KnobAt"].Y) * s;
                float angle = (float)Math.Atan2(d.X, -d.Y);
                DrawPart(batch, p, p.Cane, origin, W(tip), angle, layer + 0.00000025f, ink, d.Length() / length);
            }

            DrawPart(batch, p, p.Legs, r["Legs", "Origin"], W(Vector2.Zero), 0.0f, layer + 0.0000002f, ink);
            DrawPart(batch, p, p.Torso, r["Torso", "Origin"], W(hip), lean, layer + 0.00000015f, ink, breathe);
            DrawPart(batch, p, p.Head, r["Head", "Origin"], W(neck), lean + p.HeadTurn.Value, layer + 0.0000001f, ink);

            float nu = lean + p.Upper.Value, nf = nu + p.Fore.Value;
            Vector2 elbow = elbowOf(shoulder, nu);
            DrawPart(batch, p, p.Forearm, r["Forearm", "Origin"], W(elbow), nf, layer + 0.00000005f, ink, p.ForeLen.Value);
            DrawPart(batch, p, p.Arm, r["Arm", "Origin"], W(shoulder), nu, layer, ink);
        }
    }
}
