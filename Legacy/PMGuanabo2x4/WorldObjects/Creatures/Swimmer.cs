using System;
using System.Collections.Generic;
using System.Text.Json;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Models;
using PMGuanabo2x4.Services;
using PMGuanabo2x4.Sprites;

namespace PMGuanabo2x4.Creatures
{
    /// <summary>
    /// One of his drawings swimming, the first being his dorado (tools/drawings/dorado.py): sheets laid over one another as the bee-cat's are
    /// (the pelvic fin, the body with its tail beat), each on its own clock, beating faster the harder it swims. It cruises its stretch, now
    /// and then drives hard with its tail and glides on with the tail still, turns round at either end, and darts off when he comes near.
    /// Position is its middle at the start; MinX..MaxX its stretch (600 either way if not given); Rise how far above and below Position it
    /// ranges (60 if not given); Pace its cruising speed (110); Startle how near he comes before it darts (260; below zero never).
    /// TextureName is one of its sheets (DoradoBody), whose prefix names the rest. Harmless scenery: drawn behind him, never in his way.
    /// </summary>
    public sealed class Swimmer : Creature
    {
        private enum Stroke { Cruise, Drive, Glide, Turn, Dart }

        private sealed class Layer
        {
            public Texture2D Texture;
            public int Columns;
            public int Frames;
            public string Clock;
        }

        private readonly List<Layer> layers = new List<Layer>();
        private readonly Dictionary<string, float> clocks = new Dictionary<string, float>();
        private readonly Dictionary<string, Vector2> rates = new Dictionary<string, Vector2>();
        private readonly Point cell;
        private readonly Vector2 centre;
        private readonly Rectangle bodyBox;
        /// <summary>Which way his drawing faces: -1 west.</summary>
        private readonly int faces;
        private readonly float minX, maxX, rise, startle;
        private readonly Random random;

        /// <summary>The draw layer: in front of the scenery, behind him, as the bee-cat's.</summary>
        private const float DrawLayer = 0.09f;

        /// <summary>Speeds as shares of Pace, and how hard each stroke may change its velocity (pixels a second, a second).</summary>
        private const float DriveSpeed = 2.6f, GlideSpeed = 0.25f, TurnSpeed = 0.35f, DartSpeed = 3.2f;
        private const float CruiseAccel = 160.0f, DriveAccel = 520.0f, GlideAccel = 70.0f, DartAccel = 900.0f;

        private Vector2 at;
        private Vector2 velocity;
        private Stroke stroke = Stroke.Cruise;
        private float left;
        private float aimY;
        private int facing;
        private Turning turn;
        private float thrust;
        private float shy;
        private Spring tilt = new Spring(0.0f);
        private float time;
        private float traceIn;

        public Swimmer(Level level, CreatureModel model)
            : base(level, model)
        {
            string prefix = model.TextureName.EndsWith("Body") ? model.TextureName.Substring(0, model.TextureName.Length - 4) : model.TextureName;
            using JsonDocument doc = JsonDocument.Parse(ContentPaths.ReadText("Images", prefix + ".sheet.json"));
            JsonElement root = doc.RootElement;

            cell = new Point(root.GetProperty("Cell")[0].GetInt32(), root.GetProperty("Cell")[1].GetInt32());
            centre = new Vector2(root.GetProperty("Centre")[0].GetSingle(), root.GetProperty("Centre")[1].GetSingle());
            JsonElement b = root.GetProperty("Body");
            bodyBox = new Rectangle((int)b[0].GetSingle(), (int)b[1].GetSingle(), (int)b[2].GetSingle(), (int)b[3].GetSingle());
            faces = root.TryGetProperty("Faces", out JsonElement f) ? Math.Sign(f.GetInt32()) : 1;

            foreach (JsonElement e in root.GetProperty("Layers").EnumerateArray())
            {
                Layer layer = new Layer
                {
                    Texture = Load(e.GetProperty("Texture").GetString()),
                    Columns = e.GetProperty("Columns").GetInt32(),
                    Frames = e.GetProperty("Frames").GetInt32(),
                    Clock = e.GetProperty("Clock").GetString(),
                };
                layers.Add(layer);
                clocks[layer.Clock] = 0.0f;
                JsonElement r = root.GetProperty(layer.Clock);
                rates[layer.Clock] = new Vector2(r.GetProperty("Glide").GetSingle(), r.GetProperty("Dash").GetSingle());
            }

            at = Root;
            aimY = at.Y;
            minX = model.MinX != 0.0f || model.MaxX != 0.0f ? model.MinX : at.X - 600.0f;
            maxX = model.MinX != 0.0f || model.MaxX != 0.0f ? model.MaxX : at.X + 600.0f;
            rise = model.Rise > 0.0f ? model.Rise : 60.0f;
            startle = model.Startle == 0.0f ? 260.0f : model.Startle;
            random = new Random((int)(at.X * 7 + at.Y));
            facing = 1;
            turn = new Turning(facing, 0.55f, 0.5f, (int)at.X);
            left = 2.0f + (float)random.NextDouble() * 2.0f;
        }

        private float Pace { get { return model.Pace > 0.0f ? model.Pace : 110.0f; } }

        public override bool Present { get { return true; } }

        /// <summary>The box a blow would land in, in the world; nothing lands, but a kick at it makes it dart.</summary>
        public override Rectangle Body
        {
            get
            {
                float s = Scale;
                bool flipped = facing != faces;
                float l = flipped ? centre.X - bodyBox.Right : bodyBox.Left - centre.X;
                return new Rectangle((int)(at.X + (l * s)), (int)(at.Y + ((bodyBox.Top - centre.Y) * s)), (int)(bodyBox.Width * s), (int)(bodyBox.Height * s));
            }
        }

        public override Rectangle Bounds
        {
            get
            {
                float s = Scale;
                return new Rectangle((int)(at.X - (cell.X * s)), (int)(at.Y - (cell.Y * s)), (int)(cell.X * 2 * s), (int)(cell.Y * 2 * s));
            }
        }

        public override bool Reached(Rectangle reach) { return false; }

        public override KickResult Kicked(int fromSide)
        {
            return KickResult.Missed;
        }

        public override void Update(float elapsed, UserControlledSprite player)
        {
            if (elapsed <= 0.0f)
            {
                return;
            }

            time += elapsed;
            shy = Math.Max(0.0f, shy - elapsed);
            Rectangle him = player.CollisionRectangle;
            Think(elapsed, him);
            Swim(elapsed);
            Animate(elapsed);

            traceIn -= elapsed;
            if (traceIn <= 0.0f)
            {
                traceIn = 1.0f;
                Trace(stroke.ToString().ToLowerInvariant() + "s at " + (int)at.X + "," + (int)at.Y + " speed " + (int)velocity.Length() + " facing " + facing);
            }
        }

        private void Begin(Stroke next, float seconds)
        {
            stroke = next;
            left = seconds;
            Trace(next.ToString().ToLowerInvariant() + " at " + (int)at.X + "," + (int)at.Y);
        }

        private float Between(float a, float b)
        {
            return a + ((float)random.NextDouble() * (b - a));
        }

        /// <summary>What stroke it swims: darting from him, turning at its stretch's ends, else cruising, driving and gliding in turn.</summary>
        private void Think(float elapsed, Rectangle him)
        {
            //--- He comes near: it turns away from him if it must and darts off.
            Vector2 middle = new Vector2(him.Center.X, him.Center.Y);
            if (startle > 0.0f && shy <= 0.0f && stroke != Stroke.Dart && Vector2.Distance(middle, at) < startle + (cell.X * Scale * 0.3f))
            {
                //--- Always away from him, past its stretch's end if it must; it turns back once it has glided.
                facing = middle.X < at.X ? 1 : -1;
                aimY = MathHelper.Clamp(at.Y + (middle.Y < at.Y ? 1 : -1) * rise, Root.Y - rise, Root.Y + rise);
                shy = 3.0f;
                Begin(Stroke.Dart, Between(0.8f, 1.2f));
                return;
            }

            //--- Its stretch's end ahead: it slows and turns round.
            if (stroke != Stroke.Turn && ((facing > 0 && at.X > maxX) || (facing < 0 && at.X < minX)))
            {
                facing = -facing;
                Begin(Stroke.Turn, 0.9f);
                return;
            }

            left -= elapsed;
            if (left > 0.0f)
            {
                return;
            }

            aimY = Root.Y + Between(-rise, rise);
            switch (stroke)
            {
                case Stroke.Cruise:
                    if (random.NextDouble() < 0.55)
                    {
                        Begin(Stroke.Drive, Between(0.5f, 0.9f));
                    }
                    else
                    {
                        Begin(Stroke.Cruise, Between(2.0f, 4.0f));
                    }
                    break;
                case Stroke.Drive:
                case Stroke.Dart:
                    Begin(Stroke.Glide, Between(1.4f, 2.4f));
                    break;
                default:
                    Begin(Stroke.Cruise, Between(2.5f, 5.0f));
                    break;
            }
        }

        /// <summary>Gathers or sheds speed toward its stroke's, up or down toward its height; never with its belly in the ground.</summary>
        private void Swim(float elapsed)
        {
            float share, accel, push;
            switch (stroke)
            {
                case Stroke.Drive: share = DriveSpeed; accel = DriveAccel; push = 1.0f; break;
                case Stroke.Dart: share = DartSpeed; accel = DartAccel; push = 1.0f; break;
                case Stroke.Glide: share = GlideSpeed; accel = GlideAccel; push = 0.0f; break;
                case Stroke.Turn: share = TurnSpeed; accel = DriveAccel * 1.2f; push = 0.5f; break;
                default: share = 1.0f; accel = CruiseAccel; push = 0.35f; break;
            }

            //--- It only goes the way it faces once the turn is half done.
            float ahead = turn.Share(0.0f) >= 0.5f ? facing : 0.0f;
            Vector2 wish = new Vector2(ahead * Pace * share, MathHelper.Clamp((aimY - at.Y) * 1.2f, -Pace * 0.6f, Pace * 0.6f));
            Vector2 dv = wish - velocity;
            float most = accel * elapsed;
            if (dv.Length() > most)
            {
                dv *= most / dv.Length();
            }

            velocity += dv;
            at += velocity * elapsed;

            float ground = level.GroundBelow(at.X, at.Y - 300.0f);
            float belly = (cell.Y - centre.Y) * Scale;
            if (ground != float.MaxValue && at.Y > ground - belly)
            {
                at.Y = ground - belly;
                velocity.Y = Math.Min(0.0f, velocity.Y);
                aimY = Math.Min(aimY, at.Y - 20.0f);
            }

            thrust = Ease(thrust, push, 3.0f, elapsed);
        }

        /// <summary>The clocks at its thrust; the turn bending it round head first (Turning); its nose along the way it moves, on a spring.</summary>
        private void Animate(float elapsed)
        {
            foreach (Layer layer in layers)
            {
                Vector2 r = rates[layer.Clock];
                clocks[layer.Clock] = (clocks[layer.Clock] + (MathHelper.Lerp(r.X, r.Y, thrust) * elapsed)) % 1.0f;
            }

            turn.Face(facing);
            turn.Step(elapsed);
            float pitch = (float)Math.Atan2(velocity.Y, Math.Max(40.0f, Math.Abs(velocity.X)));
            tilt.Step(MathHelper.Clamp(pitch, -0.3f, 0.3f), 1.1f, 0.8f, elapsed);
        }

        public override void Draw(SpriteBatch batch)
        {
            float s = Scale;
            //--- A slow rise and fall while it cruises or glides.
            Vector2 where = at + new Vector2(0.0f, (float)Math.Sin(time * 1.3f) * 4.0f * (1.0f - thrust));

            for (int i = 0; i < layers.Count; i++)
            {
                Layer layer = layers[i];
                float u = clocks[layer.Clock] * layer.Frames;
                int k = (int)Math.Floor(u) % layer.Frames;
                int next = (k + 1) % layer.Frames;
                float blend = u - (float)Math.Floor(u);
                float depth = DrawLayer - (i * 0.0001f);

                TurnedPicture.Draw(batch, layer.Texture, Cell(layer, k), centre, faces, turn, where, s, tilt.Value, Color.White, depth);
                if (blend > 0.01f)
                {
                    TurnedPicture.Draw(batch, layer.Texture, Cell(layer, next), centre, faces, turn, where, s, tilt.Value, Color.White * blend, depth - 0.00001f);
                }
            }
        }

        private Rectangle Cell(Layer layer, int k)
        {
            return new Rectangle((k % layer.Columns) * cell.X, (k / layer.Columns) * cell.Y, cell.X, cell.Y);
        }
    }
}
