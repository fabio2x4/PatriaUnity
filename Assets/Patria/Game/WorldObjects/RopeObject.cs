using System;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Models;
using PMGuanabo2x4.Services.Physics;
using PMGuanabo2x4.Sprites;

namespace PMGuanabo2x4
{
    /// <summary>A rope off a fixed point, a chain of points: slack, coiling on the ground, taut above his hands and free below them.</summary>
    //--- Caught with the reach key on its lower part; his swing is a pendulum as long as the rope above his hands; Up and Down climb it.
    public class RopeObject : StillObject
    {
        private readonly Vector2 pivot;
        private readonly float length;
        private readonly float pump;

        //--- The rider's pendulum: its angle from straight down and its speed, about the pivot, as long as `held`.
        private float angle;
        private float angularVelocity;

        /// <summary>How far his weight is thrown into the lean, -1..1, following the arrows at his body's pace.</summary>
        private float effort;

        /// <summary>How far down the rope his hands are while he holds it.</summary>
        private float held;

        /// <summary>Gravity along the swing. Not the world's, because a rope reads better slightly heavy.</summary>
        private const float SwingGravity = 1500.0f;

        /// <summary>Bleeds a swing that is not being pumped, so an abandoned rope comes to rest.</summary>
        private const float SwingDamping = 0.4f;

        /// <summary>Fastest it may swing, so a long pump cannot fling the player across the chapter.</summary>
        private const float MaxAngularVelocity = 3.2f;

        /// <summary>Fastest his hands may travel along the swing, so a long rope is no faster than a short one at its foot.</summary>
        private const float MaxSwingSpeed = 860.0f;

        /// <summary>A lean along the swing, px a second squared, whatever the rope's length (Fabio, 2026-12-08: momentum, not a kick).</summary>
        private const float DefaultPump = 600.0f;

        /// <summary>Seconds his body takes to throw its weight into a lean, and to take it back: one tap is a nudge, a rhythm works it up.</summary>
        private const float LeanIn = 0.4f;
        private const float LeanOut = 0.15f;

        /// <summary>The angle, in radians, where a push outward starts to fade; at the horizontal none is left.</summary>
        private const float PumpFadeFrom = 1.2f;

        /// <summary>Braking past the horizontal, in radians a second squared for each radian beyond it.</summary>
        private const float OverBrake = 30.0f;

        /// <summary>How close his middle must come to the rope to catch it.</summary>
        private const float GrabReach = 26.0f;

        /// <summary>Seconds after letting go before it can be caught again, or a jump re-grabs at once.</summary>
        private const float RegrabDelay = 0.4f;

        /// <summary>Hand over hand, pixels a second.</summary>
        private const float ClimbRate = 120.0f;

        /// <summary>The highest he may hold it, under the pivot: his head and shoulders need the room.</summary>
        private const float HighestHold = 46.0f;

        /// <summary>Share of his own speed across the rope that becomes swing as he catches it.</summary>
        private const float CatchCarry = 0.6f;

        private float cooldown;

        /// <summary>How far the hands reach into the rider, so the line ends in his hands.</summary>
        private readonly float grip;

        /// <summary>The share of its length, from the top, above which it cannot be caught.</summary>
        private readonly float catchFrom;

        private const float DefaultGrip = 20.0f;
        private const float DefaultCatchFrom = 0.5f;

        //--- The chain: its points now and a step ago, the rest length of a link.
        private readonly Vector2[] points;
        private readonly Vector2[] previous;
        private readonly float link;

        /// <summary>Pixels between points: fine enough to coil, few enough to be free.</summary>
        private const float LinkLength = 14.0f;

        private const int ConstraintPasses = 18;

        /// <summary>What the free chain keeps of its speed each second: lively, but it settles.</summary>
        private const float ChainDamping = 1.8f;

        /// <summary>Of each link above his hands, how much longer than straight: it bows a little as it works.</summary>
        private const float Slack = 1.015f;

        /// <summary>What a point on the ground keeps of its slide each step.</summary>
        private const float FloorFriction = 0.6f;

        /// <summary>Ground heights under the rope, every FloorStep pixels, found once: the ground does not move.</summary>
        private float[] floors;
        private float floorFrom;
        private const int FloorStep = 8;

        private readonly Rectangle reach;

        public RopeObject(Texture2D textureImage, RopeObjectModel model, UserControlledSprite player)
            : base(textureImage, new Vector2(model.Pivot.X, model.Pivot.Y), model.Scale, player, Intent.Rope)
        {
            this.pivot = new Vector2(model.Pivot.X, model.Pivot.Y);
            this.length = model.Length > 0.0f ? model.Length : 200.0f;
            this.pump = model.Pump > 0.0f ? model.Pump : DefaultPump;
            this.angle = MathHelper.ToRadians(model.Angle);
            this.grip = model.Grip > 0.0f ? model.Grip : DefaultGrip;
            this.catchFrom = model.CatchFrom > 0.0f ? MathHelper.Clamp(model.CatchFrom, 0.0f, 0.95f) : DefaultCatchFrom;
            this.requiresItem = model.RequiresItem;
            this.sway = MathHelper.ToRadians(model.Sway);
            this.held = length;

            int count = Math.Max(6, (int)Math.Round(length / LinkLength));
            link = length / count;
            points = new Vector2[count + 1];
            previous = new Vector2[count + 1];
            Vector2 down = new Vector2((float)Math.Sin(angle), (float)Math.Cos(angle));

            for (int i = 0; i <= count; i++)
            {
                points[i] = pivot + (down * link * i);
                previous[i] = points[i];
            }

            int r = (int)Math.Ceiling(length) + 8;
            reach = new Rectangle((int)pivot.X - r, (int)pivot.Y - 8, r * 2, r + 16);
        }

        private readonly float sway;
        private float clock;

        private readonly string requiresItem;

        /// <summary>False until the jolongo holds what it needs: a rope he has not got does not hang there.</summary>
        public bool Hanging
        {
            get { return Game2x4.CurrentRun.Has(requiresItem); }
        }

        /// <summary>A rope is not a wall: nothing is ejected by it, it is caught or it is missed.</summary>
        public override bool IsSolid { get { return false; } }

        /// <summary>All it can sweep, so it is drawn and moved while any of it is in view.</summary>
        public override Rectangle CollisionRectangle { get { return reach; } }

        /// <summary>His swing from hanging straight down, in radians; positive has his hands out to the right.</summary>
        public float Angle { get { return angle; } }

        /// <summary>Where the end of the rope is now.</summary>
        public Vector2 End { get { return points[points.Length - 1]; } }

        /// <summary>Where his hands are on it while he holds it.</summary>
        public Vector2 Hand
        {
            get { return pivot + new Vector2(held * (float)Math.Sin(angle), held * (float)Math.Cos(angle)); }
        }

        /// <summary>True while his hands are at the bottom of it, where Down lets go.</summary>
        public bool AtEnd { get { return held >= length - 0.5f; } }

        /// <summary>
        /// Speed the rider would leave with, which is the tangent of the swing. Letting go at the
        /// bottom throws him along the ground; letting go at the top drops him almost still.
        /// </summary>
        public Vector2 RiderVelocity
        {
            get
            {
                float speed = angularVelocity * held;

                return new Vector2(speed * (float)Math.Cos(angle), -speed * (float)Math.Sin(angle));
            }
        }

        public override void Update(GameTime gameTime)
        {
            float elapsed = Motion.ClampStep((float)gameTime.ElapsedGameTime.TotalSeconds);

            if (elapsed <= 0.0f)
            {
                return;
            }

            if (cooldown > 0.0f)
            {
                cooldown -= elapsed;
            }

            //--- With a rider, the player's own update drives the swing and steps the chain, so his input reaches it the frame he pressed.
            if (!ReferenceEquals(Player == null ? null : Player.AttachedRope, this))
            {
                StepChain(elapsed, false);
                TryCatch();
            }
        }

        /// <summary>The wind's push across a rope nobody holds, at the beat a rope that long swings at, as far as Sway either way.</summary>
        private float Wind(float elapsed)
        {
            if (sway == 0.0f)
            {
                return 0.0f;
            }

            clock += elapsed;
            float beat = (float)Math.Sqrt(SwingGravity / length);
            return SwingGravity * (float)Math.Tan(sway) * 0.35f * (float)Math.Cos(clock * beat) * MathHelper.Clamp(DepthProp.Wind, 0.3f, 1.8f);
        }

        /// <summary>
        /// One step of his pendulum. The lean is an angular push in the direction it is pressed, so pressing the way the swing is
        /// already going works it up and pressing against it kills it, which is what a player expects of the arrow keys.
        /// </summary>
        public void Advance(float elapsed, float lean)
        {
            float gravity = -(SwingGravity / held) * (float)Math.Sin(angle);
            float swung = Math.Abs(angle);

            //--- His weight goes into the lean over a moment, so the swing is built in time with it and never by a single press.
            float pace = Math.Abs(lean) > Math.Abs(effort) || lean * effort < 0.0f ? LeanIn : LeanOut;
            effort += (lean - effort) * (1.0f - (float)Math.Exp(-elapsed / pace));
            lean = effort;

            //--- A push outward fades as the rope nears the horizontal: there is nothing left up there to push against.
            if (lean * angle > 0.0f)
            {
                lean *= MathHelper.Clamp((MathHelper.PiOver2 - swung) / (MathHelper.PiOver2 - PumpFadeFrom), 0.0f, 1.0f);
            }

            //--- The lean is a push along the swing at his hands, so its turn is less the further down he hangs.
            float most = Math.Min(MaxAngularVelocity, MaxSwingSpeed / held);
            angularVelocity += (gravity + (lean * pump / held)) * elapsed;
            angularVelocity -= angularVelocity * SwingDamping * elapsed;
            angularVelocity = MathHelper.Clamp(angularVelocity, -most, most);

            //--- Past the horizontal the climb is braked harder the further it goes, so it dies away and never goes over the top.
            if (swung > MathHelper.PiOver2 && angularVelocity * angle > 0.0f)
            {
                float left = Math.Max(0.0f, Math.Abs(angularVelocity) - (OverBrake * (swung - MathHelper.PiOver2) * elapsed));
                angularVelocity = Math.Sign(angularVelocity) * left;
            }

            angle += angularVelocity * elapsed;
        }

        /// <summary>Hand over hand up (negative) or down (positive); the swing's turn is kept as a weight drawn in or let out keeps it.</summary>
        public void Climb(float direction, float elapsed)
        {
            float was = held;
            held = MathHelper.Clamp(held + (direction * ClimbRate * elapsed), Math.Min(HighestHold, length), length);
            angularVelocity *= (was * was) / (held * held);
            float most = Math.Min(MaxAngularVelocity, MaxSwingSpeed / held);
            angularVelocity = MathHelper.Clamp(angularVelocity, -most, most);
        }

        /// <summary>How far down the rope his hands are while he holds it.</summary>
        public float Held { get { return held; } }

        /// <summary>Puts him back where he was a step ago, the swing knocked back a little: he has struck something solid.</summary>
        public void Stop(float angleBefore, float heldBefore)
        {
            angle = angleBefore;
            held = heldBefore;
            angularVelocity *= -0.2f;
        }

        /// <summary>Moves the chain on a step with him on it: what is above his hands drawn after them, the tail free.</summary>
        public void StepRidden(float elapsed)
        {
            StepChain(elapsed, true);
        }

        /// <summary>Puts the rider where his hands are, holding him by the middle of his body.</summary>
        public void PlaceRider(UserControlledSprite rider)
        {
            Rectangle body = rider.CollisionRectangle;
            Vector2 hand = Hand;

            rider.Position = new Vector2(
                (float)Math.Round(hand.X - (body.Width * 0.5f) - (body.X - rider.Position.X)),
                (float)Math.Round(hand.Y - grip - (body.Y - rider.Position.Y)));
        }

        /// <summary>Cuts the rider loose, and refuses to catch him again for a moment.</summary>
        public void LetGo()
        {
            cooldown = RegrabDelay;
        }

        /// <summary>Caught only by someone reaching for it, at the point of its lower part nearest his middle.</summary>
        private void TryCatch()
        {
            if (!Hanging || cooldown > 0.0f || Player == null || Player.AttachedRope != null || Player.IsDead() || !Player.IsReachingOut)
            {
                return;
            }

            Rectangle body = Player.CollisionRectangle;
            Vector2 middle = new Vector2(body.Center.X, body.Top + grip);
            float best = GrabReach + (body.Width * 0.5f);
            Vector2 caught = Vector2.Zero;
            bool found = false;
            int first = (int)Math.Floor(catchFrom * (points.Length - 1));

            for (int i = first; i < points.Length - 1; i++)
            {
                Vector2 a = points[i];
                Vector2 ab = points[i + 1] - a;
                float t = ab.LengthSquared() > 0.0f ? MathHelper.Clamp(Vector2.Dot(middle - a, ab) / ab.LengthSquared(), 0.0f, 1.0f) : 0.0f;
                Vector2 on = a + (ab * t);
                float d = Vector2.Distance(on, middle);

                if (d <= best)
                {
                    best = d;
                    caught = on;
                    found = true;
                }
            }

            if (!found)
            {
                return;
            }

            //--- Held as far down as his hands are from the pivot: under his weight the rope above them is straight.
            Vector2 from = caught - pivot;
            held = MathHelper.Clamp(from.Length(), Math.Min(HighestHold, length), length);
            angle = (float)Math.Atan2(from.X, from.Y);

            //--- Never lower than his hands are standing, or taking it would put his feet into the ground.
            float standing = Player.StandingTop + grip - pivot.Y;
            float down = (float)Math.Cos(angle);

            if (down > 0.1f && held * down > standing)
            {
                held = MathHelper.Clamp(standing / down, Math.Min(HighestHold, length), length);
            }

            //--- What he was doing across the rope becomes swing: a run into it sets it going.
            Vector2 tangent = new Vector2((float)Math.Cos(angle), -(float)Math.Sin(angle));
            float most = Math.Min(MaxAngularVelocity, MaxSwingSpeed / held);
            angularVelocity = MathHelper.Clamp(Vector2.Dot(Player.CurrentVelocity, tangent) * CatchCarry / held, -most, most);
            effort = 0.0f;

            Player.GrabRope(this);
        }

        /// <summary>One step of the chain: gravity, the wind, his body pushing through it, then its links and the ground.</summary>
        private void StepChain(float elapsed, bool ridden)
        {
            float wind = ridden ? 0.0f : Wind(elapsed);
            float keep = (float)Math.Exp(-ChainDamping * elapsed);
            int last = points.Length - 1;

            for (int i = 1; i <= last; i++)
            {
                Vector2 velocity = (points[i] - previous[i]) * keep;
                previous[i] = points[i];
                points[i] += velocity + (new Vector2(wind * i / last, SwingGravity) * elapsed * elapsed);
            }

            if (!ridden)
            {
                PushedBy(elapsed);
            }

            //--- With him on it the point at his hands is his, and the links above it share what is left between there and the pivot.
            int hands = ridden ? MathHelper.Clamp((int)Math.Round(held / link), 1, last) : -1;
            Vector2 hand = Hand;
            float upper = ridden ? held * Slack / hands : link;

            for (int pass = 0; pass < ConstraintPasses; pass++)
            {
                points[0] = pivot;

                if (ridden)
                {
                    points[hands] = hand;
                }

                for (int i = 0; i < last; i++)
                {
                    float rest = ridden && i < hands ? upper : link;
                    Vector2 delta = points[i + 1] - points[i];
                    float span = delta.Length();

                    if (span < 0.0001f)
                    {
                        continue;
                    }

                    Vector2 fix = delta * ((span - rest) / span);
                    bool pinnedA = i == 0 || (ridden && i == hands);
                    bool pinnedB = ridden && i + 1 == hands;

                    if (pinnedA && pinnedB)
                    {
                        continue;
                    }

                    if (pinnedA)
                    {
                        points[i + 1] -= fix;
                    }
                    else if (pinnedB)
                    {
                        points[i] += fix;
                    }
                    else
                    {
                        points[i] += fix * 0.5f;
                        points[i + 1] -= fix * 0.5f;
                    }
                }

                OnTheGround(ridden ? hands : 0);
            }

            points[0] = pivot;

            if (ridden)
            {
                points[hands] = hand;
            }
        }

        /// <summary>He walks through a rope nobody holds and it gives: each point inside him is put out the side he is not coming from, carried on a little.</summary>
        private void PushedBy(float elapsed)
        {
            if (Player == null || Player.IsDead())
            {
                return;
            }

            Rectangle body = Player.CollisionRectangle;
            body.Inflate(4, 0);
            float moving = Player.CurrentVelocity.X;

            for (int i = 1; i < points.Length; i++)
            {
                if (!body.Contains((int)points[i].X, (int)points[i].Y))
                {
                    continue;
                }

                int side = moving > 1.0f ? 1 : moving < -1.0f ? -1 : (points[i].X < body.Center.X ? -1 : 1);
                points[i].X = side > 0 ? body.Right : body.Left;
                previous[i].X = points[i].X - (moving * 0.5f * elapsed);
            }
        }

        /// <summary>Points that came down onto a top lie on it and drag there; points that ran into a solid's side are put back out of it.</summary>
        private void OnTheGround(int below)
        {
            if (Player == null || Player.InLevel == null)
            {
                return;
            }

            for (int i = below + 1; i < points.Length; i++)
            {
                float floor = FloorAt(points[i].X);

                if (points[i].Y <= floor)
                {
                    continue;
                }

                //--- Out by the shortest way: onto the top when it came down onto it or is barely under it, else out of the nearer side.
                //--- Each point on its own nearer side, so a chain never jumps across a solid and its links go square (rope bug.jpg).
                float x = OutOfTheSide(points[i].X, points[i].Y);

                if (previous[i].Y <= floor + StepOnto || float.IsNaN(x) || points[i].Y - floor <= Math.Abs(x - points[i].X))
                {
                    points[i].Y = floor;
                    previous[i].X = MathHelper.Lerp(previous[i].X, points[i].X, FloorFriction);
                    previous[i].Y = Math.Max(previous[i].Y, floor);
                    continue;
                }

                points[i].X = x;
                previous[i].X = x;
            }
        }

        /// <summary>How far under a top a point may have been a step ago and still be put on it.</summary>
        private const float StepOnto = 10.0f;

        /// <summary>The nearest x on either side where the point is clear of the solid it is in; NaN when there is none.</summary>
        private float OutOfTheSide(float x, float y)
        {
            int at = Column(x);
            float best = float.MaxValue, found = float.NaN;

            for (int side = -1; side <= 1; side += 2)
            {
                for (int k = at + side; k >= 0 && k < floors.Length; k += side)
                {
                    if (floors[k] >= y)
                    {
                        float edge = side < 0 ? floorFrom + ((k + 1) * FloorStep) - 0.5f : floorFrom + (k * FloorStep);

                        if (Math.Abs(edge - x) < best)
                        {
                            best = Math.Abs(edge - x);
                            found = edge;
                        }

                        break;
                    }
                }
            }

            return found;
        }

        private int Column(float x)
        {
            return MathHelper.Clamp((int)Math.Floor((x - floorFrom) / FloorStep), 0, floors.Length - 1);
        }

        private float FloorAt(float x)
        {
            if (floors == null)
            {
                floorFrom = reach.Left;
                floors = new float[(reach.Width / FloorStep) + 2];

                for (int k = 0; k < floors.Length; k++)
                {
                    floors[k] = Player.InLevel.GroundBelow(floorFrom + (k * FloorStep), pivot.Y + 8) - 3.0f;
                }
            }

            return floors[Column(x)];
        }

        /// <summary>The chain drawn link by link with the rope's own picture, each section stretched along its link.</summary>
        public override void Draw(GameTime gameTime, SpriteBatch spriteBatch)
        {
            if (!Hanging)
            {
                return;
            }

            //--- The art is a strand down the middle of its sheet, drawn from the top of each link along its length,
            //--- held by its top middle so each section turns about the joint rather than its own corner.
            Vector2 hold = new Vector2(Texture.Width * 0.5f, 0.0f);

            for (int i = 0; i < points.Length - 1; i++)
            {
                Vector2 leg = points[i + 1] - points[i];
                float span = leg.Length();

                if (span < 0.5f)
                {
                    continue;
                }

                //--- A hair longer than the link, so the joints overlap and never show a gap at a bend.
                float lean = (float)Math.Atan2(leg.Y, leg.X) - MathHelper.PiOver2;
                spriteBatch.Draw(Texture, points[i], null, Color.White, lean, hold, new Vector2(scale, (span + 1.5f) / Texture.Height), SpriteEffects.None, Depths.Link(0.04f, i));
            }
        }
    }
}
