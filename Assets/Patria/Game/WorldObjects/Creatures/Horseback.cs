using System;
using System.Text.Json;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Services;
using PMGuanabo2x4.Services.Sheets;

namespace PMGuanabo2x4.Creatures
{
    /// <summary>A leader's seated picture for riding (tools/sprites/gomez_rider.py): his hip, his rein hand, his far leg drawn apart.</summary>
    internal sealed class RiderRig
    {
        public Texture2D Picture { get; private set; }

        public Texture2D Far { get; private set; }

        public Vector2 Hip { get; private set; }

        public Vector2 Hand { get; private set; }

        private readonly string man;
        private readonly Func<string, Texture2D> load;
        private string look, file;

        /// <summary>The ball of his near foot, where the stirrup's tread goes; null in a rig baked before 2026-12-07.</summary>
        public Vector2? Foot { get; private set; }

        public float Density { get; private set; }

        /// <summary>The scale the picture is drawn at past its Density: 1, for its Tall is baked in as his walking sheet's is, so the man on
        /// the horse is the man on foot (it was 1.2 over the bake till 2026-12-07, a rider a fifth larger than he stood).</summary>
        public float Scale { get; private set; }

        public RiderRig(string prefix, Func<string, Texture2D> load)
        {
            man = prefix;
            this.load = load;
            Keep();
        }

        public Color InkOf(Color ink) => Looks.InkOf(file, ink);

        /// <summary>Puts on the look worn now, if it is in another; every draw asks. The old picture is small and goes with the level.</summary>
        public void Keep()
        {
            if (look == Looks.Current)
            {
                return;
            }

            look = Looks.Current;
            string prefix = file = Looks.Dress(man);
            Picture = load(prefix);
            using JsonDocument doc = JsonDocument.Parse(ContentPaths.ReadText("Images", prefix + ".rig.json"));
            JsonElement r = doc.RootElement;
            Vector2 P(JsonElement e) { return new Vector2(e[0].GetSingle(), e[1].GetSingle()); }
            Hip = P(r.GetProperty("Hip"));
            Hand = r.TryGetProperty("Hand", out JsonElement hand) ? P(hand) : Hip;
            Foot = r.TryGetProperty("Foot", out JsonElement foot) ? P(foot) : null;
            Density = r.GetProperty("Density").GetSingle();
            Scale = r.TryGetProperty("Scale", out JsonElement scale) ? scale.GetSingle() : 1.0f;
            Far = r.TryGetProperty("Far", out JsonElement far) ? load(far.GetString()) : null;
        }
    }

    /// <summary>
    /// A man on a horse (L13's Cerro as Gómez; anyone with a seated picture): the one way a leader rides. The horse goes where he is
    /// driven, its legs to the ground covered. He is not pinned to it: his seat rides its back on a soft spring, so he rises and settles
    /// a beat after its step, is left a little behind when it starts and thrown a little forward when it stops, and leans to it; held
    /// to a few pixels of the saddle, so the two always move as one.
    /// </summary>
    internal sealed class Horseback
    {
        public readonly HorseGait Horse;
        private readonly RiderRig rider;
        public readonly Color Tint;

        //--- Where its hooves are, under its middle; true while he is on it.
        public Vector2 Root;
        public bool Ridden;

        /// <summary>A leading man's hand, when someone leads it by the rein; null leaves the reins over its neck.</summary>
        public Vector2? Hand;

        //--- His seat off the saddle, along its way (px) and up and down (px), and his lean (radians, forward plus).
        private Spring surge = new Spring(0.0f), seat = new Spring(0.0f), lean = new Spring(0.0f);
        private float velocity, pull, against;
        private bool placed;

        //--- How far his seat may leave the saddle: a little up off it, hardly into it, a hand along it.
        private const float UpOff = 5.0f, Into = 1.0f, Along = 7.0f;

        //--- Ground covered against its way before it turns round: a jolt of his body under it is not a turn.
        private const float TurnAfter = 8.0f;

        public Horseback(HorseRig horse, RiderRig rider, Color tint)
        {
            Horse = new HorseGait { H = horse, Saddled = true, Turn = new Turning(1, 0.55f, 0.4f) };
            this.rider = rider;
            Tint = tint;
        }

        /// <summary>He rides it: the horse carried to x on the ground at feet, its step to the distance, his seat to its back.</summary>
        public void Ride(float x, float feet, float elapsed)
        {
            Ridden = true;
            Step(x, feet, elapsed);
        }

        /// <summary>Left where it is put: it stands at ease, its head down.</summary>
        public void Stand(float x, float feet, float elapsed)
        {
            Ridden = false;
            led = false;
            Step(x, feet, elapsed);
        }

        /// <summary>Led with no one on it: it walks to x, stepping to the distance as when ridden, its reins over its neck.</summary>
        public void Lead(float x, float feet, float elapsed)
        {
            Ridden = false;
            led = true;
            Step(x, feet, elapsed);
        }

        private bool led;

        private void Step(float x, float feet, float elapsed)
        {
            HorseGait g = Horse;
            g.Clock += elapsed;
            if (!placed || elapsed <= 0.0f || (!Ridden && !led))
            {
                //--- Set down where it is put: no step, no speed.
                float jump = placed ? x - Root.X : 0.0f;
                if (!placed)
                {
                    g.Turn.Snap(g.Way);
                }
                Root = new Vector2(x, feet);
                placed = true;
                velocity = 0.0f;
                g.Speed = Math.Max(0.0f, g.Speed - (elapsed * 400.0f));
                g.Advance(Math.Abs(jump) < 40.0f ? jump : 0.0f);
                g.Settle(elapsed, !Ridden || g.Speed < 1.0f);
                Sit(0.0f, elapsed);
                return;
            }

            float step = x - Root.X;
            Root = new Vector2(x, feet);
            //--- Its pace smoothed over a few frames, so one uneven frame of his body is not a lurch of the horse's.
            float raw = step / elapsed;
            float before = velocity;
            velocity = MathHelper.Lerp(velocity, raw, MathHelper.Clamp(elapsed / 0.08f, 0.0f, 1.0f));
            float accel = (velocity - before) / elapsed;
            pull = MathHelper.Lerp(pull, accel, MathHelper.Clamp(elapsed / 0.12f, 0.0f, 1.0f));
            g.Speed = Math.Abs(velocity);

            //--- It turns round only once it has gone a little the other way.
            if (step * g.Way < 0.0f)
            {
                against += Math.Abs(step);
                if (against > TurnAfter)
                {
                    g.Way = -g.Way;
                    against = 0.0f;
                    surge = new Spring(-surge.Value);
                    lean = new Spring(0.0f);
                }
            }
            else if (Math.Abs(step) > 0.01f)
            {
                against = 0.0f;
            }

            g.Advance(step);
            g.Settle(elapsed, led && g.Speed < 1.0f);
            Sit(pull * g.Way, elapsed);
        }

        /// <summary>His seat and lean after the horse's back and its pull along its way (px/s/s, plus when it speeds up).</summary>
        private void Sit(float forward, float elapsed)
        {
            HorseGait g = Horse;
            float lift = g.H.Lift(g);
            float moving = MathHelper.Clamp(g.Speed / 40.0f, 0.0f, 1.0f);
            //--- Up and down: his weight follows the back it sits on, a little late, settling with a little give.
            seat.Step(lift, 3.4f, 0.5f, elapsed);
            seat.Value = MathHelper.Clamp(seat.Value, lift - UpOff, lift + Into);
            //--- Along: a start leaves him behind, a stop carries him on, and he finds the saddle again.
            surge.Step(MathHelper.Clamp(-forward * 0.012f, -Along, Along), 2.4f, 0.65f, elapsed);
            surge.Value = MathHelper.Clamp(surge.Value, -Along, Along);
            //--- His lean: a little forward going, back as it gathers speed, forward as it pulls up, rocking with its step.
            float rock = 0.03f * moving * (float)Math.Sin((g.Gait * 2.0f) - 0.9f);
            //--- His body stops dead in a frame, so the pull is held to a few degrees either way.
            float target = (0.035f * moving) - (forward * 0.0003f) + rock;
            lean.Step(MathHelper.Clamp(target, -0.09f, 0.11f), 1.9f, 0.7f, elapsed);
        }

        /// <summary>The horse, and him on it while ridden, every part a step of its own behind front (Depths.Tie): his near rein, him, the
        /// horse, his far leg and far rein on its far flank.</summary>
        public void Draw(SpriteBatch batch, float front)
        {
            HorseGait g = Horse;
            float Tie(int n) { return front + (n * Depths.Tie); }
            const int TanRein = 0, InkRein = 1, Iron = 2, Him = 3, HorseAt = 5;
            float horse = Tie(HorseAt);
            Color tan = new Color(176, 122, 70), ink = new Color(24, 17, 12);
            float moving = MathHelper.Clamp(g.Speed / 40.0f, 0.0f, 1.0f);
            int f = g.Way;
            g.Footed = Ridden && rider.Foot.HasValue;
            g.H.Draw(batch, g, Root + new Vector2(0.0f, 4.0f), horse);
            if (!Ridden && Hand.HasValue)
            {
                //--- Led: the rein from the bit to the man's hand, a little slack, swinging to the step.
                float swing = 1.5f * (float)Math.Sin(g.Gait * 2.0f);
                HorseRig.DrawRein(batch, g.Bit, Hand.Value, 10.0f, swing, ink, 4.6f, Tie(InkRein));
                HorseRig.DrawRein(batch, g.Bit, Hand.Value, 10.0f, swing, tan, 2.4f, Tie(TanRein));
                return;
            }

            if (!Ridden)
            {
                //--- Left standing, the reins hang over its neck from the bit to the withers.
                Vector2 withers = g.Withers + new Vector2(-f * 6.0f, 4.0f);
                float hang = 1.5f * (float)Math.Sin(g.Beat * 1.1f);
                HorseRig.DrawRein(batch, g.Bit, withers, 22.0f, hang, ink, 4.6f, Tie(InkRein));
                HorseRig.DrawRein(batch, g.Bit, withers, 22.0f, hang, tan, 2.4f, Tie(TanRein));
                return;
            }

            //--- His hip on the saddle as his seat has it; the picture turned about the hip by his lean. He comes round with the horse's
            //--- saddle (e how far it faces east), never thinner than a man seen from in front.
            float e = g.Turn.East(0.0f);
            f = e >= 0.0f ? 1 : -1;
            float wide = g.Turn.Foreshorten(0.0f, 0.45f);
            Vector2 hip = Root + new Vector2(0.0f, 4.0f) + new Vector2((e * g.H.Saddle.X) + (f * surge.Value), g.H.Saddle.Y + seat.Value);
            rider.Keep();
            float k = rider.Scale / rider.Density;
            Vector2 kk = new Vector2(k * wide, k);
            float turn = f * lean.Value;
            SpriteEffects flip = f > 0 ? SpriteEffects.None : SpriteEffects.FlipHorizontally;
            Vector2 origin = f > 0 ? rider.Hip : new Vector2(rider.Picture.Width - rider.Hip.X, rider.Hip.Y);
            batch.Draw(rider.Picture, hip, null, rider.InkOf(Tint), turn, origin, kk, flip, Tie(Him));
            if (rider.Far != null)
            {
                //--- His far leg down the horse's other flank, in its shade.
                batch.Draw(rider.Far, hip, null, Color.Lerp(rider.InkOf(Tint), Color.Black, 0.3f), turn, origin, kk, flip, HorseDepth.At(horse, HorseDepth.FarFlank + 2));
            }

            if (g.Footed)
            {
                //--- His near boot in the stirrup: the iron under its ball, in front of it, the leather behind his leg up to the bar.
                Vector2 foot = hip + HorseRig.Turn(new Vector2(f * wide * (rider.Foot.Value.X - rider.Hip.X) * k, (rider.Foot.Value.Y - rider.Hip.Y) * k), turn);
                g.H.DrawStirrup(batch, g, foot + new Vector2(0.0f, 2.0f), HorseDepth.At(horse, HorseDepth.Stirrup), Tie(Iron));
            }

            //--- The reins from the bit to his fists (Fabio, 2026-12-02): they sag and swing to the horse's step, slacken and gather as its
            //--- head nods; tan leather inked at its edges, the far rein behind the neck in its shade.
            Vector2 fist = hip + HorseRig.Turn(new Vector2(f * wide * (rider.Hand.X - rider.Hip.X) * k, (rider.Hand.Y - rider.Hip.Y) * k), turn);
            float step = (float)Math.Sin(g.Gait * 2.0f);
            float sag = 15.0f + (7.0f * moving * step) + (3.0f * (1.0f - moving) * (float)Math.Sin(g.Beat * 1.3f)) + (40.0f * g.HeadNod.Value);
            float sway = (3.5f * moving * (float)Math.Sin((g.Gait * 4.0f) + 0.8f)) + (1.2f * (float)Math.Sin(g.Beat * 2.1f));
            HorseRig.DrawRein(batch, g.Bit, fist, sag, sway, ink, 5.0f, Tie(InkRein));
            HorseRig.DrawRein(batch, g.Bit, fist, sag, sway, tan, 2.6f, Tie(TanRein));
            HorseRig.DrawRein(batch, g.Bit + new Vector2(0.0f, -2.0f), fist + new Vector2(-f * 4.0f, 2.0f), sag + 2.0f, -sway, Color.Lerp(tan, Color.Black, 0.45f), 2.6f,
                              HorseDepth.At(horse, HorseDepth.FarFlank));
        }

        /// <summary>The steps of depth it takes behind front.</summary>
        public const int Span = 5 + HorseDepth.Span;
    }
}
