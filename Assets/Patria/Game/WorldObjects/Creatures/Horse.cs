using System;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;

namespace PMGuanabo2x4.Creatures
{
    /// <summary>Where a horse's parts lie in depth, in Depths.Tie steps behind the depth it is drawn at: no two alike, so none flicker.</summary>
    internal static class HorseDepth
    {
        public const int Ear = 0, Head = 2, ForeLow = 4, Fore = 6, HindLow = 8, Hind = 10, Body = 12, Neck = 14, Tail = 16;

        /// <summary>The saddle on its barrel, and the stirrup hung on its near flank before it.</summary>
        public const int Saddle = 11, Stirrup = 9;

        /// <summary>Four free steps on its far flank, behind its barrel and before its far legs: a rider's far leg, the far rein, a far shaft.</summary>
        public const int FarFlank = 18;

        public const int FarForeLow = 22, FarFore = 24, FarHindLow = 26, FarHind = 28, FarEar = 30;

        /// <summary>The steps it takes in all.</summary>
        public const int Span = 31;

        public static float At(float layer, int step)
        {
            return layer + (step * Depths.Tie);
        }
    }

    /// <summary>A horse's pictures and its Animal rig (tools/ballpen/animals.py): the same horse in harness, ridden or standing.</summary>
    internal sealed class HorseRig
    {
        /// <summary>The size it is printed at, from its rig (1.2 since 2026-12-07, beside the leaders at 1.2).</summary>
        public readonly float Scale;

        public readonly Texture2D Body, Neck, Head, Ear, Tail, Fore, Hind, ForeLow, HindLow;

        /// <summary>Seen from in front and from behind, faded in over the rig square on as it turns; null for a coat without them.</summary>
        public readonly Texture2D Front, Back;
        public readonly RigFile Rig;
        public readonly float LegLength;

        /// <summary>Where a rider's hip is, from the hooves' line under the body's pivot: his seat on the saddle's, behind the withers.</summary>
        public readonly Vector2 Saddle;

        /// <summary>The saddle and stirrup every ridden horse wears (Fabio, 2026-12-07), from the rig's SaddlePicture and StirrupPicture.</summary>
        public readonly Texture2D SaddlePicture, Stirrup;

        /// <summary>The corner of the mouth in the horses' head pictures (BP942HORSE..BP945HORSE), where the bit and the reins are.</summary>
        private static readonly Vector2 BitOnHead = new Vector2(53.0f, 36.0f);

        public HorseRig(string prefix, Func<string, Texture2D> load)
        {
            Body = load(prefix + "BODY");
            Neck = load(prefix + "NECK");
            Head = load(prefix + "HEAD");
            Ear = load(prefix + "EAR");
            Tail = load(prefix + "TAIL");
            Fore = load(prefix + "FORELEG");
            Hind = load(prefix + "HINDLEG");
            ForeLow = load(prefix + "FORELOW");
            HindLow = load(prefix + "HINDLOW");
            Rig = new RigFile(prefix);
            Front = LoadIf(load, prefix + "FRONT");
            Back = LoadIf(load, prefix + "BACK");
            Scale = Rig.Number("Scale", 1.0f);
            LegLength = Rig.From("Foreleg", "KneeAt").Length() + Rig.From("ForeLow", "FootAt").Length();
            Saddle = new Vector2(Rig.Number("Saddle.X", -22.0f), Rig.Number("Saddle.Y", -124.0f)) * Scale;
            if (Rig.Name("SaddlePicture") != null && Rig.Has("Saddle"))
            {
                SaddlePicture = load(Rig.Name("SaddlePicture"));
                Stirrup = load(Rig.Name("StirrupPicture"));
            }
        }

        private static Texture2D LoadIf(Func<string, Texture2D> load, string name)
        {
            try
            {
                return load(name);
            }
            catch (Exception)
            {
                return null;
            }
        }

        /// <summary>Half the body's length either side of its pivot, in its pixels: what a turn's u counts from its middle.</summary>
        public float Half { get { return Math.Max(Rig["Body", "Origin"].X, Body.Width - Rig["Body", "Origin"].X); } }

        /// <summary>A point of the saddle's picture in the body's pixels.</summary>
        private Vector2 OnSaddle(string point)
        {
            return Rig["Body", "SaddleAt"] + Rig.From("Saddle", point);
        }

        private float Walk { get { return Rig.Number("Walk", 62.0f); } }

        private float Run { get { return Rig.Number("Run", 380.0f); } }

        /// <summary>How far its body is down (plus) or up from standing, this moment of its step: what a rider's seat rides on.</summary>
        public float Lift(HorseGait g)
        {
            float pace = MathHelper.Clamp(g.Speed / Run, 0.0f, 1.0f);
            float moving = MathHelper.Clamp(g.Speed / (Walk * 0.5f), 0.0f, 1.0f);
            float swing = moving * (0.32f + (0.25f * pace));
            float bob = moving * (1.0f + (5.0f * pace)) * Math.Abs((float)Math.Cos(g.Gait));
            float drop = LegLength * Scale * (1.0f - (float)Math.Cos(swing * (float)Math.Sin(g.Gait)));
            return drop - bob;
        }

        /// <summary>The horse with its hooves' line at root: legs jointed and stepping by the ground covered, head on the bit, each part a
        /// step of its own behind layer (HorseDepth); come round head first by g.Turn when it has one. Leaves the bit, the withers and the
        /// saddle where they were drawn on g.</summary>
        public void Draw(SpriteBatch batch, HorseGait g, Vector2 root, float layer)
        {
            Turning turn = g.Turn ?? g.Fixed();
            float s = Scale;
            Color ink = Color.White;
            //--- Square on, its front or back picture fades in over the rig, and the rig's head, already round, fades out under it.
            float show = Front != null && Back != null && g.Turn != null ? turn.Square() : 0.0f;
            Color face = ink * (1.0f - show), farFace = Color.Lerp(ink, Color.Black, 0.3f) * (1.0f - show);
            Color far = Color.Lerp(ink, Color.Black, 0.3f);
            float pace = MathHelper.Clamp(g.Speed / Run, 0.0f, 1.0f);
            float moving = Math.Max(MathHelper.Clamp(g.Speed / (Walk * 0.5f), 0.0f, 1.0f), 0.6f * turn.Stepping);
            float swing = moving * (0.32f + (0.25f * pace));
            float a = (float)Math.Sin(g.Gait), b = (float)Math.Sin(g.Gait + Math.PI);
            float lift = Lift(g);
            float half = Half;
            Vector2 bodyOrigin = Rig["Body", "Origin"];
            float U(string point) { return (Rig["Body", point].X - bodyOrigin.X) / half; }
            Vector2 Seen(Vector2 v, float u) { return new Vector2(v.X * turn.East(u), v.Y); }
            void Part(Texture2D t, Vector2 local, Vector2 origin, float angle, int step, Color tint, float u, bool hangs = false)
            {
                DrawTurned(batch, t, origin, root + local, angle, HorseDepth.At(layer, step), tint, turn.East(u), s, hangs);
            }

            //--- A point of the body as seen: along the body bent by the turn.
            Vector2 Along(Vector2 bodyPixel) { Vector2 v = bodyPixel - bodyOrigin; return new Vector2(turn.Along(v.X, half) * s, (v.Y * s) + lift); }
            Vector2 OnBody(string point) { return Along(Rig["Body", point]); }
            Vector2 Side(Vector2 v, float lat, float u) { return new Vector2(v.X - (lat * s * turn.Toward(u)), v.Y); }
            float uNeck = Math.Min(1.0f, U("NeckAt") + 0.15f);
            Vector2 shoulder = OnBody("NeckAt");
            float neckTurn = g.Neck.Value;
            Vector2 poll = shoulder + Seen(Turn(Rig.From("Neck", "HeadAt") * s, neckTurn), uNeck);
            float headTurn = neckTurn + g.HeadNod.Value;
            Vector2 OnHead(string point) { return poll + Seen(Turn(Rig.From("Head", point) * s, headTurn), 1.0f); }
            float c = (float)Math.Cos(g.Gait);
            float liftA = moving * Math.Max(0.0f, -c), liftB = moving * Math.Max(0.0f, c);
            float foreFold = Rig.Number("ForeFold", 0.9f) * (0.6f + (0.4f * pace)), hindFold = Rig.Number("HindFold", 0.6f) * (0.6f + (0.4f * pace));

            void Leg(Texture2D upper, Texture2D lower, string part, string low, string at, float lat, float angle, float fold, int step, int lowStep, Color tint)
            {
                float u = U(at);
                Vector2 top = Side(OnBody(at), lat, u);
                Part(upper, top, Rig[part, "Origin"], angle, step, tint, u, true);
                Vector2 knee = top + Seen(Turn(Rig.From(part, "KneeAt") * s, angle), u);
                Part(lower, knee, Rig[low, "Origin"], angle + fold, lowStep, tint, u, true);
            }

            const float Lateral = 11.0f;
            Part(Ear, OnHead("FarEarAt"), Rig["Ear", "Origin"], headTurn, HorseDepth.FarEar, farFace, 1.0f);
            Leg(Hind, HindLow, "Hindleg", "HindLow", "FarHindAt", -Lateral, a * swing, hindFold * liftA, HorseDepth.FarHind, HorseDepth.FarHindLow, far);
            Leg(Fore, ForeLow, "Foreleg", "ForeLow", "FarForeAt", -Lateral, b * swing, foreFold * liftB, HorseDepth.FarFore, HorseDepth.FarForeLow, far);
            Part(Tail, OnBody("TailAt"), Rig["Tail", "Origin"], g.Tail, HorseDepth.Tail, ink, -1.0f);
            Part(Neck, shoulder, Rig["Neck", "Origin"], neckTurn, HorseDepth.Neck, face, uNeck);
            TurnedPicture.Draw(batch, Body, new Rectangle(0, 0, Body.Width, Body.Height), bodyOrigin, 1, turn, root + new Vector2(0.0f, lift), s, 0.0f, ink,
                               HorseDepth.At(layer, HorseDepth.Body), Depths.Tie * 0.4f);
            Leg(Hind, HindLow, "Hindleg", "HindLow", "HindAt", Lateral, b * swing, hindFold * liftB, HorseDepth.Hind, HorseDepth.HindLow, ink);
            Leg(Fore, ForeLow, "Foreleg", "ForeLow", "ForeAt", Lateral, a * swing, foreFold * liftA, HorseDepth.Fore, HorseDepth.ForeLow, ink);
            Part(Head, poll, Rig["Head", "Origin"], headTurn, HorseDepth.Head, face, 1.0f);
            Part(Ear, OnHead("EarAt"), Rig["Ear", "Origin"], headTurn, HorseDepth.Ear, face, 1.0f);
            //--- The bit at the corner of its mouth; square on, at the muzzle of its front picture (animals.py draws it 116 up).
            g.Bit = Vector2.Lerp(root + poll + Seen(Turn((BitOnHead - Rig["Head", "Origin"]) * s, headTurn), 1.0f), root + new Vector2(0.0f, -118.0f * s), show);
            g.Withers = root + shoulder;
            g.Saddle = root + new Vector2(Saddle.X * turn.East(0.0f), Saddle.Y + lift);
            if (g.Saddled && SaddlePicture != null)
            {
                float us = U("SaddleAt");
                Part(SaddlePicture, OnBody("SaddleAt"), Rig["Saddle", "Origin"], 0.0f, HorseDepth.Saddle, ink, us);
                g.Bar = root + Along(OnSaddle("BarAt"));
                if (!g.Footed)
                {
                    //--- No boot in it: the stirrup hangs on its leather, swinging a little to the step.
                    Vector2 hang = root + Along(OnSaddle("HangAt"));
                    hang.X += turn.East(us) * 3.0f * moving * (float)Math.Sin((g.Gait * 2.0f) - 0.6f);
                    DrawStirrup(batch, g, hang, HorseDepth.At(layer, HorseDepth.Stirrup), HorseDepth.At(layer, HorseDepth.Stirrup));
                }
            }

            if (show > 0.0f)
            {
                Texture2D view = turn.Toward(0.0f) > 0.0f ? Front : Back;
                float asn = Math.Abs(turn.Toward(0.0f));
                batch.Draw(view, root, null, ink * show, 0.0f, new Vector2(view.Width * 0.5f, view.Height - 4.0f), new Vector2(s * (0.8f + (0.2f * asn)), s),
                           SpriteEffects.None, layer - Depths.Tie);
            }
        }

        /// <summary>A part at world, seen as far round as e (1 east, -1 west): what lies along its way, or a leg down its own, shortened.</summary>
        internal static void DrawTurned(SpriteBatch batch, Texture2D texture, Vector2 origin, Vector2 world, float angle, float layer, Color ink, float e, float scale,
                                        bool hangs = false)
        {
            float ac = Math.Abs(e);
            float sa = (float)Math.Sin(angle), ca = (float)Math.Cos(angle);
            Vector2 k = new Vector2(scale);
            if (ac < 0.999f)
            {
                if (hangs)
                {
                    angle = (float)Math.Atan2(sa * ac, ca);
                    k.Y *= (float)Math.Sqrt((sa * sa * ac * ac) + (ca * ca));
                }
                else
                {
                    angle = (float)Math.Atan2(sa, ca * ac);
                    k.X *= (float)Math.Sqrt((ca * ca * ac * ac) + (sa * sa));
                }
            }
            if (e >= 0.0f)
            {
                batch.Draw(texture, world, null, ink, angle, origin, k, SpriteEffects.None, layer);
            }
            else
            {
                batch.Draw(texture, world, null, ink, -angle, new Vector2(texture.Width - origin.X, origin.Y), k, SpriteEffects.FlipHorizontally, layer);
            }
        }

        /// <summary>The stirrup's leather from the saddle's bar (drawn last on g) down to its iron, the iron's tread at tread.</summary>
        public void DrawStirrup(SpriteBatch batch, HorseGait g, Vector2 tread, float leather, float iron)
        {
            if (Stirrup == null)
            {
                return;
            }
            float s = Scale;
            Vector2 top = tread - ((Rig["Stirrup", "TreadAt"] - Rig["Stirrup", "Origin"]) * s);
            DrawRein(batch, g.Bar, top, 0.0f, 0.0f, new Color(24, 17, 12), 3.6f * s, leather);
            DrawRein(batch, g.Bar, top, 0.0f, 0.0f, new Color(120, 72, 44), 1.8f * s, leather - (Depths.Tie * 0.5f));
            DrawTurned(batch, Stirrup, Rig["Stirrup", "Origin"], top, 0.0f, iron, Color.White, (g.Turn ?? g.Fixed()).East(0.0f), s, true);
        }

        internal static void DrawPart(SpriteBatch batch, Texture2D texture, Vector2 origin, Vector2 world, float angle, float layer, Color ink, int facing, float scale)
        {
            if (facing > 0)
            {
                batch.Draw(texture, world, null, ink, angle, origin, scale, SpriteEffects.None, layer);
            }
            else
            {
                batch.Draw(texture, world, null, ink, -angle, new Vector2(texture.Width - origin.X, origin.Y), scale, SpriteEffects.FlipHorizontally, layer);
            }
        }

        internal static Vector2 Turn(Vector2 v, float radians)
        {
            float c = (float)Math.Cos(radians), s = (float)Math.Sin(radians);
            return new Vector2((v.X * c) - (v.Y * s), (v.X * s) + (v.Y * c));
        }

        /// <summary>A rein from the bit to where it is held: a leather line sagging between, swaying to the horse's step.</summary>
        internal static void DrawRein(SpriteBatch batch, Vector2 from, Vector2 to, float sag, float sway, Color ink, float width, float layer)
        {
            Texture2D line = CommonTextures.EmptyTexture4Line;
            if (line == null)
            {
                return;
            }
            const int Segments = 12;
            Vector2 prev = from;
            for (int i = 1; i <= Segments; i++)
            {
                float t = i / (float)Segments;
                Vector2 at = Vector2.Lerp(from, to, t) + new Vector2(0.0f, (sag * 4.0f * t * (1.0f - t)) + (sway * (float)Math.Sin(t * MathHelper.TwoPi)));
                Vector2 d = at - prev;
                batch.Draw(line, prev, null, ink, (float)Math.Atan2(d.Y, d.X), new Vector2(0.0f, 0.5f), new Vector2(d.Length() + 0.6f, width), SpriteEffects.None, layer);
                prev = at;
            }
        }
    }

    /// <summary>One horse's going: its way, pace and step, its head and tail; what a carriage's horse and a ridden one share.</summary>
    internal class HorseGait
    {
        public HorseRig H;
        public int Way = 1, Slot;
        public float Speed, Gait, Beat, Clock, Tail;
        //--- Its own temper: a quick horse tosses its head and swishes its tail sooner than a slow one; a quick one steps short.
        public float Quick = 1.0f, StrideK = 1.0f;
        public Spring Neck = new Spring(0.0f), HeadNod = new Spring(0.0f);
        //--- Where it was last drawn: the bit at the corner of its mouth, its withers, its saddle.
        public Vector2 Bit, Withers, Saddle, Bar;

        /// <summary>It wears the saddle (anyone riding it); Footed, a rider's boot is in the stirrup and he draws it, else it hangs.</summary>
        public bool Saddled, Footed;

        /// <summary>Its turn, head first, when it comes round on the screen (a ridden horse); null turns it at once (a carriage's, off screen).</summary>
        public Turning Turn;

        private Turning still;

        /// <summary>A turn that never turns, facing Way: what a horse with no Turn is drawn by.</summary>
        public Turning Fixed()
        {
            still ??= new Turning(Way, 0.0f);
            still.Snap(Way);
            return still;
        }

        /// <summary>Its legs to a step of the ground covered.</summary>
        public void Advance(float step)
        {
            Gait += Math.Abs(step) / (H.LegLength * 0.55f * H.Scale * StrideK);
        }

        /// <summary>Its head and tail: up and nodding to its step on the road, at ease standing (a toss now and then); slack lowers the head
        /// of one stopped in harness.</summary>
        public void Settle(float elapsed, bool atEase, float slack = 0.0f)
        {
            if (Turn != null)
            {
                Turn.Face(Way);
                Turn.Step(elapsed);
            }

            float moving = MathHelper.Clamp(Speed / 40.0f, 0.0f, 1.0f);
            Beat += elapsed * Quick * (1.0f + (0.2f * (float)Math.Sin((Clock * 0.29f) + Slot)));
            float quick = MathHelper.Lerp(1.0f, Quick, 0.5f);
            float toss = atEase ? 6.0f * Math.Max(0.0f, (float)Math.Sin((Beat * 0.45f) + Slot) - 0.9f) : 0.0f;
            float step = (float)Math.Sin(Gait * 2.0f);
            Neck.Step(atEase ? 0.35f + (0.12f * (float)Math.Sin((Beat * 0.3f) + Slot)) - toss : -0.1f + (0.06f * moving * Quick * step) + (slack * (1.0f - moving)), 1.2f * quick, 0.8f, elapsed);
            HeadNod.Step(atEase ? 0.1f - (0.5f * toss) : 0.04f * Quick * moving * step, 1.8f * quick, 0.7f, elapsed);
            Tail = 0.25f * (float)Math.Sin((Beat * (atEase ? 1.3f : 2.6f)) + Slot) * (float)Math.Max(0.0, Math.Sin((Beat * 0.21f) + Slot));
        }
    }
}
