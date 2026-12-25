using System;
using System.Collections.Generic;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Models;
using PMGuanabo2x4.Services.Events;
using PMGuanabo2x4.Services.Physics;
using PMGuanabo2x4.Sprites;

namespace PMGuanabo2x4
{
    /// <summary>
    /// One car of a pulley: two platforms on one rope over a wheel, where whichever carries more goes
    /// down and drags the other up. A moving object whose motion comes from what is standing on it
    /// rather than from a path and a timer, so carrying riders, giving way to a load and the rest are
    /// inherited exactly as the pendulum inherits them.
    /// </summary>
    /// <remarks>
    /// Only one of the two cars drives. Both running the same coupling would move the pair twice a
    /// frame and at cross purposes, so the car whose model named the other owns the arithmetic and
    /// the far car does nothing of its own.
    /// </remarks>
    public class PulleyObject : MovingObject
    {
        private readonly Level level;

        /// <summary>Where it was authored. Rise and Drop are measured from here, not from where it is.</summary>
        private readonly float home;

        private readonly float rise;
        private readonly float drop;
        private readonly float maxSpeed;
        private readonly float deadband;

        /// <summary>Pixels a second it runs back to where it was authored while balanced; zero holds.</summary>
        private readonly float settle;

        private float settleBank;

        /// <summary>What the car weighs of itself.</summary>
        private readonly float ballast;

        private readonly Vector2 wheel;

        /// <summary>Its signal at the end of its travel, and whether it has gone.</summary>
        private readonly string reaches;
        private bool reached;

        /// <summary>The far car. Set on the driver only; the far car keeps null and stays still of itself.</summary>
        private PulleyObject partner;

        /// <summary>Which way the rope last ran, so the trace says it when it changes rather than every frame.</summary>
        private int running;

        //--- Reused so asking what is standing on a car does not allocate every frame.
        private readonly List<StillObject> resting = new List<StillObject>();

        /// <summary>Pixels a second when the rope is running, when the level does not say.</summary>
        private const float DefaultSpeed = 60.0f;

        /// <summary>Load difference below which the rope is balanced and holds, when the level does not say.</summary>
        private const float DefaultDeadband = 0.3f;

        /// <summary>What the player weighs on a car. A crate's own Weight is measured against this.</summary>
        private const float PlayerWeight = 1.0f;

        public PulleyObject(Texture2D textureImage, PulleyObjectModel model, UserControlledSprite player, Level level)
            : base(textureImage, new Vector2(model.Position.X, model.Position.Y), Vector2.Zero, Point.Zero, model.Scale, player, true, level)
        {
            this.level = level;
            this.home = model.Position.Y;
            this.rise = Math.Abs(model.Rise);
            this.drop = Math.Abs(model.Drop);
            this.maxSpeed = model.Speed > 0.0f ? model.Speed : DefaultSpeed;
            this.deadband = model.Deadband > 0.0f ? model.Deadband : DefaultDeadband;
            this.settle = Math.Max(0.0f, model.Settle);
            this.ballast = Math.Max(0.0f, model.Ballast);
            this.wheel = new Vector2(model.Wheel.X, model.Wheel.Y);
            this.reaches = model.Reaches;
            this.Intent = Intent.Pulley;
        }

        /// <summary>Ties the far car on. Done after every world object is built, since a car may name one later in the file.</summary>
        public void Ropes(PulleyObject other)
        {
            this.partner = other;
        }

        /// <summary>False until the rope is freed by its RunsOn signal; the cars hold while it is.</summary>
        public bool Free { get; set; } = true;

        /// <summary>True for the car that owns the coupling, which is the only one that moves the pair.</summary>
        public bool Drives { get { return partner != null; } }

        public override void Update(GameTime gameTime)
        {
            //--- The far car is moved by its partner, and must not touch its own state either: the
            //--- world updates in file order, so a far car listed after its driver would zero the
            //--- Displacement the driver had just set and no rider on that end would be carried.
            if (partner == null)
            {
                return;
            }

            Displacement = Vector2.Zero;
            Speed = Vector2.Zero;
            partner.Displacement = Vector2.Zero;
            partner.Speed = Vector2.Zero;

            float elapsed = (float)gameTime.ElapsedGameTime.TotalSeconds;

            if (elapsed <= 0.0f || !(Free && partner.Free))
            {
                return;
            }

            float net = LoadOn(this) - LoadOn(partner);
            float wanted;

            if (Math.Abs(net) <= deadband)
            {
                //--- Balanced, it holds, or with Settle creeps back to level, so a car left high is never out of reach.
                float away = position.Y - home;

                if (settle <= 0.0f || away == 0.0f)
                {
                    Report(0, net);
                    return;
                }

                //--- Banked, since a car is rounded to whole pixels and a slow creep would round away to nothing.
                settleBank += settle * elapsed;
                float whole = (float)Math.Floor(settleBank);
                settleBank -= whole;

                if (whole == 0.0f)
                {
                    return;
                }

                wanted = -Math.Sign(away) * Math.Min(whole, Math.Abs(away));
            }
            else
            {
                settleBank = 0.0f;

                //--- Heavier side down. Scaled by the imbalance up to the rope's own limit, so one crate
                //--- against nothing runs it and one crate against a man barely creeps.
                wanted = Math.Sign(net) * Math.Min(Math.Abs(net), 2.0f) / 2.0f * maxSpeed * elapsed;
            }

            //--- However far both ends can actually go. One rope: what one end takes, the other gives.
            float step = Allowed(this, wanted);
            step = -Allowed(partner, -step);

            Report(step == 0.0f ? 0 : Math.Sign(step), net);

            if (step == 0.0f)
            {
                return;
            }

            Move(this, step, elapsed);
            Move(partner, -step, elapsed);
            Arrive(this);
            Arrive(partner);
        }

        /// <summary>A car at the end of its travel publishes its signal, the once.</summary>
        private void Arrive(PulleyObject car)
        {
            if (car.reaches == null || car.reached)
            {
                return;
            }
            float travelled = car.position.Y - car.home;
            if ((car.drop > 0.0f && travelled >= car.drop - 1.0f) || (car.rise > 0.0f && travelled <= 1.0f - car.rise))
            {
                car.reached = true;
                Game2x4.Trace?.WriteLine("    pulley " + (car.Id ?? "car") + " reaches its end: " + car.reaches);
                level.Events.Publish(car.reaches);
            }
        }

        /// <summary>Says which way the rope is running, once per change rather than once a frame.</summary>
        private void Report(int way, float net)
        {
            if (way == running || Game2x4.Trace == null)
            {
                return;
            }

            running = way;

            Game2x4.Trace.WriteLine("    pulley " + (Id ?? "car")
                + (way == 0 ? " holds" : (way > 0 ? " runs down" : " runs up"))
                + " at " + (position.Y - home).ToString("F0")
                + ", far end at " + (partner.position.Y - partner.home).ToString("F0")
                + ", net " + net.ToString("F1"));
        }

        /// <summary>How much of a wanted move this car has room for, given how far it may rise and drop.</summary>
        private static float Allowed(PulleyObject car, float wanted)
        {
            float travelled = car.position.Y - car.home;
            float low = car.drop;
            float high = -car.rise;

            float target = MathHelper.Clamp(travelled + wanted, high, low);

            return target - travelled;
        }

        private static void Move(PulleyObject car, float step, float elapsed)
        {
            Vector2 before = car.position;

            car.position.Y += step;
            car.position = new Vector2((float)Math.Round(car.position.X), (float)Math.Round(car.position.Y));

            //--- What it actually did after rounding, which is what a rider follows. Same rule the
            //--- platform keeps: read the move, never recompute it from the speed that was asked for.
            car.Displacement = car.position - before;
            car.Speed = elapsed > 0.0f ? car.Displacement / elapsed : Vector2.Zero;
        }

        /// <summary>
        /// What is standing on this car. The player counts as one and a crate counts its own Weight,
        /// so a pulley is worked by putting something heavy on the far end and riding the near one.
        /// </summary>
        private float LoadOn(PulleyObject car)
        {
            float load = car.ballast;

            if (Player != null && !Player.IsDead() && StandsOn(car, Player.CollisionRectangle))
            {
                load += PlayerWeight;
            }

            if (level == null)
            {
                return load;
            }

            Rectangle deck = car.CollisionRectangle;
            deck.Y -= 4;
            deck.Height = 8;

            level.QuerySolids(deck, resting);

            for (int i = 0; i < resting.Count; i++)
            {
                //--- Asked of what the body says it is resting on rather than of what it overlaps, so a
                //--- crate merely passing the car on its way down does not lean on the rope.
                if (resting[i] is PushableObject crate && ReferenceEquals(crate.Support, car))
                {
                    load += crate.Weight;
                }
            }

            return load;
        }

        /// <summary>True when that body's feet are on this car's deck.</summary>
        private static bool StandsOn(PulleyObject car, Rectangle body)
        {
            Rectangle deck = car.CollisionRectangle;

            return body.Right > deck.Left
                && body.Left < deck.Right
                && Math.Abs(body.Bottom - deck.Top) <= 6;
        }

        /// <summary>A car is a ledge that happens to be moving; it is never a hazard.</summary>
        public override bool HazardActive { get { return false; } }

        /// <summary>
        /// The car, and the rope running up to the wheel. Two platforms that move oppositely with
        /// nothing drawn between them read as a coincidence rather than as one machine, so the rope
        /// is drawn even though the pendulum's is not — a pendulum's arc says what holds it and a
        /// pulley's straight lift says nothing at all.
        /// </summary>
        public override void Draw(GameTime gameTime, SpriteBatch spriteBatch)
        {
            base.Draw(gameTime, spriteBatch);

            if (wheel == Vector2.Zero)
            {
                return;
            }

            DrawRope(spriteBatch, this);

            //--- Drawn by the driver for both ends, so the far car needs no wheel of its own authored.
            if (partner != null)
            {
                DrawRope(spriteBatch, partner);

                //--- Settle needs a cause on screen: a chain under each car, heavier on the end that is up.
                if (settle > 0.0f)
                {
                    DrawChain(spriteBatch, this);
                    DrawChain(spriteBatch, partner);
                }
            }
        }

        /// <summary>The floor under this car, found once: whatever ground or box lies below its middle.</summary>
        private float floor = float.NaN;

        /// <summary>Pixels between links, face-on and edge-on in turn.</summary>
        private const int LinkPitch = 7;

        /// <summary>
        /// A compensating chain, as a lift has: fixed to the floor and to the car's underside, so the
        /// higher a car goes the more chain hangs from it, and that weight is what brings the pair level.
        /// What the car is not lifting lies piled where it is fixed.
        /// </summary>
        private void DrawChain(SpriteBatch spriteBatch, PulleyObject car)
        {
            Texture2D flat = CommonTextures.EmptyTexture4Line;

            if (flat == null || float.IsNaN(car.FloorBelow()))
            {
                return;
            }

            Rectangle deck = car.CollisionRectangle;
            int x = deck.Center.X;
            int ground = (int)car.floor;
            float depth = car.DrawDepth + 0.002f;

            //--- Hanging: alternate links, the face-on one an open box and the edge-on one a bar.
            int link = 0;
            for (int y = deck.Bottom; y + LinkPitch <= ground; y += LinkPitch, link++)
            {
                if (link % 2 == 0)
                {
                    Box(spriteBatch, flat, new Rectangle(x - 3, y, 7, LinkPitch + 2), depth);
                }
                else
                {
                    spriteBatch.Draw(flat, new Rectangle(x - 1, y, 3, LinkPitch + 2), null, RopeInk, 0.0f, Vector2.Zero, SpriteEffects.None, depth);
                }
            }

            //--- Lying: the slack is how far this car sits below its highest, laid as a low heap of links.
            int highestBottom = (int)(car.home - car.rise) + deck.Height;
            int slack = Math.Max(0, deck.Bottom - highestBottom) / LinkPitch;

            for (int row = 0, laid = 0; laid < slack && row < 4; row++)
            {
                int across = Math.Min(slack - laid, 5 - row);
                int left = x - (across * LinkPitch) / 2;

                for (int i = 0; i < across; i++, laid++)
                {
                    Rectangle lying = new Rectangle(left + i * LinkPitch, ground - 4 - row * 3, LinkPitch + 2, 4);

                    if ((i + row) % 2 == 0)
                    {
                        Box(spriteBatch, flat, lying, depth);
                    }
                    else
                    {
                        spriteBatch.Draw(flat, new Rectangle(lying.X, lying.Y + 1, lying.Width, 2), null, RopeInk, 0.0f, Vector2.Zero, SpriteEffects.None, depth);
                    }
                }
            }
        }

        /// <summary>A one-pixel outline in the key ink, for a link seen face-on.</summary>
        private static void Box(SpriteBatch spriteBatch, Texture2D flat, Rectangle r, float depth)
        {
            spriteBatch.Draw(flat, new Rectangle(r.X, r.Y, r.Width, 1), null, RopeInk, 0.0f, Vector2.Zero, SpriteEffects.None, depth);
            spriteBatch.Draw(flat, new Rectangle(r.X, r.Bottom - 1, r.Width, 1), null, RopeInk, 0.0f, Vector2.Zero, SpriteEffects.None, depth);
            spriteBatch.Draw(flat, new Rectangle(r.X, r.Y, 1, r.Height), null, RopeInk, 0.0f, Vector2.Zero, SpriteEffects.None, depth);
            spriteBatch.Draw(flat, new Rectangle(r.Right - 1, r.Y, 1, r.Height), null, RopeInk, 0.0f, Vector2.Zero, SpriteEffects.None, depth);
        }

        /// <summary>Where the chain under this car is fixed, looked up the first time it is asked. NaN when nothing is below.</summary>
        private float FloorBelow()
        {
            if (!float.IsNaN(floor) || level == null)
            {
                return floor;
            }

            Rectangle deck = CollisionRectangle;
            Rectangle column = new Rectangle(deck.Center.X, deck.Bottom, 1, 1200);
            level.QuerySolids(column, resting);

            float best = float.MaxValue;

            for (int i = 0; i < resting.Count; i++)
            {
                StillObject other = resting[i];

                if (other is PulleyObject || !other.IsSolid)
                {
                    continue;
                }

                //--- The query hands back every mover in the chapter, wherever it is.
                if (!other.CollisionRectangle.Intersects(column))
                {
                    continue;
                }

                if (other is ISurfaced surfaced)
                {
                    for (int s = 0; s < surfaced.Surfaces.Count; s++)
                    {
                        if (SurfaceSolver.TryGetSurfaceY(surfaced.Surfaces[s], deck.Center.X, out float y, out _, deck.Bottom) && y >= deck.Bottom && y < best)
                        {
                            best = y;
                        }
                    }
                }
                else if (other.CollisionRectangle.Top >= deck.Bottom && other.CollisionRectangle.Top < best)
                {
                    best = other.CollisionRectangle.Top;
                }
            }

            floor = best < float.MaxValue ? best : float.NaN;
            return floor;
        }

        private void DrawRope(SpriteBatch spriteBatch, PulleyObject car)
        {
            Texture2D line = CommonTextures.EmptyTexture4Line;

            if (line == null)
            {
                return;
            }

            Rectangle deck = car.CollisionRectangle;
            Vector2 from = wheel;
            Vector2 to = new Vector2(deck.Center.X, deck.Top);
            Vector2 along = to - from;

            float angle = (float)Math.Atan2(along.Y, along.X);

            spriteBatch.Draw(line, from, null, RopeInk, angle, Vector2.Zero,
                new Vector2(along.Length(), 3.0f), SpriteEffects.None, DrawDepth + 0.001f);
        }

        /// <summary>negro #14110E, the key ink every plate is drawn in.</summary>
        private static readonly Color RopeInk = new Color(20, 17, 14);
    }
}
