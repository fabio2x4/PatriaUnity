using System;
using System.Collections.Generic;
using System.Text.Json;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Models;
using PMGuanabo2x4.Services;
using PMGuanabo2x4.Services.Combat;
using PMGuanabo2x4.Sprites;

namespace PMGuanabo2x4.Creatures
{
    /// <summary>
    /// His bee-cat (tools/drawings/beecat.py): sheets laid over one another (the body with its dangling legs, the wings), each on its own clock,
    /// the wings beating faster the faster it flies. It flies by a simple steering: each frame it is given a point and a speed, and gathers
    /// or sheds speed toward them. What it does is a queue of moves (BeeCat.Moves.cs) its mind refills: hovering by him, passing across,
    /// swooping at him, resting low after it, climbing away, reeling from a blow, leaving. A new action is one more Move and a line in Plan.
    /// Position is where it starts (its middle, out of view to fly in from); TextureName is its body sheet, BeeCatBody, whose prefix names the rest. MinX..MaxX is its
    /// stretch; it wakes when he passes WakesAtX. Harmless only passes by. Kicks, punches and stones hurt it; after Hits it leaves.
    /// Says WakeSignal as it wakes, HurtSignal at each hurt, FleeSignal as it gives up and HideSignal once gone.
    /// </summary>
    public sealed partial class BeeCat : Creature
    {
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
        private readonly Vector2 mouth;

        /// <summary>How fast it may change its velocity, and how soon before a point it starts to brake (a second's worth of speed per this).</summary>
        private const float Accel = 900.0f;
        private const float Brake = 2.2f;

        /// <summary>The draw layer: in front of the scenery and what he pushes, behind him.</summary>
        private const float DrawLayer = 0.09f;

        private readonly Queue<Move> plan = new Queue<Move>();
        private Move move;
        private Vector2 aim;
        private float cruise;
        private float accel = Accel;
        private int facing = 1;
        private bool lookLocked;
        private readonly Turning turn = new Turning(1, 0.3f, 0.45f);
        private Spring tilt = new Spring(0.0f);
        private float time;
        private float flash;
        private float flutter;
        private int hits;
        private bool awake;
        private bool gone;
        private float traceIn;
        private UserControlledSprite player;

        public BeeCat(Level level, CreatureModel model)
            : base(level, model)
        {
            string prefix = model.TextureName.EndsWith("Body") ? model.TextureName.Substring(0, model.TextureName.Length - 4) : model.TextureName;
            using JsonDocument doc = JsonDocument.Parse(ContentPaths.ReadText("Images", prefix + ".sheet.json"));
            JsonElement root = doc.RootElement;

            cell = new Point(root.GetProperty("Cell")[0].GetInt32(), root.GetProperty("Cell")[1].GetInt32());
            centre = Point2(root.GetProperty("Centre"));
            mouth = Point2(root.GetProperty("Mouth"));
            JsonElement b = root.GetProperty("Body");
            bodyBox = new Rectangle((int)b[0].GetSingle(), (int)b[1].GetSingle(), (int)b[2].GetSingle(), (int)b[3].GetSingle());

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
                rates[layer.Clock] = new Vector2(r.GetProperty("Hover").GetSingle(), r.GetProperty("Dash").GetSingle());
            }

            At = Root;
            aim = At;
            Velocity = Vector2.Zero;
            awake = model.WakesAtX <= 0.0f;
        }

        private static Vector2 Point2(JsonElement e) { return new Vector2(e[0].GetSingle(), e[1].GetSingle()); }

        //--- What the moves read and steer by.

        /// <summary>Its middle in the world.</summary>
        public Vector2 At;

        public Vector2 Velocity;

        /// <summary>Its cruising speed, world pixels a second; Pace in the level, 260 if not given.</summary>
        public float Pace { get { return model.Pace > 0.0f ? model.Pace : 260.0f; } }

        public bool Harmless { get { return model.Harmless; } }

        /// <summary>Speed as a share of a dash (Pace x Dash), 0..1, which the wings and the tilt follow.</summary>
        public float Speed01 { get { return MathHelper.Clamp(Velocity.Length() / (Pace * Swoop.Dash), 0.0f, 1.0f); } }

        public int Facing { get { return facing; } }

        /// <summary>Flies toward a point at up to that speed, braking as it nears it; a third value, if given, is how hard it may turn and speed up.</summary>
        public void Steer(Vector2 to, float speed, float acceleration = Accel)
        {
            aim = to;
            cruise = speed;
            accel = acceleration;
        }

        /// <summary>Turns to face a point and keeps facing it, whatever way it flies, until Look(null).</summary>
        public void Look(float? x)
        {
            lookLocked = x.HasValue;
            if (x.HasValue && Math.Abs(x.Value - At.X) > 8.0f)
            {
                facing = x.Value > At.X ? 1 : -1;
            }
        }

        /// <summary>Its middle's lowest height over the ground at x, so its dangling feet never go into it.</summary>
        public float Floor(float x)
        {
            float ground = level.GroundBelow(x, At.Y - 400.0f);
            float feet = (cell.Y - centre.Y) * Scale;
            return ground == float.MaxValue ? float.MaxValue : ground - feet - 6.0f;
        }

        /// <summary>The box a blow or a bite lands in, in the world.</summary>
        public override Rectangle Body
        {
            get
            {
                float s = Scale;
                float left = facing > 0 ? bodyBox.Left - centre.X : centre.X - bodyBox.Right;
                return new Rectangle((int)(At.X + (left * s)), (int)(At.Y + ((bodyBox.Top - centre.Y) * s)), (int)(bodyBox.Width * s), (int)(bodyBox.Height * s));
            }
        }

        /// <summary>The cat's mouth in the world.</summary>
        public Vector2 Mouth { get { return At + new Vector2((mouth.X - centre.X) * facing, mouth.Y - centre.Y) * Scale; } }

        public override bool Present { get { return !gone; } }

        public override Rectangle Bounds
        {
            get
            {
                float s = Scale;
                return new Rectangle((int)(At.X - (cell.X * s)), (int)(At.Y - (cell.Y * s)), (int)(cell.X * 2 * s), (int)(cell.Y * 2 * s));
            }
        }

        /// <summary>Bites him if its body touches his: true if it did.</summary>
        public bool Bite(UserControlledSprite player, int side)
        {
            if (Harmless || !Body.Intersects(player.CollisionRectangle))
            {
                return false;
            }

            Trace("bites him for " + model.Damage + " at " + (int)At.X + "," + (int)At.Y);
            player.TakeHit(new DamageInfo { Amount = model.Damage, Direction = new Vector2(side, -0.4f), Knockback = 380f, KnockUp = 220f, HitStopFrames = 4 });
            return true;
        }

        public override KickResult Kicked(int fromSide)
        {
            return Hurt(fromSide) ? KickResult.Hurt : KickResult.Missed;
        }

        /// <summary>A stone in its body hurts it as a kick does.</summary>
        public override bool Struck(Vector2 at)
        {
            return Hurt(at.X <= At.X ? 1 : -1);
        }

        private bool Hurt(int fromSide)
        {
            if (gone || !awake || move is Reel || move is Leave)
            {
                return false;
            }

            hits++;
            flash = 0.5f;
            flutter = 1.0f;
            Velocity = new Vector2(fromSide * 420.0f, -160.0f);
            AudioManager.PlayCue("Hiss");
            level.ShakeCamera(3.0f);
            Publish(model.HurtSignal);
            Trace("is hurt, " + hits + " of " + model.Hits);

            plan.Clear();
            if (hits >= model.Hits)
            {
                Publish(model.FleeSignal);
                Start(new Leave(fromSide));
            }
            else
            {
                Start(new Reel());
                plan.Enqueue(new Climb());
            }

            return true;
        }

        public override void Update(float elapsed, UserControlledSprite player)
        {
            if (elapsed <= 0.0f || gone)
            {
                return;
            }

            time += elapsed;
            this.player = player;
            Rectangle him = player.CollisionRectangle;

            if (!awake)
            {
                if (him.Center.X < model.WakesAtX)
                {
                    return;
                }

                awake = true;
                Publish(model.WakeSignal);
                Trace("wakes at " + him.Center.X);
            }

            if (move == null || move.Step(this, elapsed, player))
            {
                if (move is Leave)
                {
                    gone = true;
                    Publish(model.HideSignal);
                    Trace("is gone");
                    return;
                }

                if (plan.Count == 0)
                {
                    Plan(him);
                }

                Start(plan.Dequeue());
            }

            Fly(elapsed);
            Animate(elapsed);

            traceIn -= elapsed;
            if (traceIn <= 0.0f)
            {
                traceIn = 1.0f;
                Trace(move.Name + " at " + (int)At.X + "," + (int)At.Y + " speed " + (int)Velocity.Length());
            }
        }

        private void Start(Move next)
        {
            move = next;
            Look(null);
            move.Begin(this, player);
            Trace("starts " + move.Name + " at " + (int)At.X + "," + (int)At.Y);
        }

        /// <summary>Gathers speed toward the point it was given, never faster than asked, and slows as it comes to it; never with its feet in the ground.</summary>
        private void Fly(float elapsed)
        {
            Vector2 to = aim - At;
            float d = to.Length();
            float want = Math.Min(cruise, d * Brake);
            Vector2 wish = d > 0.5f ? to / d * want : Vector2.Zero;
            Vector2 dv = wish - Velocity;
            float most = accel * elapsed;
            if (dv.Length() > most)
            {
                dv *= most / dv.Length();
            }

            Velocity += dv;
            At += Velocity * elapsed;

            float floor = Floor(At.X);
            if (At.Y > floor)
            {
                At.Y = floor;
                Velocity.Y = Math.Min(0.0f, Velocity.Y);
            }

            if (!lookLocked && Math.Abs(Velocity.X) > 40.0f)
            {
                facing = Velocity.X > 0.0f ? 1 : -1;
            }
        }

        /// <summary>The clocks at its speed; the turn bending it round head first (Turning); the nose down as it speeds on and up as it climbs or brakes.</summary>
        private void Animate(float elapsed)
        {
            float speed = Speed01;
            flutter = Math.Max(0.0f, flutter - elapsed);
            flash = Math.Max(0.0f, flash - elapsed);

            foreach (Layer layer in layers)
            {
                Vector2 r = rates[layer.Clock];
                float hz = MathHelper.Lerp(r.X, r.Y, speed) * (1.0f + (0.5f * flutter));
                clocks[layer.Clock] = (clocks[layer.Clock] + (hz * elapsed)) % 1.0f;
            }

            turn.Face(facing);
            turn.Step(elapsed);
            float forward = Velocity.X * facing / (Pace * Swoop.Dash);
            float target = MathHelper.Clamp((0.22f * forward) + (0.16f * Velocity.Y / (Pace * Swoop.Dash)), -0.3f, 0.35f);
            tilt.Step(target, 1.4f, 0.7f, elapsed);
        }

        public override void Draw(SpriteBatch batch)
        {
            float s = Scale;
            //--- A hover bobs on its beats; flat out it holds its line.
            Vector2 at = At + new Vector2(0.0f, (float)Math.Sin(time * 5.0f) * 5.0f * (1.0f - Speed01));
            Color ink = flash > 0.0f && ((int)(flash * 16.0f) % 2 == 0) ? new Color(120, 90, 80) : Color.White;

            for (int i = 0; i < layers.Count; i++)
            {
                Layer layer = layers[i];
                float u = clocks[layer.Clock] * layer.Frames;
                int k = (int)Math.Floor(u) % layer.Frames;
                int next = (k + 1) % layer.Frames;
                float blend = u - (float)Math.Floor(u);
                float depth = DrawLayer - (i * 0.0001f);

                TurnedPicture.Draw(batch, layer.Texture, Cell(layer, k), centre, 1, turn, at, s, tilt.Value, ink, depth);
                if (blend > 0.01f)
                {
                    TurnedPicture.Draw(batch, layer.Texture, Cell(layer, next), centre, 1, turn, at, s, tilt.Value, ink * blend, depth - 0.00001f);
                }
            }
        }

        private Rectangle Cell(Layer layer, int k)
        {
            return new Rectangle((k % layer.Columns) * cell.X, (k / layer.Columns) * cell.Y, cell.X, cell.Y);
        }
    }
}
