using System;
using System.Collections.Generic;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Models;
using PMGuanabo2x4.Services.Physics;
using PMGuanabo2x4.Sprites;

namespace PMGuanabo2x4
{
    /// <summary>A hollowed trunk on a pin through its middle (Trine 2's logs): the water in it, him and crates tip it, and it pours from its low open end.</summary>
    public sealed class TroughObject : StillObject, ISurfaced
    {
        private readonly Level level;
        private readonly Vector2 pivot;
        private readonly float maxTilt;
        private readonly float mass;
        private readonly float lean;
        private readonly float waterWeight;
        private readonly bool closedWest;
        private readonly bool closedEast;
        private readonly Texture2D near;
        private readonly Texture2D stand;
        private readonly Vector2 standPin;
        private readonly Vector2 pin;
        private readonly string knockSignal;
        private readonly string fullSignal;
        private readonly float? catchAt;
        private readonly string catchSignal;
        private bool caught;

        //--- The picture's lines about the pin, scaled: the ends, the near rim he stands on, the far rim, the channel's floor, the belly.
        private readonly float x0;
        private readonly float x1;
        private readonly float rimY;
        private readonly float farY;
        private readonly float bedY;
        private readonly float bellyY;

        //--- The water along the channel, cell by cell: what each holds, what flows to the next, how stirred it is.
        private readonly float[] volume;
        private readonly float[] flux;
        private readonly float[] churn;
        private readonly float cell;
        private float drift;
        private float clock;

        private float angle;
        private float spin;
        private float landing;
        private bool full;

        private readonly Surface outline = new Surface();

        //--- What a body stands on: the near rim alone.
        private readonly Surface deck = new Surface();
        private readonly Rectangle reach;

        /// <summary>Kilograms a square pixel of the side section of water weighs: the unit the springs' Flow is counted in.</summary>
        public const float Density = 0.13f;

        /// <summary>What he weighs, and what a crate's Weight of 1 weighs, in the same kilograms.</summary>
        public const float PlayerKilograms = 70.0f;

        private const float Gravity = 1500.0f;

        /// <summary>Fraction of the swing lost each second to the pin.</summary>
        private const float Damping = 1.4f;

        /// <summary>Angular pull below which a still trunk stays put: the pin's friction.</summary>
        private const float Stick = 0.3f;

        /// <summary>How much of the speed it keeps, turned back, when it hits a stop.</summary>
        private const float Bounce = 0.18f;

        /// <summary>Speed of an end hitting its stop, in pixels a second, that counts as a knock.</summary>
        private const float KnockSpeed = 90.0f;

        private const int SubSteps = 4;

        /// <summary>Darcy friction of the hollowed trunk's bed: how much it holds back water running down it.</summary>
        private const float BarkFriction = 0.4f;

        public TroughObject(Texture2D textureImage, TroughObjectModel model, Texture2D nearImage, Texture2D standImage, UserControlledSprite player, Level level)
            : base(textureImage, Vector2.Zero, model.Scale > 0.0f ? model.Scale : 1.0f, player, Intent.Trough)
        {
            this.level = level;
            pivot = new Vector2(model.Pivot.X, model.Pivot.Y);
            pin = new Vector2(model.Pin.X, model.Pin.Y);
            maxTilt = MathHelper.ToRadians(model.MaxTilt > 0.0f ? model.MaxTilt : 20.0f);
            angle = MathHelper.Clamp(MathHelper.ToRadians(model.Angle), -maxTilt, maxTilt);
            mass = model.Mass > 0.0f ? model.Mass : 250.0f;
            lean = model.Lean;
            waterWeight = model.WaterWeight > 0.0f ? model.WaterWeight : 1.0f;
            closedWest = string.Equals(model.Closed, "West", StringComparison.OrdinalIgnoreCase);
            closedEast = string.Equals(model.Closed, "East", StringComparison.OrdinalIgnoreCase);
            near = nearImage;
            stand = standImage;
            standPin = new Vector2(model.StandPin.X, model.StandPin.Y);
            knockSignal = model.KnockSignal;
            fullSignal = model.FullSignal;
            catchAt = model.Catch.HasValue ? MathHelper.Clamp(MathHelper.ToRadians(model.Catch.Value), -maxTilt, maxTilt) : (float?)null;
            catchSignal = model.CatchSignal;
            //--- Caught before the last checkpoint, it is still up.
            if (catchAt.HasValue && level.Events.HasFired(catchSignal))
            {
                caught = true;
                angle = catchAt.Value;
            }

            float s = scale;
            int[] ends = model.Ends != null && model.Ends.Length == 2 ? model.Ends : new[] { 0, textureImage.Width };
            x0 = (ends[0] - pin.X) * s;
            x1 = (ends[1] - pin.X) * s;
            rimY = (model.Rim - pin.Y) * s;
            farY = (model.FarRim - pin.Y) * s;
            bedY = (model.Bed - pin.Y) * s;
            bellyY = (model.Belly - pin.Y) * s;

            int cells = Math.Max(8, (int)((x1 - x0) / 10.0f));
            cell = (x1 - x0) / cells;
            volume = new float[cells];
            flux = new float[cells - 1];
            churn = new float[cells];

            //--- Never solid against its own picture's box: the outline is what is met, and this box only has to hold every pose.
            float far = 0.0f;
            foreach (Vector2 corner in new[] { new Vector2(x0, farY), new Vector2(x1, farY), new Vector2(x0, bellyY), new Vector2(x1, bellyY) })
            {
                far = Math.Max(far, corner.Length());
            }

            reach = new Rectangle((int)(pivot.X - far) - 2, (int)(pivot.Y - far) - 2, (int)(far * 2) + 4, (int)(far * 2) + 4);
            position = new Vector2(reach.X, reach.Y);

            for (int i = 0; i < 4; i++)
            {
                outline.Lines.Add(new Line(Vector2.Zero, Vector2.Zero));
            }

            deck.Lines.Add(new Line(Vector2.Zero, Vector2.Zero));

            Surfaces = new List<Surface> { outline };
            Shape();
        }

        public List<Surface> Surfaces { get; private set; }

        public override Rectangle CollisionRectangle { get { return reach; } }

        public override bool HazardActive { get { return false; } }

        /// <summary>Last step's turning moments, east positive: its own water and lean, then what stands on it.</summary>
        public Vector2 Balance { get; private set; }

        /// <summary>Its tilt in degrees, east end down positive.</summary>
        public float Degrees { get { return MathHelper.ToDegrees(angle); } }

        /// <summary>All the water in it.</summary>
        public float Water
        {
            get
            {
                float sum = 0.0f;
                for (int i = 0; i < volume.Length; i++)
                {
                    sum += volume[i];
                }

                return sum;
            }
        }

        /// <summary>Water leaving its west and east ends this frame, for the streams to carry.</summary>
        public WaterStream WestStream { get; } = new WaterStream { Thickness = 9.0f };
        public WaterStream EastStream { get; } = new WaterStream { Thickness = 9.0f };

        /// <summary>Water spilling over its rim when it is full.</summary>
        public WaterStream SpillStream { get; } = new WaterStream { Thickness = 7.0f };

        /// <summary>A point of the trunk, in picture pixels about the pin (scaled), turned into the world.</summary>
        public Vector2 World(float x, float y)
        {
            float c = (float)Math.Cos(angle);
            float s = (float)Math.Sin(angle);
            return pivot + new Vector2((x * c) - (y * s), (x * s) + (y * c));
        }

        /// <summary>A world point brought back into the trunk's own frame.</summary>
        public Vector2 Local(Vector2 world)
        {
            Vector2 d = world - pivot;
            float c = (float)Math.Cos(angle);
            float s = (float)Math.Sin(angle);
            return new Vector2((d.X * c) + (d.Y * s), (-d.X * s) + (d.Y * c));
        }

        /// <summary>How fast a point of the trunk is moving as it turns.</summary>
        private Vector2 TurnVelocity(Vector2 world)
        {
            Vector2 r = world - pivot;
            return new Vector2(-r.Y, r.X) * spin;
        }

        public override void Update(GameTime gameTime)
        {
            Displacement = Vector2.Zero;
            float elapsed = (float)gameTime.ElapsedGameTime.TotalSeconds;

            if (elapsed <= 0.0f)
            {
                return;
            }

            clock += elapsed;
            float westOut = 0.0f;
            float eastOut = 0.0f;
            float spilled = 0.0f;
            int spillAt = 0;
            float dt = elapsed / SubSteps;

            for (int k = 0; k < SubSteps; k++)
            {
                Turn(dt);
                Flow(dt, ref westOut, ref eastOut, ref spilled, ref spillAt);
            }

            for (int i = 0; i < churn.Length; i++)
            {
                churn[i] = Math.Max(0.0f, churn[i] - (elapsed * 1.6f));
            }

            Shape();
            Pour(elapsed, westOut, eastOut, spilled, spillAt);
            Announce();
        }

        /// <summary>The turning: weight either side of the pin, the pin's friction, and the stops.</summary>
        private void Turn(float dt)
        {
            float torque = 0.0f;
            float inertia = mass * (x1 - x0) * (x1 - x0) / 12.0f;

            for (int i = 0; i < volume.Length; i++)
            {
                if (volume[i] <= 0.0f)
                {
                    continue;
                }

                float m = volume[i] * Density * waterWeight;
                float arm = World(CellX(i), bedY).X - pivot.X;
                torque += m * arm;
                inertia += m * arm * arm;
            }

            if (lean != 0.0f)
            {
                float arm = World(lean > 0.0f ? x1 : x0, 0.0f).X - pivot.X;
                torque += Math.Abs(lean) * arm;
                inertia += Math.Abs(lean) * arm * arm;
            }

            float before = torque;
            Riders(ref torque, ref inertia);
            Balance = new Vector2(before, torque - before);

            float pull = Gravity * torque / inertia;

            //--- Caught at its stop, its end resting on what stopped it: held there whatever stands on it.
            if (caught)
            {
                spin = 0.0f;
                angle = catchAt.Value;
                return;
            }

            if (landing != 0.0f)
            {
                spin += landing / inertia;
                landing = 0.0f;
            }

            //--- Held by the pin until the pull beats its friction, so a breath of water does not set it creeping.
            if (Math.Abs(spin) < 0.03f && Math.Abs(pull) < Stick)
            {
                spin = 0.0f;
                return;
            }

            spin += (pull - (Damping * spin)) * dt;
            angle += spin * dt;

            if (angle > maxTilt || angle < -maxTilt)
            {
                float side = Math.Sign(angle);
                angle = side * maxTilt;

                if (Math.Sign(spin) == side)
                {
                    float hit = Math.Abs(spin) * Math.Max(Math.Abs(x0), Math.Abs(x1));

                    if (hit > KnockSpeed)
                    {
                        Knock(side, hit);
                    }

                    spin = -spin * Bounce;
                }

                if (catchAt.HasValue && Math.Abs(angle - catchAt.Value) < 0.001f)
                {
                    caught = true;
                    spin = 0.0f;
                    if (!string.IsNullOrWhiteSpace(catchSignal))
                    {
                        level.Events.Publish(catchSignal);
                    }

                    Game2x4.Trace?.WriteLine("    " + (Id ?? "trough") + " is caught at " + Degrees.ToString("F1") + " degrees");
                }
            }
        }

        /// <summary>Him and any crate standing on it, each at its own arm.</summary>
        private void Riders(ref float torque, ref float inertia)
        {
            if (Player != null && !Player.IsDead() && Stands(Player.CollisionRectangle))
            {
                float arm = Arm(Player.CollisionRectangle);
                torque += PlayerKilograms * arm;
                inertia += PlayerKilograms * arm * arm;
            }

            for (int i = 0; i < level.StillObjects.Count; i++)
            {
                if (level.StillObjects[i] is PushableObject crate && !crate.Broken && !crate.Hidden && ReferenceEquals(crate.Support, this))
                {
                    float m = crate.Weight * PlayerKilograms;
                    float arm = crate.CollisionRectangle.Center.X - pivot.X;
                    torque += m * arm;
                    inertia += m * arm * arm;
                }
            }
        }

        /// <summary>True when that body's feet are on the rim: the highest point of it under them, as the solver stands him.</summary>
        private bool Stands(Rectangle body)
        {
            return RimTop(body, out float top) && Math.Abs(body.Bottom - top) <= 6.0f;
        }

        /// <summary>The highest point of the near rim under that body's feet, at the solver's three foot points; false when none is over it.</summary>
        private bool RimTop(Rectangle body, out float top)
        {
            Vector2 a = deck.Lines[0].PointA;
            Vector2 b = deck.Lines[0].PointB;
            top = float.MaxValue;

            foreach (float x in new float[] { body.Left + 4, body.Center.X, body.Right - 4 })
            {
                if (x >= deck.MinX && x <= deck.MaxX)
                {
                    top = Math.Min(top, MathHelper.Lerp(a.Y, b.Y, (x - a.X) / (b.X - a.X)));
                }
            }

            return top < float.MaxValue;
        }

        /// <summary>Where a body's weight bears on the rim, about the pin: its middle, or the end it hangs over.</summary>
        private float Arm(Rectangle body)
        {
            return MathHelper.Clamp(body.Center.X, deck.MinX, deck.MaxX) - pivot.X;
        }

        private void Knock(float side, float hit)
        {
            //--- The water inside surges on into the end that stopped.
            for (int i = 0; i < flux.Length; i++)
            {
                flux[i] += side * hit * 1.5f;
            }

            Vector2 end = World(side > 0.0f ? x1 : x0, bellyY);
            level.WaterKnock(end, hit);

            if (!string.IsNullOrWhiteSpace(knockSignal))
            {
                level.Events.Publish(knockSignal);
            }

            if (Game2x4.Trace != null)
            {
                Game2x4.Trace.WriteLine("    " + (Id ?? "trough") + " knocks " + (side > 0.0f ? "east" : "west") + " down at " + (int)hit + "px/s, " + (int)Water + " water in it");
            }
        }

        private float CellX(int i)
        {
            return x0 + ((i + 0.5f) * cell);
        }

        /// <summary>The height of the water's top in a cell, up positive, in the world.</summary>
        private float Top(int i)
        {
            return -World(CellX(i), bedY).Y + (volume[i] / cell);
        }

        /// <summary>Shallow water along the channel, pipe by pipe; out over a weir at an open end, over the rim where it is brim full.</summary>
        private void Flow(float dt, ref float westOut, ref float eastOut, ref float spilled, ref int spillAt)
        {
            int n = volume.Length;
            float pipe = Gravity * 8.0f / cell;
            float keep = (float)Math.Exp(-3.0 * dt);

            for (int i = 0; i < n - 1; i++)
            {
                flux[i] = (flux[i] + (dt * pipe * (Top(i) - Top(i + 1)))) * keep;
            }

            //--- No cell gives more than it has.
            for (int i = 0; i < n; i++)
            {
                float out1 = (i > 0 && flux[i - 1] < 0.0f ? -flux[i - 1] : 0.0f) + (i < n - 1 && flux[i] > 0.0f ? flux[i] : 0.0f);
                float have = volume[i];

                if (out1 * dt > have && out1 > 0.0f)
                {
                    float share = have / (out1 * dt);

                    if (i > 0 && flux[i - 1] < 0.0f)
                    {
                        flux[i - 1] *= share;
                    }

                    if (i < n - 1 && flux[i] > 0.0f)
                    {
                        flux[i] *= share;
                    }
                }
            }

            for (int i = 0; i < n - 1; i++)
            {
                volume[i] -= flux[i] * dt;
                volume[i + 1] += flux[i] * dt;
            }

            if (!closedWest)
            {
                westOut += Weir(0, dt);
            }

            if (!closedEast)
            {
                eastOut += Weir(n - 1, dt);
            }

            float brim = (bedY - rimY) * cell;

            for (int i = 0; i < n; i++)
            {
                volume[i] = Math.Max(0.0f, volume[i]);

                if (volume[i] > brim)
                {
                    spilled += volume[i] - brim;
                    spillAt = i;
                    volume[i] = brim;
                }
            }
        }

        /// <summary>What pours off an open end in one step: more the deeper it stands at the lip.</summary>
        private float Weir(int i, float dt)
        {
            float depth = volume[i] / cell;

            if (depth <= 0.05f)
            {
                return 0.0f;
            }

            float rate = 0.5f * (float)Math.Sqrt(Gravity) * depth * (float)Math.Sqrt(depth) * cell * 0.1f;
            float taken = Math.Min(volume[i], rate * dt);
            volume[i] -= taken;
            return taken;
        }

        /// <summary>What left the ends and the rim this frame, handed to the streams as rates.</summary>
        private void Pour(float elapsed, float westOut, float eastOut, float spilled, int spillAt)
        {
            Vector2 axis = new Vector2((float)Math.Cos(angle), (float)Math.Sin(angle));
            Mouth(WestStream, x0, -axis, westOut / elapsed, elapsed, 0);
            Mouth(EastStream, x1, axis, eastOut / elapsed, elapsed, volume.Length - 1);

            if (spilled > 0.0f)
            {
                Vector2 lip = World(CellX(spillAt), rimY);
                SpillStream.Emit(lip, new Vector2(0.0f, 20.0f) + TurnVelocity(lip), spilled / elapsed, elapsed, true);
            }
            else
            {
                SpillStream.Emit(Vector2.Zero, Vector2.Zero, 0.0f, elapsed, true);
            }
        }

        private void Mouth(WaterStream stream, float x, Vector2 outward, float rate, float elapsed, int i)
        {
            float depth = Math.Max(1.0f, volume[i] / cell);
            Vector2 at = World(x, bedY - (depth * 0.5f));
            //--- Over the lip of a pool, or faster when it has run down the channel's slope to get here (Chezy, rough bark).
            float slope = Math.Max(0.0f, Vector2.Dot(outward, Vector2.UnitY));
            float along = Math.Max((float)Math.Sqrt(Gravity * depth) * 1.1f, (float)Math.Sqrt(8.0f * Gravity * depth * slope / BarkFriction));
            stream.Source = this;
            stream.Emit(at, (outward * along) + TurnVelocity(at), rate, elapsed, false);
        }

        /// <summary>The once-a-fill signal, when the water in it would hold him on its far end.</summary>
        private void Announce()
        {
            if (string.IsNullOrWhiteSpace(fullSignal))
            {
                return;
            }

            float torque = 0.0f;
            for (int i = 0; i < volume.Length; i++)
            {
                torque += volume[i] * Density * waterWeight * Math.Abs(CellX(i));
            }

            bool now = torque > PlayerKilograms * Math.Max(-x0, x1);

            if (now && !full)
            {
                level.Events.Publish(fullSignal);
            }

            full = now;
        }

        /// <summary>True when the water came down into the open channel this frame, just over the near rim, where the near wall hides it.</summary>
        public bool Catches(Vector2 from, Vector2 to)
        {
            Vector2 a = Local(from);
            Vector2 b = Local(to);

            float line = rimY - 2.0f;
            return a.Y < line && b.Y >= line && b.X >= x0 && b.X <= x1;
        }

        /// <summary>True when the point is in the wood under the near rim: water that came at it from the side or below struck it.</summary>
        public bool Strikes(Vector2 point)
        {
            Vector2 p = Local(point);
            return p.X >= x0 && p.X <= x1 && p.Y >= rimY - 2.0f && p.Y <= bellyY;
        }

        /// <summary>Water falling in: into the cell it lands over, pushing along the channel the way it was going.</summary>
        public void Take(float amount, Vector2 at, Vector2 velocity)
        {
            float lx = Local(at).X;
            int i = (int)MathHelper.Clamp((lx - x0) / cell, 0, volume.Length - 1);
            volume[i] += amount;
            churn[i] = Math.Min(1.0f, churn[i] + (amount * 0.03f));

            Vector2 axis = new Vector2((float)Math.Cos(angle), (float)Math.Sin(angle));
            float push = Vector2.Dot(velocity, axis) * amount / cell * 0.4f;

            if (i < flux.Length)
            {
                flux[i] += push * 0.5f;
            }

            if (i > 0)
            {
                flux[i - 1] += push * 0.5f;
            }
        }

        /// <summary>The top of the water in the world at a point it landed: where its splash goes up from.</summary>
        public float SurfaceAt(Vector2 at)
        {
            float lx = Local(at).X;
            int i = (int)MathHelper.Clamp((lx - x0) / cell, 0, volume.Length - 1);
            float depth = Math.Min(bedY - rimY, volume[i] / cell);
            return World(lx, bedY - depth).Y;
        }

        /// <summary>Feet already this far into the rim still count as coming down onto it.</summary>
        private const float DeckTolerance = 4.0f;

        /// <summary>A floor only to a body coming down onto its rim, as a ledge is: walked in front of, jumped up through. A body landing from a fall turns it a little more than standing would.</summary>
        public override void HandleCollisions(Sprite sprite, float elapsed = 0, CollisionAxis axis = CollisionAxis.Both)
        {
            if (!IsSolid || axis == CollisionAxis.Horizontal || !reach.Intersects(sprite.CollisionRectangle))
            {
                return;
            }

            if (sprite.CurrentVelocity.Y < 0.0f || sprite.DropsThroughOneWays || !RimTop(sprite.CollisionRectangle, out float top)
                || sprite.previousBottom > top + Math.Max(DeckTolerance, sprite.StepHeight))
            {
                return;
            }

            float falling = sprite.Direction.Y;
            bool wasDown = sprite.OnGround;
            bool held = SurfaceSolver.ResolveVertical(sprite, deck);

            if (held)
            {
                (sprite as UserControlledSprite)?.NoteOneWayFooting();
            }

            if (held && !wasDown && falling > 150.0f && sprite is UserControlledSprite)
            {
                float arm = Arm(sprite.CollisionRectangle);
                landing += PlayerKilograms * falling * arm * 0.35f;
            }
        }

        /// <summary>The outline he meets: the near rim along the top, the ends, the belly.</summary>
        private void Shape()
        {
            const float Bevel = 2.0f;
            Vector2 a = World(x0, rimY);
            Vector2 b = World(x1, rimY);
            Vector2 c = World(x1 - Bevel, bellyY);
            Vector2 d = World(x0 + Bevel, bellyY);
            outline.Lines[0].PointA = a;
            outline.Lines[0].PointB = b;
            outline.Lines[1].PointA = b;
            outline.Lines[1].PointB = c;
            outline.Lines[2].PointA = c;
            outline.Lines[2].PointB = d;
            outline.Lines[3].PointA = d;
            outline.Lines[3].PointB = a;
            outline.MinX = Math.Min(Math.Min(a.X, b.X), Math.Min(c.X, d.X));
            outline.MaxX = Math.Max(Math.Max(a.X, b.X), Math.Max(c.X, d.X));
            deck.Lines[0].PointA = a;
            deck.Lines[0].PointB = b;
            deck.MinX = Math.Min(a.X, b.X);
            deck.MaxX = Math.Max(a.X, b.X);
        }

        //--- In front of the ground band and behind what stands on it, as a fall on the line is; the streams sit between the water and the near wall.
        public const float StandDepth = 0.13195f;
        public const float BackDepth = 0.13190f;
        public const float WaterDepth = 0.13188f;
        public const float StreamDepth = 0.13186f;
        public const float NearDepth = 0.13184f;
        public const float SprayDepth = 0.13182f;

        /// <summary>How far in front of the one before it each trough's whole stack of depths sits, so two never share one where they cross; room for six before 0.131.</summary>
        public const float Stack = 0.00014f;

        /// <summary>This trough's shift in front of the first: the later in the file, the nearer.</summary>
        public float Lift { get; set; }

        /// <summary>Where a stream falling into this trough draws: over its water, under its near wall.</summary>
        public float StreamAt { get { return StreamDepth - Lift; } }

        private static readonly Color Body = new Color(36, 104, 98);
        private static readonly Color Shade = new Color(14, 58, 56);
        private static readonly Color Papel = new Color(239, 231, 214);

        public override void Draw(GameTime gameTime, SpriteBatch spriteBatch)
        {
            if (stand != null)
            {
                spriteBatch.Draw(stand, pivot - (standPin * scale), null, Tint, 0.0f, Vector2.Zero, scale, SpriteEffects.None, StandDepth - Lift);
            }

            spriteBatch.Draw(textureImage, pivot, null, Tint, angle, pin, scale, SpriteEffects.None, BackDepth - Lift);
            DrawWater(spriteBatch);

            if (near != null)
            {
                spriteBatch.Draw(near, pivot, null, Tint, angle, pin, scale, SpriteEffects.None, NearDepth - Lift);
            }

            if (level.ShowConsole)
            {
                foreach (Line line in outline.Lines)
                {
                    float turn = (float)Math.Atan2(line.PointB.Y - line.PointA.Y, line.PointB.X - line.PointA.X);
                    float length = (line.PointB - line.PointA).Length();
                    spriteBatch.Draw(CommonTextures.EmptyTexture4Line, line.PointA, null, Color.White, turn, Vector2.Zero, new Vector2(length, 1f), SpriteEffects.None, 0);
                }
            }
        }

        /// <summary>The water seen in the open channel from a little above: level in the world, running the way it flows, white where it is poured into.</summary>
        private void DrawWater(SpriteBatch spriteBatch)
        {
            Texture2D dot = Game2x4.Water?.Dot;
            Texture2D bar = Game2x4.Water?.Bar;

            if (bar == null || dot == null)
            {
                return;
            }

            float open = rimY - farY;
            float deep = bedY - rimY;
            float flowing = 0.0f;

            for (int i = 0; i < flux.Length; i++)
            {
                flowing += flux[i] / Math.Max(1.0f, (volume[i] + volume[i + 1]) * 0.5f);
            }

            drift += flowing / Math.Max(1, flux.Length) * 0.016f * cell;

            const float Slice = 3.0f;
            int slices = (int)Math.Ceiling((x1 - x0) / Slice);

            for (int k = 0; k < slices; k++)
            {
                float lx = x0 + ((k + 0.5f) * Slice);
                float f = ((lx - x0) / cell) - 0.5f;
                int i = (int)MathHelper.Clamp((float)Math.Floor(f), 0, volume.Length - 1);
                int j = Math.Min(volume.Length - 1, i + 1);
                float t = MathHelper.Clamp(f - i, 0.0f, 1.0f);
                float depth = MathHelper.Lerp(volume[i], volume[j], t) / cell;

                if (depth < 0.4f)
                {
                    continue;
                }

                //--- The surface lies level in the world: its depth over the floor, seen over the near rim, in the opening's height.
                float shown = Math.Max(1.5f, (float)Math.Sqrt(MathHelper.Clamp(depth / deep, 0.0f, 1.0f)) * open);
                float thin = MathHelper.Clamp(depth / 3.0f, 0.0f, 1.0f);
                float stir = MathHelper.Lerp(churn[i], churn[j], t);
                Vector2 top = World(lx - (Slice * 0.5f), rimY - shown);
                Vector2 size = new Vector2(Slice + 0.6f, shown + 1.0f);

                spriteBatch.Draw(CommonTextures.EmptyTexture4Line, top, null, Body * (0.88f * thin), angle, Vector2.Zero, size, SpriteEffects.None, WaterDepth - Lift);

                //--- Darker toward the near rim, where it is deepest under the eye.
                spriteBatch.Draw(CommonTextures.EmptyTexture4Line, World(lx - (Slice * 0.5f), rimY - (shown * 0.45f)), null, Shade * (0.35f * thin), angle, Vector2.Zero,
                    new Vector2(Slice + 0.6f, (shown * 0.45f) + 1.0f), SpriteEffects.None, WaterDepth - Lift - 0.000002f);

                //--- The far edge, where it meets the wood: a bright meniscus that runs with the flow.
                float glint = 0.45f + (0.3f * (float)Math.Sin((lx - drift) * 0.21f + (clock * 0.7f))) + (0.2f * (float)Math.Sin((lx - drift) * 0.067f - (clock * 1.3f)));
                spriteBatch.Draw(CommonTextures.EmptyTexture4Line, top, null, Papel * MathHelper.Clamp(glint * thin, 0.0f, 0.9f), angle, Vector2.Zero,
                    new Vector2(Slice + 0.6f, Math.Min(1.6f, shown)), SpriteEffects.None, WaterDepth - Lift - 0.000004f);

                //--- Ripples carried along it: pale flecks across the surface.
                float ripple = (float)Math.Sin((lx - (drift * 1.3f)) * 0.33f) * (float)Math.Sin((lx + (clock * 9.0f)) * 0.11f);
                if (ripple > 0.35f && shown > 3.0f)
                {
                    spriteBatch.Draw(CommonTextures.EmptyTexture4Line, World(lx - (Slice * 0.5f), rimY - (shown * 0.55f)), null, Papel * ((ripple - 0.35f) * 0.9f * thin), angle, Vector2.Zero,
                        new Vector2(Slice + 0.6f, 1.2f), SpriteEffects.None, WaterDepth - Lift - 0.000004f);
                }

                //--- White water where a stream pours in.
                if (stir > 0.05f)
                {
                    float r = 4.0f + (shown * 0.6f) + (stir * 6.0f);
                    float wob = (float)Math.Sin((clock * 23.0f) + (lx * 0.7f));
                    spriteBatch.Draw(dot, World(lx, rimY - (shown * 0.5f)), null, Papel * (stir * (0.45f + (0.25f * wob))), angle, new Vector2(dot.Width * 0.5f),
                        new Vector2(r * 1.6f / dot.Width, r / dot.Height), SpriteEffects.None, WaterDepth - Lift - 0.000006f);
                }
            }
        }
    }
}
