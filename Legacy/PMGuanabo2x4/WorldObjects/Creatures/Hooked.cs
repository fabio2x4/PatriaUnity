using System;
using System.Linq;
using System.Text.Json;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Models;
using PMGuanabo2x4.Services;
using PMGuanabo2x4.Sprites;

namespace PMGuanabo2x4.Creatures
{
    /// <summary>
    /// One of his drawings held fast at one end and struggling to get free, the first being L21's fish trunk (tools/drawings/fish.py writes it:
    /// TextureName is the picture, TextureName.hooked.json the rest). It is bent live, strip by strip of rows along its spine: arched in the
    /// picture's plane, flexed toward and away from us (the rows foreshortened), rolled about its length (narrowed), each a wave from the grip
    /// out on springs, so the far end whips behind. It fights in bursts and hangs between them, sooner and longer while he is near.
    /// A band of rows may be swapped for baked frames (the fish's fin fanning). Scenery on his plane, behind him and never in his way.
    /// Position is the picture's top left at rest.
    /// </summary>
    public sealed class Hooked : Creature
    {
        private sealed class Band
        {
            public Texture2D Texture;
            public int Row0, Row1, Frames, Columns;
            public float Period, Busy, Phase;
        }

        //--- Points along the spine that carry the motion, grip to tail; the strips between them are eased from them.
        private const int Knots = 9;

        private readonly Texture2D texture;
        private readonly int density;
        private readonly Vector2 size;
        private readonly int strip;
        private readonly float[] spine;
        private readonly float grip;
        private readonly Band[] bands;

        private readonly float arch, flex, roll, near, damping;
        private readonly Vector2 beat, fight, rest, quick;

        //--- Per knot, per motion (arch, flex, roll): where it is and how fast it moves.
        private readonly float[,] angle = new float[3, Knots];
        private readonly float[,] speed = new float[3, Knots];

        private readonly Random random;
        private bool fighting;
        private float left;
        private float strength;
        private float pace;
        private float phase;
        private float time;
        private bool sawHim;

        /// <summary>Where it stops for being far from him, as the machines do.</summary>
        private const float Wakes = 2000.0f;

        /// <summary>How far its body leaning toward us grows it: the eye's distance in game pixels.</summary>
        private const float Eye = 1400.0f;

        public Hooked(Level level, CreatureModel model)
            : base(level, model)
        {
            texture = Load(model.TextureName);
            using JsonDocument doc = JsonDocument.Parse(ContentPaths.ReadText("Images", model.TextureName + ".hooked.json"));
            JsonElement root = doc.RootElement;
            density = root.TryGetProperty("Density", out JsonElement dn) ? Math.Max(1, dn.GetInt32()) : 1;
            size = Point2(root.GetProperty("Size"));
            strip = root.GetProperty("Strip").GetInt32();
            spine = root.GetProperty("Spine").EnumerateArray().Select(e => e.GetSingle()).ToArray();
            grip = root.GetProperty("Grip").GetSingle();
            bands = root.TryGetProperty("Bands", out JsonElement bs)
                ? bs.EnumerateArray().Select(b => new Band
                {
                    Texture = Load(b.GetProperty("Texture").GetString()),
                    Row0 = b.GetProperty("Rows")[0].GetInt32(),
                    Row1 = b.GetProperty("Rows")[1].GetInt32(),
                    Frames = b.GetProperty("Frames").GetInt32(),
                    Columns = b.GetProperty("Columns").GetInt32(),
                    Period = b.GetProperty("Period").GetSingle(),
                    Busy = b.GetProperty("Busy").GetSingle(),
                }).ToArray()
                : new Band[0];

            JsonElement s = root.GetProperty("Struggle");
            arch = MathHelper.ToRadians(s.GetProperty("Arch").GetSingle());
            flex = MathHelper.ToRadians(s.GetProperty("Flex").GetSingle());
            roll = MathHelper.ToRadians(s.GetProperty("Roll").GetSingle());
            beat = Point2(s.GetProperty("Beat"));
            fight = Point2(s.GetProperty("Fight"));
            rest = Point2(s.GetProperty("Rest"));
            near = s.GetProperty("Near").GetSingle();
            quick = Point2(s.GetProperty("Quick"));
            damping = s.GetProperty("Damping").GetSingle();

            //--- The same struggle every run, for traces: seeded by its name, not by the clock.
            random = new Random(Id.Aggregate(17, (h, c) => (h * 31) + c));
            left = Between(rest) * 0.5f;
        }

        private static Vector2 Point2(JsonElement e)
        {
            return new Vector2(e[0].GetSingle(), e[1].GetSingle());
        }

        private float Between(Vector2 range)
        {
            return range.X + ((range.Y - range.X) * (float)random.NextDouble());
        }

        private Vector2 At { get { return new Vector2(model.Position.X, model.Position.Y); } }

        public override bool Present { get { return true; } }

        public override Rectangle Body { get { return Rectangle.Empty; } }

        public override bool Reached(Rectangle reach) { return false; }

        public override KickResult Kicked(int fromSide) { return KickResult.Missed; }

        public override Rectangle Bounds
        {
            get { return new Rectangle((int)At.X - 160, (int)At.Y - 120, (int)size.X + 320, (int)grip + 140); }
        }

        public override void Update(float elapsed, UserControlledSprite player)
        {
            float away = Math.Abs(player.CollisionRectangle.Center.X - (At.X + (size.X * 0.5f)));
            if (elapsed <= 0.0f || away > Wakes)
            {
                return;
            }

            time += elapsed;
            bool close = away < near;
            if (close != sawHim)
            {
                sawHim = close;
                Trace(close ? "feels him near" : "is left alone");
            }

            //--- Bursts and rests: it fights longer and rests less while he is near.
            left -= elapsed;
            if (left <= 0.0f)
            {
                fighting = !fighting;
                left = fighting ? Between(fight) * (close ? 1.4f : 1.0f) : Between(rest) * (close ? 0.45f : 1.0f);
                if (fighting)
                {
                    pace = Between(beat);
                }

                Trace(fighting ? "fights, " + pace.ToString("0.0") + " beats a second" : "hangs");
            }

            strength = Ease(strength, fighting ? 1.0f : 0.0f, fighting ? 7.0f : 2.2f, elapsed);
            phase += elapsed * MathHelper.TwoPi * MathHelper.Lerp(0.9f, pace, strength);

            for (int k = 0; k < Knots; k++)
            {
                float u = k / (float)(Knots - 1);
                //--- The head is held: nothing moves at the grip, the tail most.
                float reach = (float)Math.Pow(u, 1.4);
                float wave = phase - (2.2f * u);
                float half = (phase * 0.5f) - (1.6f * u);
                //--- Hanging, it only sways a little and breathes.
                float hang = 0.05f * (float)Math.Sin((time * MathHelper.TwoPi / 3.1f) + (u * 0.8f)) * u;
                float[] target =
                {
                    (arch * strength * reach * (float)Math.Sin(half + 0.9f)) + hang,
                    flex * strength * reach * (float)Math.Sin(wave),
                    roll * strength * u * (float)Math.Sin(half + 2.0f),
                };

                //--- Its flesh follows on a spring, slower toward the tail, so the tail whips and settles after the beat.
                float w = MathHelper.TwoPi * MathHelper.Lerp(quick.X, quick.Y, u);
                for (int m = 0; m < 3; m++)
                {
                    float a = (w * w * (target[m] - angle[m, k])) - (2.0f * damping * w * speed[m, k]);
                    speed[m, k] += a * elapsed;
                    angle[m, k] = MathHelper.Clamp(angle[m, k] + (speed[m, k] * elapsed), -1.25f, 1.25f);
                }
            }

            foreach (Band b in bands)
            {
                b.Phase = (b.Phase + (elapsed / MathHelper.Lerp(b.Period, b.Period * b.Busy, strength))) % 1.0f;
            }
        }

        /// <summary>One motion at a point s of the way from the grip to the tail, eased between its knots.</summary>
        private float Bent(int m, float u)
        {
            float x = MathHelper.Clamp(u, 0.0f, 1.0f) * (Knots - 1);
            int k = Math.Min(Knots - 2, (int)x);
            return MathHelper.Lerp(angle[m, k], angle[m, k + 1], Smooth(x - k));
        }

        public override void Draw(SpriteBatch batch)
        {
            const float layer = 0.1462f;
            float shrink = 1.0f / density;
            int count = Math.Min(spine.Length, (int)(grip / strip));
            float length = count * strip;

            //--- From the grip up: each strip stands on the one under it, turned by the arch, shortened by the flex, narrowed by the roll.
            Vector2 foot = At + new Vector2(spine[count - 1], count * strip);
            float z = 0.0f;
            for (int i = count - 1; i >= 0; i--)
            {
                float u = ((count - 1 - i) + 0.5f) * strip / length;
                float bend = Bent(0, u);
                float lean = Bent(1, u);
                float twist = Bent(2, u);
                float tall = strip * (float)Math.Cos(lean);
                float grow = Eye / (Eye - z);
                float wide = (float)Math.Cos(twist) * grow;
                float light = 1.0f - (0.22f * (1.0f - (float)Math.Cos(twist)));
                Color ink = new Color(light, light, light, 1.0f);

                //--- The strip's own rows, or a band's frame in its place.
                Band band = bands.FirstOrDefault(b => i * strip >= b.Row0 && i * strip < b.Row1);
                Vector2 origin = new Vector2(spine[i] * density, strip * density);
                Vector2 scale = new Vector2(wide * shrink, (tall + 0.35f) / strip * shrink);
                if (band == null)
                {
                    Rectangle rows = new Rectangle(0, i * strip * density, texture.Width, strip * density);
                    batch.Draw(texture, foot, rows, ink, bend, origin, scale, SpriteEffects.None, layer + 0.00002f);
                }
                else
                {
                    float f = band.Phase * band.Frames;
                    int k = (int)f % band.Frames;
                    int next = (k + 1) % band.Frames;
                    float blend = f - (float)Math.Floor(f);
                    batch.Draw(band.Texture, foot, BandRows(band, k, i), ink, bend, origin, scale, SpriteEffects.None, layer + 0.000018f);
                    if (blend > 0.01f)
                    {
                        batch.Draw(band.Texture, foot, BandRows(band, next, i), ink * blend, bend, origin, scale, SpriteEffects.None, layer + 0.000017f);
                    }
                }

                //--- The next strip up stands on this one's top, where the spine runs on.
                float shift = i > 0 ? spine[i - 1] - spine[i] : 0.0f;
                foot += Turn(new Vector2(shift * wide, -tall), bend);
                z += strip * (float)Math.Sin(lean);
            }
        }

        private Rectangle BandRows(Band band, int frame, int i)
        {
            int cw = texture.Width;
            int ch = (band.Row1 - band.Row0) * density;
            int x = (frame % band.Columns) * cw;
            int y = ((frame / band.Columns) * ch) + (((i * strip) - band.Row0) * density);
            return new Rectangle(x, y, cw, strip * density);
        }
    }
}
