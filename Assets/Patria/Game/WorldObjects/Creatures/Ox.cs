using System;
using System.Collections.Generic;
using System.IO;
using System.Text.Json;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Models;
using PMGuanabo2x4.Services;
using PMGuanabo2x4.Sprites;

namespace PMGuanabo2x4.Creatures
{
    /// <summary>
    /// An ox standing in a field or at a cart's pértiga (COUNTRYSIDE_PLAN.md): a cut-out rig played live, never a loop. Every part
    /// moves about its own pivot on its own clock, each drawn at random and eased: it breathes, chews the cud in bouts, flicks an
    /// ear, swings and swishes its tail, shifts its weight, blinks; a loose one grazes and lifts its head. When he comes near its head
    /// comes up and its ears and tail go to him. It never walks off, harms him or stands in his way.
    /// TextureName is the coat's body (BP402OXBODY, BP403OXBODY): the other parts are its prefix + HEAD, JAW, EAR, TAIL, SWITCH, LID, and prefix.rig.json
    /// beside them holds their pivots. The neck pivots in the shoulder and carries the head, so a grazing ox reaches the grass. Yoke names the pair it is yoked into: their heads are held to the yoke and move together.
    /// </summary>
    public sealed class Ox : Creature
    {
        private const float Notice = 320.0f;

        private readonly Texture2D body, neck, head, jaw, ear, tail, tip, lid, yoke;
        private readonly Dictionary<string, Dictionary<string, float[]>> rig;
        private readonly Random rnd;
        private readonly int facing;
        private readonly float depth;
        private readonly float pairPhase;

        private float time;
        private float breath;
        private float breathRate = 1.0f / 3.6f;

        private bool chewing;
        private int chews;
        private float chewPhase;
        private float chewRate;
        private float chewRest;
        private float jawAngle;

        private bool grazing;
        private float headIn;
        private float headAngle;
        private float neckAngle;
        private bool alert;

        private readonly float[] earRest = { 0.0f, 0.1f };
        private readonly float[] earWant = { 0.0f, 0.1f };
        private readonly float[] earIn = { 2.0f, 3.0f };
        private readonly float[] flick = { 1.0f, 1.0f };
        private readonly float[] flickIn = { 1.5f, 2.5f };

        private float tailSwish = 10.0f;
        private float swishIn;
        private float tailAngle;
        private float tipAngle;

        private float shift;
        private float shiftWant;
        private float shiftIn;

        private float blinkIn;
        private float blinkLeft;

        public Ox(Level level, CreatureModel model)
            : base(level, model)
        {
            //--- TextureName is the body's picture, which the level preloads; the other parts and the rig are found by its prefix.
            string name = string.IsNullOrWhiteSpace(model.TextureName) ? "BP402OXBODY" : model.TextureName;
            string prefix = name.EndsWith("BODY") ? name.Substring(0, name.Length - 4) : name;
            body = Load(prefix + "BODY");
            neck = Load(prefix + "NECK");
            head = Load(prefix + "HEAD");
            jaw = Load(prefix + "JAW");
            ear = Load(prefix + "EAR");
            tail = Load(prefix + "TAIL");
            tip = Load(prefix + "SWITCH");
            lid = Load(prefix + "LID");
            rig = ReadRig(prefix, out string yokeName);
            yoke = string.IsNullOrWhiteSpace(model.Yoke) ? null : Load(yokeName ?? "BP404OXYOKE");
            facing = model.FlipX ? -1 : 1;
            depth = model.Depth > 0.0f && model.Depth < 1.0f ? model.Depth : 1.0f;

            //--- Its own clocks, seeded from its Id so a rerun is the same and two oxen side by side never move together.
            rnd = new Random((int)Fnv(Id));
            pairPhase = Fnv(model.Yoke ?? Id) % 6283 / 1000.0f;
            chewRest = Range(0.5f, 4.0f);
            headIn = Range(3.0f, 9.0f);
            swishIn = Range(2.0f, 8.0f);
            shiftIn = Range(3.0f, 10.0f);
            blinkIn = Range(1.0f, 5.0f);
            breath = Range(0.0f, MathHelper.TwoPi);
            earIn[0] = Range(1.0f, 4.0f);
            earIn[1] = Range(1.0f, 4.0f);
            flickIn[0] = Range(1.0f, 5.0f);
            flickIn[1] = Range(1.0f, 5.0f);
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

        private static Dictionary<string, Dictionary<string, float[]>> ReadRig(string prefix, out string yokeName)
        {
            yokeName = null;
            using JsonDocument doc = JsonDocument.Parse(ContentPaths.ReadText("Images", prefix + ".rig.json"));
            var parts = new Dictionary<string, Dictionary<string, float[]>>();

            foreach (JsonProperty part in doc.RootElement.GetProperty("Parts").EnumerateObject())
            {
                var points = new Dictionary<string, float[]>();
                foreach (JsonProperty p in part.Value.EnumerateObject())
                {
                    points[p.Name] = new[] { p.Value[0].GetSingle(), p.Value[1].GetSingle() };
                }
                parts[part.Name] = points;
            }

            if (doc.RootElement.TryGetProperty("Yoke", out JsonElement y))
            {
                yokeName = y.GetString();
            }

            return parts;
        }

        private Vector2 P(string part, string point)
        {
            float[] v = rig[part][point];
            return new Vector2(v[0], v[1]);
        }

        private float Range(float a, float b)
        {
            return a + ((float)rnd.NextDouble() * (b - a));
        }

        private bool Yoked { get { return yoke != null; } }

        private float S { get { return Scale * depth; } }

        public override bool Present { get { return true; } }

        public override Rectangle Body
        {
            get { return new Rectangle((int)(Root.X - (120 * S)), (int)(Root.Y - (180 * S)), (int)(240 * S), (int)(180 * S)); }
        }

        public override Rectangle Bounds
        {
            get
            {
                Vector2 at = Apparent(Vector2.Zero);
                return new Rectangle((int)(at.X - (200 * S)), (int)(at.Y - (260 * S)), (int)(400 * S), (int)(280 * S));
            }
        }

        /// <summary>A kick is nothing to it: its tail swishes and its head comes up.</summary>
        public override KickResult Kicked(int fromSide)
        {
            Startle("is kicked");
            return KickResult.Missed;
        }

        public override bool Struck(Vector2 at)
        {
            Startle("is struck by a stone");
            return true;
        }

        private void Startle(string why)
        {
            tailSwish = 0.0f;
            grazing = false;
            headIn = Range(4.0f, 8.0f);
            flick[0] = flick[1] = 0.0f;
            Trace(why + ": head up, tail swishes");
        }

        public override void Update(float elapsed, UserControlledSprite player)
        {
            if (elapsed <= 0.0f)
            {
                return;
            }

            time += elapsed;
            float dx = player.CollisionRectangle.Center.X - Root.X;
            bool near = depth >= 1.0f && Math.Abs(dx) < Notice * Scale;

            if (near != alert)
            {
                alert = near;
                Trace(alert ? "lifts its head at him, " + (int)Math.Abs(dx) + " away" : "goes back to itself");
                if (alert)
                {
                    grazing = false;
                    swishIn = Math.Min(swishIn, Range(0.2f, 1.0f));
                }
            }

            //--- Breathing: the flank swells and falls, the rate itself drifting.
            breathRate = Ease(breathRate, 1.0f / (3.4f + (0.8f * (float)Math.Sin((time * 0.07f) + pairPhase))), 0.5f, elapsed);
            breath += elapsed * MathHelper.TwoPi * breathRate;

            UpdateJaw(elapsed);
            UpdateHead(elapsed);
            UpdateEars(elapsed, dx);
            UpdateTail(elapsed);

            //--- Weight on one hind leg now and then: the whole of it back a little, held, then settled.
            shiftIn -= elapsed;
            if (shiftIn <= 0.0f)
            {
                shiftWant = shiftWant == 0.0f ? -Range(1.5f, 3.0f) : 0.0f;
                shiftIn = Range(3.0f, 11.0f);
            }
            shift = Ease(shift, shiftWant, 1.6f, elapsed);

            blinkLeft = Math.Max(0.0f, blinkLeft - elapsed);
            blinkIn -= elapsed;
            if (blinkIn <= 0.0f)
            {
                blinkLeft = 0.13f;
                blinkIn = rnd.NextDouble() < 0.2 ? 0.3f : Range(2.0f, 7.0f);
            }
        }

        private void UpdateJaw(float elapsed)
        {
            if (chewing)
            {
                float before = chewPhase;
                chewPhase += elapsed * MathHelper.TwoPi * chewRate;
                if (Math.Floor(chewPhase / MathHelper.TwoPi) > Math.Floor(before / MathHelper.TwoPi) && --chews <= 0)
                {
                    chewing = false;
                    chewRest = Range(3.0f, 9.0f);
                }
                float open = Math.Max(0.0f, (float)Math.Sin(chewPhase));
                jawAngle = 0.13f * (float)Math.Pow(open, 0.8);
            }
            else
            {
                jawAngle = Ease(jawAngle, 0.0f, 8.0f, elapsed);
                chewRest -= elapsed;
                if (chewRest <= 0.0f)
                {
                    chewing = true;
                    chews = rnd.Next(18, 41);
                    chewRate = Range(1.1f, 1.45f);
                    chewPhase = 0.0f;
                    Trace("chews the cud, " + chews + " chews");
                }
            }
        }

        private void UpdateHead(float elapsed)
        {
            float want, neckWant;

            if (Yoked)
            {
                //--- Held to the yoke: the pair can only lower it together, slowly, on the clock their yoke shares.
                neckWant = 0.04f + (0.05f * (float)Math.Sin((time * 0.23f) + pairPhase)) + (0.03f * (float)Math.Sin((time * 0.61f) + (pairPhase * 2.0f)));
                want = 0.02f * (float)Math.Sin((time * 0.4f) + pairPhase);
                if (alert)
                {
                    neckWant -= 0.04f;
                }
            }
            else
            {
                headIn -= elapsed;
                if (headIn <= 0.0f && !alert)
                {
                    grazing = !grazing;
                    headIn = grazing ? Range(6.0f, 16.0f) : Range(4.0f, 11.0f);
                    Trace(grazing ? "puts its head down to graze" : "lifts its head from the grass");
                }
                //--- Grazing, the neck goes down and the head with it, cropping; alert, both come up; else it stands at ease, stirring.
                neckWant = alert ? -0.1f : grazing ? 0.85f : 0.02f * (float)Math.Sin((time * 0.3f) + pairPhase);
                want = alert ? -0.08f : grazing ? 0.2f + (0.06f * (float)Math.Sin(time * 1.7f)) : -0.03f + (0.03f * (float)Math.Sin((time * 0.9f) + pairPhase));
            }

            neckAngle = Ease(neckAngle, neckWant, Yoked ? 1.0f : 1.1f, elapsed);
            headAngle = Ease(headAngle, want, Yoked ? 1.0f : 1.6f, elapsed);
        }

        private void UpdateEars(float elapsed, float dx)
        {
            for (int k = 0; k < 2; k++)
            {
                earIn[k] -= elapsed;
                if (earIn[k] <= 0.0f)
                {
                    earWant[k] = Range(-0.15f, 0.3f);
                    earIn[k] = Range(2.0f, 6.0f);
                }

                //--- To him: perked up and turned back when he is behind it, up when he is in front.
                float to = alert ? (dx * facing < 0 ? 0.45f : 0.3f) : earWant[k];
                earRest[k] = Ease(earRest[k], to, 3.0f, elapsed);

                flickIn[k] -= elapsed;
                if (flickIn[k] <= 0.0f)
                {
                    flick[k] = 0.0f;
                    flickIn[k] = Range(1.2f, 6.0f);
                    //--- A fly gets both ears at once, sometimes.
                    if (rnd.NextDouble() < 0.25)
                    {
                        flick[1 - k] = 0.0f;
                    }
                }
                flick[k] = Math.Min(1.0f, flick[k] + (elapsed / 0.24f));
            }
        }

        private void UpdateTail(float elapsed)
        {
            swishIn -= elapsed;
            if (swishIn <= 0.0f)
            {
                tailSwish = 0.0f;
                swishIn = alert ? Range(1.5f, 4.0f) : Range(3.0f, 11.0f);
                Trace("swishes its tail");
            }
            tailSwish += elapsed;

            //--- A slow swing, and a swish that dies away; the switch follows behind it.
            float swing = 0.07f * (float)Math.Sin((time * MathHelper.TwoPi / (3.0f + (0.6f * (float)Math.Sin(time * 0.05f)))) + pairPhase);
            float swish = 0.7f * (float)Math.Exp(-3.0f * tailSwish) * (float)Math.Sin(9.0f * tailSwish);
            tailAngle = swing + swish;
            tipAngle = Ease(tipAngle, tailAngle * 1.5f, 6.0f, elapsed);
        }

        /// <summary>A point in its own east-facing pixels, from the ground under its middle, as seen: turned for FlipX and slid for its depth.</summary>
        private Vector2 Apparent(Vector2 local)
        {
            Vector2 at = Root + new Vector2(local.X * facing, local.Y);
            if (depth >= 1.0f)
            {
                return at;
            }

            float centre = level.CameraX + (DepthProp.ViewWidth * 0.5f);
            return new Vector2((at.X * depth) + (centre * (1.0f - depth)), at.Y + (level.ParallaxY * (1.0f - depth)));
        }

        private void DrawPart(SpriteBatch batch, Texture2D texture, Vector2 local, Vector2 origin, float angle, Vector2 stretch, float layer, Color ink)
        {
            Vector2 scale = stretch * S;
            if (facing > 0)
            {
                batch.Draw(texture, Apparent(local), null, ink, angle, origin, scale, SpriteEffects.None, layer);
            }
            else
            {
                batch.Draw(texture, Apparent(local), null, ink, -angle, new Vector2(texture.Width - origin.X, origin.Y), scale, SpriteEffects.FlipHorizontally, layer);
            }
        }

        public override void Draw(SpriteBatch batch)
        {
            float s = S;
            float breathe = 1.0f + (0.007f * (float)Math.Sin(breath));

            //--- On his line it stands among the creatures; behind it, among the behind props, washed toward the haze.
            float layer = depth >= 1.0f ? 0.1462f - Own : level.BehindDepth(depth) - 0.0003f - Own;
            Color ink = Color.White;
            if (depth < 1.0f)
            {
                ink = Color.Lerp(Color.White, new Color(175, 170, 165), MathHelper.Clamp((1.0f - depth) * 5.0f, 0.0f, 0.4f));
                ink = Color.Lerp(ink, level.HazeNow, MathHelper.Clamp((1.0f - depth) * 1.2f, 0.0f, 0.85f) * level.HazeStrengthNow);
            }

            Vector2 bodyOrigin = P("Body", "Origin");
            Vector2 OnBody(Vector2 at) { Vector2 o = (at - bodyOrigin) * s; return new Vector2(o.X + (shift * s), o.Y * breathe); }
            Vector2 shoulder = OnBody(P("Body", "NeckAt"));
            Vector2 poll = shoulder + Turn((P("Neck", "HeadAt") - P("Neck", "Origin")) * s, neckAngle);
            float headTurn = neckAngle + headAngle;
            Vector2 headOrigin = P("Head", "Origin");
            Vector2 OnHead(string point) { return poll + Turn((P("Head", point) - headOrigin) * s, headTurn); }

            Vector2 tailAt = OnBody(P("Body", "TailAt"));
            Vector2 tipAt = tailAt + Turn((P("Tail", "TipAt") - P("Tail", "Origin")) * s, tailAngle);
            Vector2 one = Vector2.One;

            float e0 = earRest[0] + (0.6f * (float)Math.Sin(Math.PI * flick[0]));
            float e1 = earRest[1] + (0.6f * (float)Math.Sin(Math.PI * flick[1]));

            //--- Back to front: the far ear, the neck under the body's shoulder, the body, the tail and its switch, the jaw, the head, the near ear,
            //--- the lid, the yoke.
            DrawPart(batch, ear, OnHead("FarEarAt"), P("Ear", "Origin"), headTurn + e1, one, layer + 0.00008f, Color.Lerp(ink, Color.Black, 0.25f));
            DrawPart(batch, neck, shoulder, P("Neck", "Origin"), neckAngle, one, layer + 0.00007f, ink);
            DrawPart(batch, body, new Vector2(shift * s, 0.0f), bodyOrigin, 0.0f, new Vector2(1.0f, breathe), layer + 0.00006f, ink);
            DrawPart(batch, tail, tailAt, P("Tail", "Origin"), tailAngle, one, layer + 0.00005f, ink);
            DrawPart(batch, tip, tipAt, P("Switch", "Origin"), tipAngle, one, layer + 0.00004f, ink);
            DrawPart(batch, jaw, OnHead("JawAt"), P("Jaw", "Origin"), headTurn + jawAngle, one, layer + 0.00003f, ink);
            DrawPart(batch, head, poll, headOrigin, headTurn, one, layer + 0.00002f, ink);
            DrawPart(batch, ear, OnHead("EarAt"), P("Ear", "Origin"), headTurn + e0, one, layer + 0.00001f, ink);

            if (blinkLeft > 0.0f)
            {
                DrawPart(batch, lid, OnHead("EyeAt"), P("Lid", "Origin"), headTurn, one, layer, ink);
            }

            if (yoke != null)
            {
                DrawPart(batch, yoke, OnHead("YokeAt"), P("Yoke", "Origin"), headTurn, one, layer - 0.00001f, ink);
            }
        }
    }
}
