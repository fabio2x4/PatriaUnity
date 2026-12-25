using System;
using System.Collections.Generic;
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
    /// One of his drawings run as a machine, the first being L1's Spider Grinding Machine (tools/drawings/animate.py writes it: TextureName is its base, prefix + Base; prefix.machine.json has the rest).
    /// Patches of the drawing play baked frames over its base, on their own clocks or set by the machine (the jaw); walkers climb its road
    /// (out of a hole when it has one) and go into it; each one it takes in it chews, opens its mouth and lets out a ball: the level's pushables named "Id ball 1".. Count,
    /// kept stowed inside until then. Walkers and balls on land are never more than Count between them: a walker sets out only for a ball inside, broken, or gone
    /// into water, and that ball is made again inside. Runs while he is within Wakes of it. Scenery on his plane, drawn behind
    /// him and never in his way; only the balls touch him. Position is the base's top left.
    /// Walkers, balls and chewing are optional: one with a Breath instead (L5's wood head) opens and shuts its jaw on that clock, letting its Smoke out while open,
    /// and may stand at a Depth behind his line, slid with the view as a depth prop is.
    /// </summary>
    public sealed partial class Machine : Creature
    {
        private enum Chew { Idle, Digest, Opening, Spitting, Closing }

        private sealed class Walker
        {
            public float S;
            public float Gait;
            public float Angle;
            public bool Started;
        }

        //--- The file, as tools/drawings/animate.py writes it.
        private sealed class PatchFile
        {
            public string Texture { get; set; }
            public float[] At { get; set; }
            public int[] Cell { get; set; }
            public int Columns { get; set; }
            public int Frames { get; set; }
            public string Drive { get; set; }
            public float Period { get; set; }
            public float Busy { get; set; }
            public int Gutter { get; set; }
        }

        private sealed class Picture
        {
            public Texture2D Texture;
            public Vector2 Origin;
            public Dictionary<string, Vector2> Points = new Dictionary<string, Vector2>();
        }

        private readonly Texture2D baseTexture;
        private readonly Vector2 size;
        private readonly List<PatchFile> patches = new List<PatchFile>();
        private readonly List<Texture2D> patchTextures = new List<Texture2D>();
        private readonly float[] phases;
        private readonly List<(Texture2D Texture, Vector2 At)> front = new List<(Texture2D, Vector2)>();
        private readonly List<(Texture2D Texture, Vector2 At)> back = new List<(Texture2D, Vector2)>();
        private readonly float foot;

        private readonly float depth;
        /// <summary>How much of the view's haze it takes at its depth: 0 for his drawing kept in its own colour.</summary>
        private readonly float haze = 1.0f;
        /// <summary>Texture pixels per game pixel of the base and the patches, so the native frame gets his pen at full detail.</summary>
        private readonly int density = 1;
        /// <summary>The creature's Scale on a machine with no walkers; one with walkers is drawn at 1.</summary>
        private readonly float look = 1.0f;
        /// <summary>A soft shadow under it where it meets the ground (game pixels from the base's top left): its middle, size, darkness.</summary>
        private readonly Vector2 shadowAt, shadowSize;
        private readonly float shadowStrength;
        private static Texture2D shade;
        private readonly float[] breath;
        private readonly Vector2 smokeAt;
        private readonly Particles.ParticleEngine_Emitter smoke;

        private readonly Picture body;
        private readonly List<Picture> legs = new List<Picture>();
        private readonly List<string> legNames = new List<string>();
        private readonly Vector2[] road;
        private readonly float[] along;
        private readonly float fadeFrom, goneAt, pace, every, swing, stride, emerge;

        private readonly Texture2D mouthBall;
        private readonly Vector2[] mouth;
        private readonly float mouthSeconds;
        private readonly float digest, open, close, idleJaw;

        private readonly List<Walker> walkers = new List<Walker>();
        private PushableObject[] balls;
        private PushableObject spitting;
        private Chew chew;
        private float clock;
        private float time;
        private float busy;
        private float jaw;
        private float sinceSpawn = 1000.0f;
        private int stomach;
        private bool woken;

        /// <summary>It runs, walkers, chewing and all, while he is within this far of it (the hole to the chin), on screen or off; further off it waits as it is.</summary>
        private const float Wakes = 2000.0f;

        /// <summary>How fast a ball rolls off east once it lands, and how fast it drifts east as it drops from the lips.</summary>
        private const float BallRoll = 280.0f;
        private const float BallDrift = 50.0f;

        public Machine(Level level, CreatureModel model)
            : base(level, model)
        {
            string prefix = model.TextureName.EndsWith("Base") ? model.TextureName.Substring(0, model.TextureName.Length - 4) : model.TextureName;
            using JsonDocument doc = JsonDocument.Parse(ContentPaths.ReadText("Images", prefix + ".machine.json"));
            JsonElement root = doc.RootElement;
            var options = new JsonSerializerOptions { PropertyNameCaseInsensitive = true };

            baseTexture = Load(root.GetProperty("Base").GetString());
            size = Point2(root.GetProperty("Size"));
            foot = root.TryGetProperty("Foot", out JsonElement f) ? f.GetSingle() : size.Y;

            foreach (JsonElement p in root.GetProperty("Patches").EnumerateArray())
            {
                PatchFile patch = JsonSerializer.Deserialize<PatchFile>(p.GetRawText(), options);
                patches.Add(patch);
                patchTextures.Add(Load(patch.Texture));
            }
            phases = new float[patches.Count];

            foreach ((string name, List<(Texture2D, Vector2)> list) in new[] { ("Front", front), ("Back", back) })
            {
                if (root.TryGetProperty(name, out JsonElement pictures))
                {
                    foreach (JsonElement e in pictures.EnumerateArray())
                    {
                        list.Add((Load(e.GetProperty("Texture").GetString()), Point2(e.GetProperty("At"))));
                    }
                }
            }

            Dictionary<string, Picture> parts = new Dictionary<string, Picture>();
            foreach (JsonProperty part in root.GetProperty("Parts").EnumerateObject())
            {
                Picture pic = new Picture { Texture = Load(part.Value.GetProperty("Texture").GetString()), Origin = Point2(part.Value.GetProperty("Origin")) };
                foreach (JsonProperty q in part.Value.EnumerateObject())
                {
                    if (q.Value.ValueKind == JsonValueKind.Array)
                    {
                        pic.Points[q.Name] = Point2(q.Value);
                    }
                }
                parts[part.Name] = pic;
            }

            depth = model.Depth > 0.0f && model.Depth < 1.0f ? model.Depth : 1.0f;
            look = root.TryGetProperty("Walker", out _) ? 1.0f : Scale;
            size *= look;
            foot *= look;

            if (root.TryGetProperty("Breath", out JsonElement b))
            {
                breath = new[] { b.GetProperty("Shut").GetSingle(), b.GetProperty("Opening").GetSingle(), b.GetProperty("Open").GetSingle(), b.GetProperty("Closing").GetSingle() };
            }

            if (root.TryGetProperty("Smoke", out JsonElement sm))
            {
                smokeAt = Point2(sm.GetProperty("At")) * look;
                smoke = level.ParticleEngineBuilder.FromModel(new EmitterModel
                {
                    Shape = ParticleShape.Smoke,
                    DurationMs = sm.GetProperty("DurationMs").GetInt32(),
                    Interval = Range(sm.GetProperty("Interval")),
                    VelocityX = Range(sm.GetProperty("VelocityX")),
                    VelocityY = Range(sm.GetProperty("VelocityY")),
                    Acceleration = Point2(sm.GetProperty("Acceleration")),
                    Drag = sm.GetProperty("Drag").GetSingle(),
                    Rotation = new RangeModel(0.0f, 360.0f),
                    RotationSpeed = Range(sm.GetProperty("RotationSpeed")),
                    Opacity = sm.GetProperty("Opacity").GetInt32(),
                    FadeIn = true,
                    FadeOut = true,
                    ScaleFrom = sm.GetProperty("ScaleFrom").GetSingle() * look,
                    ScaleTo = sm.GetProperty("ScaleTo").GetSingle() * look,
                    ScaleStartMs = sm.GetProperty("ScaleStartMs").GetInt32(),
                }, true);
                smoke.Position = At + smokeAt;
                smoke.IsEmitting = false;
            }

            haze = root.TryGetProperty("Haze", out JsonElement hz) ? hz.GetSingle() : 1.0f;
            density = root.TryGetProperty("Density", out JsonElement dn) ? Math.Max(1, dn.GetInt32()) : 1;
            if (root.TryGetProperty("Shadow", out JsonElement sh))
            {
                shadowAt = Point2(sh.GetProperty("At")) * look;
                shadowSize = Point2(sh.GetProperty("Size")) * look;
                shadowStrength = sh.GetProperty("Strength").GetSingle();
            }
            ReadMolasses(root);
            pourAt *= look;

            //--- No walkers: nothing climbs it, nothing comes out of it but its smoke.
            if (!root.TryGetProperty("Walker", out JsonElement walker))
            {
                return;
            }

            body = parts[walker.GetProperty("Body").GetString()];
            foreach (JsonElement leg in walker.GetProperty("Legs").EnumerateArray())
            {
                legNames.Add(leg.GetString());
                legs.Add(parts[leg.GetString()]);
            }
            road = walker.GetProperty("Road").EnumerateArray().Select(Point2).ToArray();
            along = new float[road.Length];
            for (int i = 1; i < road.Length; i++)
            {
                along[i] = along[i - 1] + Vector2.Distance(road[i - 1], road[i]);
            }
            fadeFrom = walker.GetProperty("FadeFrom").GetSingle();
            goneAt = walker.GetProperty("GoneAt").GetSingle();
            pace = walker.GetProperty("Speed").GetSingle();
            every = walker.GetProperty("Every").GetSingle();
            swing = walker.GetProperty("Swing").GetSingle();
            stride = walker.GetProperty("Stride").GetSingle();
            emerge = walker.TryGetProperty("Emerge", out JsonElement up) ? up.GetSingle() : 0.0f;

            JsonElement m = root.GetProperty("Mouth");
            mouthBall = Load(m.GetProperty("Texture").GetString());
            mouth = m.GetProperty("Road").EnumerateArray().Select(Point2).ToArray();
            mouthSeconds = m.GetProperty("Seconds").GetSingle();

            JsonElement c = root.GetProperty("Chew");
            digest = c.GetProperty("Digest").GetSingle();
            open = c.GetProperty("Open").GetSingle();
            close = c.GetProperty("Close").GetSingle();
            idleJaw = c.GetProperty("Idle").GetSingle();
        }

        private static Vector2 Point2(JsonElement e)
        {
            return new Vector2(e[0].GetSingle(), e[1].GetSingle());
        }

        private static RangeModel Range(JsonElement e)
        {
            return new RangeModel(e[0].GetSingle(), e[1].GetSingle());
        }

        /// <summary>Where its top left is seen: behind his line, slid with the view as a depth prop of its width is.</summary>
        private Vector2 Seen
        {
            get
            {
                if (depth >= 1.0f)
                {
                    return At;
                }

                float centre = level.CameraX + (DepthProp.ViewWidth * 0.5f) - (At.X + (size.X * 0.5f));
                return At + new Vector2(centre * (1.0f - depth), level.ParallaxY * (1.0f - depth));
            }
        }

        private Vector2 At { get { return new Vector2(model.Position.X, model.Position.Y); } }

        public override bool Present { get { return true; } }

        public override Rectangle Body { get { return Rectangle.Empty; } }

        public override bool Reached(Rectangle reach) { return false; }

        public override KickResult Kicked(int fromSide) { return KickResult.Missed; }

        public override Rectangle Bounds
        {
            get
            {
                //--- West far enough for the walkers coming in along the ground.
                float west = road == null ? -200.0f : Math.Min(0.0f, road[0].X) - 1500.0f;
                return new Rectangle((int)(At.X + west), (int)At.Y, (int)(size.X - west + 120), (int)foot + 40);
            }
        }

        /// <summary>The level's balls, stowed in its mouth the first time it runs.</summary>
        private void FindBalls()
        {
            string name = Id + " ball";
            balls = level.StillObjects.OfType<PushableObject>().Where(p => p.Id != null && p.Id.StartsWith(name)).ToArray();
            foreach (PushableObject ball in balls)
            {
                ball.Kept = true;
                ball.Stow(BallAt(ball));
            }
            Trace("keeps " + balls.Length + " balls");
        }

        /// <summary>A ball's top left so its middle is at the mouth road's end.</summary>
        private Vector2 BallAt(PushableObject ball)
        {
            Vector2 middle = At + mouth[mouth.Length - 1];
            //--- The balls are laid at Scale 1, their picture the size seen.
            return middle - (new Vector2(ball.Texture.Width, ball.Texture.Height) * 0.5f);
        }

        /// <summary>Not in the world: inside it, broken, or gone into water; the ones a walker may set out for.</summary>
        private static bool Free(PushableObject ball)
        {
            return ball.Hidden || ball.Broken || ball.InWater;
        }

        /// <summary>Free balls not yet promised to a walker on its way or to the one being chewed.</summary>
        private int Spare()
        {
            int free = balls.Count(b => Free(b) && !ReferenceEquals(b, spitting));
            return free - walkers.Count - stomach - (chew == Chew.Digest || chew == Chew.Opening ? 1 : 0);
        }

        /// <summary>The ball to let out next: one stowed inside, else one broken or in the water, made again inside.</summary>
        private PushableObject NextBall()
        {
            PushableObject ball = balls.FirstOrDefault(b => b.Hidden && !b.Broken && !b.InWater) ?? balls.FirstOrDefault(b => b.Broken) ?? balls.FirstOrDefault(b => b.InWater);
            if (ball != null)
            {
                ball.Stow(BallAt(ball));
            }

            return ball;
        }

        /// <summary>True while a ball lies where the next one would land, under the lips.</summary>
        private bool Blocked()
        {
            Vector2 lips = At + mouth[mouth.Length - 1];
            int w = mouthBall.Width;
            Rectangle spot = new Rectangle((int)(lips.X - (w * 0.5f)) - 6, (int)lips.Y, w + 40, 400);
            bool blocked = balls.Any(b => !Free(b) && b.CollisionRectangle.Intersects(spot));
            if (blocked && !held)
            {
                Trace("holds its ball: one lies under its lips");
            }

            held = blocked;
            return blocked;
        }

        private bool held;

        /// <summary>How far he is from it, the hole to the chin; nothing inside that.</summary>
        private float Away(UserControlledSprite player)
        {
            float him = player.CollisionRectangle.Center.X;
            float west = At.X + Math.Min(0.0f, road == null ? 0.0f : road[0].X);
            float east = At.X + size.X;
            return Math.Max(0.0f, Math.Max(west - him, him - east));
        }

        public override void Update(float elapsed, UserControlledSprite player)
        {
            if (elapsed <= 0.0f)
            {
                return;
            }

            if (balls == null)
            {
                FindBalls();
            }

            if (Away(player) > Wakes)
            {
                return;
            }

            time += elapsed;
            sinceSpawn += elapsed;

            if (road == null)
            {
                Breathe(elapsed);
                return;
            }

            //--- Found already at work: walkers strung along the road, as many as it has balls for.
            if (!woken)
            {
                woken = true;
                float total = along[along.Length - 1];
                foreach (float share in new[] { 0.72f, 0.4f })
                {
                    if (Spare() > 0)
                    {
                        walkers.Add(new Walker { S = total * share });
                    }
                }
                sinceSpawn = 0.0f;
                Trace("wakes with " + walkers.Count + " walkers on the road");
            }

            //--- A walker sets out while a ball is spare for it, one every few seconds: up out of its hole, or from out of the view west of the road.
            if (sinceSpawn >= every && Spare() > 0)
            {
                float startX = At.X + road[0].X;
                float edge = level.CameraX - 80.0f;
                walkers.Add(new Walker { S = emerge > 0.0f ? 0.0f : Math.Max(-1400.0f, Math.Min(0.0f, edge - startX)) });
                sinceSpawn = 0.0f;
                Trace("a walker sets out");
            }

            for (int i = walkers.Count - 1; i >= 0; i--)
            {
                Walker w = walkers[i];
                float step = pace * elapsed;
                w.S += step;
                w.Gait += step / stride * MathHelper.TwoPi * 0.5f;
                Vector2 here = Along(w.S, out float angle);
                w.Angle = w.Started ? Ease(w.Angle, angle, 12.0f, elapsed) : angle;
                w.Started = true;
                if (here.X >= goneAt && w.S > 0.0f)
                {
                    walkers.RemoveAt(i);
                    stomach++;
                    Trace("takes a walker in");
                }
            }

            UpdateChew(elapsed);

            for (int i = 0; i < patches.Count; i++)
            {
                if (patches[i].Drive == "Loop")
                {
                    float rate = MathHelper.Lerp(1.0f, patches[i].Busy > 0.0f ? patches[i].Busy : 1.0f, busy);
                    phases[i] = (phases[i] + (elapsed * rate / Math.Max(0.05f, patches[i].Period))) % 1.0f;
                }
            }
        }

        /// <summary>A machine with no walkers: its jaw shut, opening, open, closing on the Breath's clock, its smoke let out while it is open.</summary>
        private void Breathe(float elapsed)
        {
            if (breath != null)
            {
                float t = time % breath.Sum();
                float shut = breath[0], opening = breath[1], held = breath[2], closing = breath[3];
                jaw = t < shut ? 0.0f
                    : t < shut + opening ? Smooth((t - shut) / opening)
                    : t < shut + opening + held ? 1.0f
                    : 1.0f - Smooth((t - shut - opening - held) / closing);
            }

            UpdateMolasses(elapsed);

            if (smoke != null)
            {
                bool was = smoke.IsEmitting;
                smoke.IsEmitting = jaw > 0.6f;
                if (smoke.IsEmitting != was)
                {
                    Trace(smoke.IsEmitting ? "opens its mouth: smoke" : "shuts its mouth: no smoke");
                }

                smoke.Update(new GameTime(TimeSpan.Zero, Patria.Xna.Polyfills.Seconds(elapsed)));
            }

            for (int i = 0; i < patches.Count; i++)
            {
                if (patches[i].Drive == "Loop")
                {
                    phases[i] = (phases[i] + (elapsed / Math.Max(0.05f, patches[i].Period))) % 1.0f;
                }
            }
        }

        private void UpdateChew(float elapsed)
        {
            clock += elapsed;
            float rest = idleJaw * (0.5f - (0.5f * (float)Math.Cos(time * MathHelper.TwoPi / 3.2f)));
            switch (chew)
            {
                case Chew.Idle:
                    jaw = Ease(jaw, rest, 4.0f, elapsed);
                    busy = Ease(busy, 0.0f, 1.5f, elapsed);
                    if (stomach > 0)
                    {
                        stomach--;
                        chew = Chew.Digest;
                        clock = 0.0f;
                    }
                    break;

                case Chew.Digest:
                    busy = Ease(busy, 1.0f, 3.0f, elapsed);
                    jaw = Ease(jaw, rest, 4.0f, elapsed);
                    //--- It chews on while a ball lies under its lips: one let out there would land on it.
                    if (clock >= digest && !Blocked())
                    {
                        chew = Chew.Opening;
                        clock = 0.0f;
                    }
                    break;

                case Chew.Opening:
                    jaw = Ease(jaw, 1.0f, 1.0f / Math.Max(0.05f, open) * 2.5f, elapsed);
                    if (clock >= open)
                    {
                        spitting = NextBall();
                        chew = spitting != null ? Chew.Spitting : Chew.Closing;
                        clock = 0.0f;
                    }
                    break;

                case Chew.Spitting:
                    jaw = Ease(jaw, 1.0f, 8.0f, elapsed);
                    if (clock >= mouthSeconds)
                    {
                        spitting.Position = BallAt(spitting);
                        spitting.Drop(BallRoll, BallDrift);
                        Trace("lets out " + spitting.Id);
                        spitting = null;
                        chew = Chew.Closing;
                        clock = 0.0f;
                    }
                    break;

                case Chew.Closing:
                    jaw = Ease(jaw, rest, 1.0f / Math.Max(0.05f, close) * 2.5f, elapsed);
                    busy = Ease(busy, 0.0f, 1.5f, elapsed);
                    if (clock >= close)
                    {
                        chew = Chew.Idle;
                        clock = 0.0f;
                    }
                    break;
            }
        }

        /// <summary>The point on the road s along it, and the road's angle there; before the road, along the ground west of it.</summary>
        private Vector2 Along(float s, out float angle)
        {
            if (s <= 0.0f)
            {
                angle = 0.0f;
                return road[0] + new Vector2(s, 0.0f);
            }

            for (int i = 1; i < road.Length; i++)
            {
                if (s <= along[i] || i == road.Length - 1)
                {
                    Vector2 a = road[i - 1], b = road[i];
                    float len = Math.Max(0.001f, along[i] - along[i - 1]);
                    angle = (float)Math.Atan2(b.Y - a.Y, b.X - a.X);
                    return Vector2.Lerp(a, b, MathHelper.Clamp((s - along[i - 1]) / len, 0.0f, 1.5f));
                }
            }

            angle = 0.0f;
            return road[road.Length - 1];
        }

        public override void Draw(SpriteBatch batch)
        {
            float layer = depth >= 1.0f ? 0.1462f : level.BehindDepth(depth) - 0.0003f;
            Vector2 at = Seen;
            Color ink = Color.White;
            if (depth < 1.0f)
            {
                ink = Color.Lerp(ink, level.HazeNow, MathHelper.Clamp((1.0f - depth) * 1.2f, 0.0f, 0.85f) * level.HazeStrengthNow * haze);
            }

            //--- Its smoke over the face, at its depth: let out where the mouth stands, and slid with it.
            if (smoke != null)
            {
                Vector2 slide = at - At;
                foreach (Particles.Particle puff in smoke.Particles)
                {
                    batch.Draw(puff.Texture4ParticleShape, puff.Position + slide, null, puff.Color, puff.Rotation, puff.Origin, puff.Scale * puff.Stretch, SpriteEffects.None, layer - 0.00001f);
                }
            }

            DrawMolasses(batch, layer);

            //--- Back to front: the ball coming up the throat, behind the face; the base; the patches over it; the walkers; the plinth.
            if (spitting != null)
            {
                float t = Smooth(MathHelper.Clamp(clock / mouthSeconds, 0.0f, 1.0f));
                Vector2 p = Polyline(mouth, t);
                batch.Draw(mouthBall, at + p, null, Color.White, 0.0f, new Vector2(mouthBall.Width, mouthBall.Height) * 0.5f, 1.0f, SpriteEffects.None, layer + 0.00003f);
            }

            float shrink = look / density;
            Texture2D dot = shadowStrength > 0.0f ? Shade(batch.GraphicsDevice) : null;
            if (shadowStrength > 0.0f && dot != null)
            {
                //--- Two soft rounds, a wide faint one and a tight dark one at the contact, under the base.
                Vector2 c = at + shadowAt;
                batch.Draw(dot, new Rectangle((int)(c.X - shadowSize.X), (int)(c.Y - shadowSize.Y), (int)(shadowSize.X * 2.0f), (int)(shadowSize.Y * 2.0f)), null,
                    Color.Black * (shadowStrength * 0.55f), 0.0f, Vector2.Zero, SpriteEffects.None, layer + 0.000025f);
                batch.Draw(dot, new Rectangle((int)(c.X - (shadowSize.X * 0.7f)), (int)(c.Y - (shadowSize.Y * 0.45f)), (int)(shadowSize.X * 1.4f), (int)(shadowSize.Y * 0.9f)), null,
                    Color.Black * shadowStrength, 0.0f, Vector2.Zero, SpriteEffects.None, layer + 0.000024f);
            }

            batch.Draw(baseTexture, at, null, ink, 0.0f, Vector2.Zero, shrink, SpriteEffects.None, layer + 0.00002f);

            for (int i = 0; i < patches.Count; i++)
            {
                PatchFile p = patches[i];
                int n = Math.Max(1, p.Frames);
                float u;
                int k, next;
                if (p.Drive == "Loop")
                {
                    u = phases[i] * n;
                    k = (int)Math.Floor(u) % n;
                    next = (k + 1) % n;
                }
                else
                {
                    u = MathHelper.Clamp(jaw, 0.0f, 1.0f) * (n - 1);
                    k = Math.Min(n - 1, (int)Math.Floor(u));
                    next = Math.Min(n - 1, k + 1);
                }

                float blend = u - (float)Math.Floor(u);
                Vector2 where = at + (new Vector2(p.At[0], p.At[1]) * look);
                batch.Draw(patchTextures[i], where, Cell(p, k, density), ink, 0.0f, Vector2.Zero, shrink, SpriteEffects.None, layer + 0.000016f);
                if (blend > 0.01f && next != k)
                {
                    batch.Draw(patchTextures[i], where, Cell(p, next, density), ink * blend, 0.0f, Vector2.Zero, shrink, SpriteEffects.None, layer + 0.000015f);
                }
            }

            for (int i = 0; i < walkers.Count; i++)
            {
                DrawWalker(batch, at, walkers[i], layer + 0.00001f - (i * 0.0000004f));
            }

            //--- Behind the walkers, the hole's back; in front, in the file's order, the pipe, the plinth, the hole's lip.
            foreach ((Texture2D texture, Vector2 offset) in back)
            {
                batch.Draw(texture, at + (offset * look), null, Color.White, 0.0f, Vector2.Zero, look, SpriteEffects.None, layer + 0.000012f);
            }

            for (int i = 0; i < front.Count; i++)
            {
                batch.Draw(front[i].Texture, at + (front[i].At * look), null, Color.White, 0.0f, Vector2.Zero, look, SpriteEffects.None, layer + 0.000002f - (i * 0.0000002f));
            }
        }

        /// <summary>A soft round, dark in its middle and gone at its rim, premultiplied: the shadow where a machine meets the ground.</summary>
        private static Texture2D Shade(GraphicsDevice device)
        {
            if (shade != null && !shade.IsDisposed)
            {
                return shade;
            }

            const int size = 64;
            Color[] pixels = new Color[size * size];
            for (int y = 0; y < size; y++)
            {
                for (int x = 0; x < size; x++)
                {
                    float d = Vector2.Distance(new Vector2(x + 0.5f, y + 0.5f), new Vector2(size / 2.0f)) / (size / 2.0f);
                    float t = MathHelper.Clamp(1.0f - d, 0.0f, 1.0f);
                    pixels[(y * size) + x] = Color.White * (t * t * (3.0f - (2.0f * t)));
                }
            }

            shade = new Texture2D(device, size, size);
            shade.SetData(pixels);
            return shade;
        }

        private static Rectangle Cell(PatchFile p, int k, int density)
        {
            int cols = Math.Max(1, p.Columns);
            int g = p.Gutter;
            return new Rectangle((((k % cols) * (p.Cell[0] + (2 * g))) + g) * density, (((k / cols) * (p.Cell[1] + (2 * g))) + g) * density, p.Cell[0] * density, p.Cell[1] * density);
        }

        private static Vector2 Polyline(Vector2[] points, float t)
        {
            float total = 0.0f;
            for (int i = 1; i < points.Length; i++)
            {
                total += Vector2.Distance(points[i - 1], points[i]);
            }

            float s = t * total;
            for (int i = 1; i < points.Length; i++)
            {
                float len = Vector2.Distance(points[i - 1], points[i]);
                if (s <= len || i == points.Length - 1)
                {
                    return Vector2.Lerp(points[i - 1], points[i], MathHelper.Clamp(s / Math.Max(0.001f, len), 0.0f, 1.0f));
                }
                s -= len;
            }

            return points[points.Length - 1];
        }

        /// <summary>A walker on its road: the far legs, darker, behind the body, a step out of time with the near ones over it.</summary>
        private void DrawWalker(SpriteBatch batch, Vector2 at, Walker w, float layer)
        {
            Vector2 feet = at + Along(w.S, out _);
            float x = feet.X - at.X;
            float gone = MathHelper.Clamp((x - fadeFrom) / Math.Max(1.0f, goneAt - fadeFrom), 0.0f, 1.0f);
            if (gone >= 1.0f)
            {
                return;
            }

            //--- Up out of the dark of its hole, and into the dark of the neck: darker and fainter in either.
            if (emerge > 0.0f)
            {
                gone = Math.Max(gone, 1.0f - MathHelper.Clamp(w.S / emerge, 0.0f, 1.0f));
            }

            float alpha = 1.0f - gone;
            Color near = Color.Lerp(Color.White, Color.Black, 0.6f * gone) * alpha;
            Color far = Color.Lerp(Color.White, Color.Black, 0.45f + (0.4f * gone)) * alpha;
            float bob = 0.6f * Math.Abs((float)Math.Sin(w.Gait));
            Vector2 lift = Turn(new Vector2(0.0f, -bob), w.Angle);

            for (int pass = 0; pass < 2; pass++)
            {
                bool farSide = pass == 0;
                for (int k = 0; k < legs.Count; k++)
                {
                    //--- Tripod: the near legs alternate, and each far leg steps against its near one.
                    float phase = (k % 2 == 0 ? 0.0f : MathHelper.Pi) + (farSide ? MathHelper.Pi : 0.0f);
                    float legAngle = swing * (float)Math.Sin(w.Gait + phase);
                    Vector2 hip = body.Points[legNames[k]] - body.Origin + (farSide ? new Vector2(-3.0f, -2.0f) : Vector2.Zero);
                    Vector2 hipAt = feet + lift + Turn(hip, w.Angle);
                    Picture leg = legs[k];
                    batch.Draw(leg.Texture, hipAt, null, farSide ? far : near, w.Angle + legAngle, leg.Origin, 1.0f, SpriteEffects.None,
                               (farSide ? layer + 0.0000002f : layer - 0.0000001f) - (k * 0.00000003f));
                }
            }

            batch.Draw(body.Texture, feet + lift, null, near, w.Angle, body.Origin, 1.0f, SpriteEffects.None, layer);
        }
    }
}
