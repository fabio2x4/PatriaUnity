using System;
using System.Collections.Generic;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Models;
using PMGuanabo2x4.Services.Physics;
using PMGuanabo2x4.Services.Events;
using PMGuanabo2x4.Sprites;

namespace PMGuanabo2x4
{
    /// <summary>A crate that moves instead of blocking, when the player walks into it on the ground.</summary>
    public partial class PushableObject : StillObject, IYieldsToLoad, ISupported, IDisposable
    {
        private readonly Level level;
        private readonly int minX;
        private readonly int maxX;

        /// <summary>How heavy it is. Divides what a shove moves it by, and divides nothing else.</summary>
        private readonly float weight;

        /// <summary>What it weighs on anything carrying it, which is how a pulley knows which way to run.</summary>
        public float Weight { get { return weight; } }

        /// <summary>True while it hangs where the file put it, ignoring gravity, waiting to be dropped.</summary>
        private bool hanging;

        /// <summary>True once a body authored inside the ground has been lifted on top of it.</summary>
        private bool placed;

        /// <summary>Fraction of the lean left after a 60Hz frame, so a crate settles into a slope rather than snapping to it.</summary>
        private const float LeanEase = 0.86f;
        private int shoveTick;

        /// <summary>Under --trace, where it was last said to be, so it is named every 20 frames only when it has moved.</summary>
        private Vector2 tracedAt = new Vector2(float.NaN);
        private int placeTick;

        /// <summary>True when a signal is what drops it, so it must not drop itself when walked under.</summary>
        private readonly bool waitsForSignal;

        //--- A hung body's rope, how near he comes before it shakes, how long it shakes, and the shake so far (-1 not started).
        private readonly Vector2? rope;

        //--- Where a hung body is tied off, where the tie meets it in its picture, and the strand it is drawn with.
        private readonly Vector2? tie;
        private readonly Vector2 tieAt;
        private readonly Texture2D tieStrand;
        private readonly float warns;
        private readonly float sways;
        private float swayClock = -1.0f;
        private float swayAngle;

        //--- Named by the level so a cue, a burst of dust or a camera kick can hang off the moment.
        private readonly string releaseSignal;
        private readonly string impactSignal;

        //--- Reused so the blocked-check does not allocate every push.
        private readonly List<StillObject> neighbours = new List<StillObject>();

        /// <summary>The pushable the last IsBlocked found in the way, if a pushable was what stopped it.</summary>
        private PushableObject blocker;

        private const float Gravity = 1400.0f;
        private const float MaxFallSpeed = 550.0f;

        /// <summary>Rise a crate is shoved up rather than stopped by. Matches the player's step height.</summary>
        private const int StepHeight = 20;

        /// <summary>Inset for the foot samples, so a corner hanging over an edge does not decide where the crate rests.</summary>
        private const int FootInset = 4;

        /// <summary>How far a support may move in a frame and still be the thing the crate is sitting on.</summary>
        private const int SettleReach = 4;

        /// <summary>How fast a flat body going over an edge slides off it, and how far it leans as it goes.</summary>
        private const float TipSlide = 150.0f, TipLean = 0.4f;

        /// <summary>Which way a flat body is going over an edge it overhangs: 1 east, -1 west, 0 when it is not.</summary>
        private int tipping;

        /// <summary>What is under one foot sample, kept apart from the landing's own list.</summary>
        private readonly List<StillObject> underfoot = new List<StillObject>();

        /// <summary>Below this the crate has left the world and is swept, rather than falling for ever.</summary>
        private const float OutOfWorldY = 2500.0f;

        /// <summary>Falling faster than this counts as an impact worth announcing, rather than a settle.</summary>
        private const float ImpactSpeed = 260.0f;

        /// <summary>A body that Thuds shakes the view and lifts dust only from a fall at least this high.</summary>
        private const float ThudDrop = 24.0f;

        private float fallSpeed;

        /// <summary>True for a body that rides the surface of water rather than sinking through it.</summary>
        private readonly bool floats;

        private readonly float sinks;
        private readonly bool passesLedges;
        private readonly bool thuds;

        /// <summary>The roll a dropped body takes up once it lands; null when it was not dropped.</summary>
        private float? landRoll;

        /// <summary>Kept by a machine that makes it again: broken or sunk, it is hidden rather than taken out of the world.</summary>
        public bool Kept { get; set; }

        /// <summary>True from the moment a sinking body goes into water until it is gone.</summary>
        public bool InWater { get { return sea != null; } }

        /// <summary>The water a sinking body went into, how long it has been in it, how far under its middle is, and its drift.</summary>
        private WaterObject sea;
        private float wet, sunk, seaDrift;

        /// <summary>How fast a sinking body goes down once it stops bobbing, pixels a second.</summary>
        private const float SinkSpeed = 38.0f;

        /// <summary>Fraction of its rise or fall a floating body keeps each second. Water is thick.</summary>
        private const float FloatDrag = 0.30f;

        /// <summary>How hard water pushes a floating body back up, per fraction of it that is under.</summary>
        private const float FloatBuoyancy = 4800.0f;

        /// <summary>Pixels a second a rider makes a boat go. "Llevo el remo de proa" is the verb of a crossing.</summary>
        private const float RowSpeed = 210.0f;

        /// <summary>Where a floating body really is, under the whole pixels it is drawn at; NaN until it floats.</summary>
        private Vector2 exact = new Vector2(float.NaN, float.NaN);

        /// <summary>True while a log lies against what stopped it, so the trace says it once.</summary>
        private bool resting;

        /// <summary>The part of a pixel a shove has given and the rounding has not yet spent.</summary>
        private float shoveCarry;

        /// <summary>False for a log: a rider is carried, never drives it, and afloat it keeps what it was given.</summary>
        private readonly bool steers;

        /// <summary>Pixels a second a log afloat goes on with from its last shove, dying away in the water.</summary>
        private float drift;

        /// <summary>Share of its drift a log keeps each second, and the most a shove gives it.</summary>
        private const float DriftKeep = 0.6f;
        private const float MostDrift = 140.0f;

        /// <summary>A man standing on a floating body presses it this much lower: it sinks a little under him.</summary>
        private const float RiderPress = 600.0f;


        /// <summary>How far the last blocked-check says the crate must rise to sit on the slope it is being pushed onto.</summary>
        private int stepUp;

        /// <summary>Whatever the crate last landed on, so it can ride it if that thing moves.</summary>
        private StillObject support;

        /// <summary>What this crate is resting on, so that thing knows the crate is its load and not its lid.</summary>
        public StillObject Support { get { return support; } }

        /// <summary>Whole pixels the crate was carried this frame, passed on to anything standing on it.</summary>
        private Vector2 carried;

        /// <summary>True while a ceiling is holding the crate back, so the trace says it once rather than every frame.</summary>
        private bool ceilingBlocked;

        //--- A cart's wheel, where each hub is in the picture, and how far they have turned.
        private readonly Texture2D wheel;
        private readonly Vector2[] wheelsAt;
        private float wheelTurn;
        private float wheelX = float.NaN;
        private readonly RolledSkin skin;

        //--- A round body's picture (and its cracked one) lit in relief as it rolls.
        private readonly ReliefPicture relief, crackedRelief;

        //--- A dragged body (Drags over zero): its give catches and lets go stride by stride, and its picture rocks with it.
        private readonly float drags;
        private readonly Random dragRandom;
        private float strideLeft;
        private float stride = 1.0f;
        private float bite = 1.0f;
        private float rock;
        private int rockSide;

        public PushableObject(Texture2D textureImage, Vector2 position, PushableObjectModel model, UserControlledSprite player, Level level)
            : base(textureImage, position, model.Scale, player, Intent.Pushable)
        {
            this.level = level;
            this.minX = model.MinX;
            this.maxX = model.MaxX;
            this.rollSpeed = model.Rolls;

            //--- Any authored speed implies roundness, but a round thing may also simply sit there and
            //--- wait to be shoved, which no speed can express.
            this.isRoller = model.Round || model.Rolls != 0.0f;

            //--- A level that says nothing weighs one. Nothing may weigh nothing, or a shove divides by zero.
            this.weight = model.Weight > 0.0f ? model.Weight : 1.0f;

            this.floats = model.Floats;
            this.sinks = model.Sinks;
            this.passesLedges = model.PassesLedges;
            this.thuds = model.Thuds;
            this.steers = model.Steers ?? true;
            this.hanging = model.Hangs;
            this.waitsForSignal = !string.IsNullOrWhiteSpace(model.FallsOn);
            this.releaseSignal = model.ReleaseSignal;
            this.impactSignal = model.ImpactSignal;
            this.rope = model.Rope.HasValue ? new Vector2(model.Rope.Value.X, model.Rope.Value.Y) : (Vector2?)null;
            if (model.Tie.HasValue)
            {
                tie = new Vector2(model.Tie.Value.X, model.Tie.Value.Y);
                tieAt = model.TieAt.HasValue ? new Vector2(model.TieAt.Value.X, model.TieAt.Value.Y) : new Vector2(textureImage.Width * 0.5f, 0.0f);
                tieStrand = level.Content.Load<Texture2D>(@"Images\" + (string.IsNullOrWhiteSpace(model.TieTexture) ? "BP128LIANACORD" : model.TieTexture));
            }
            this.warns = model.Warns;
            this.sways = Math.Max(0.2f, model.Sways);

            if (!string.IsNullOrWhiteSpace(model.Wheel) && model.WheelAt != null && model.WheelAt.Length >= 2)
            {
                wheel = level.Content.Load<Texture2D>(@"Images\" + model.Wheel);
                wheelsAt = new Vector2[model.WheelAt.Length / 2];
                for (int i = 0; i < wheelsAt.Length; i++)
                {
                    wheelsAt[i] = new Vector2(model.WheelAt[i * 2], model.WheelAt[(i * 2) + 1]);
                }
            }

            if (wheel != null && !string.IsNullOrWhiteSpace(model.Skin) && model.SkinAxis != null && model.SkinAxis.Length >= 6)
            {
                skin = new RolledSkin(level.Content.Load<Texture2D>(@"Images\" + model.Skin), new Point(textureImage.Width, textureImage.Height), model.SkinAxis, model.SkinRound);
            }

            if (!string.IsNullOrWhiteSpace(model.Cracked))
            {
                Cracked = level.Content.Load<Texture2D>(@"Images\" + model.Cracked);
            }

            //--- Only a body drawn as one round picture: a wheeled one is drawn by its wheel and its skin.
            if (isRoller && wheel == null && (model.Relief ?? true))
            {
                relief = new ReliefPicture(ReliefPicture.Albedo(level.Content, model.TextureName, textureImage), true);
                crackedRelief = Cracked != null ? new ReliefPicture(ReliefPicture.Albedo(level.Content, model.Cracked, Cracked), true) : null;
            }

            FitBox(model.Box);
            boxAuthored = model.Box != null && model.Box.Length == 4;

            this.drags = MathHelper.Clamp(model.Drags, 0.0f, 1.0f);
            //--- Seeded by its name, not string.GetHashCode, which changes every run: runs stay repeatable.
            int seed = 17;
            foreach (char c in model.Id ?? "body")
            {
                seed = unchecked((seed * 31) + c);
            }
            this.dragRandom = new Random(seed & 0x7FFFFFFF);
        }

        /// <summary>The share of a shove a dragged body takes now: little while it catches on the ground, more as it breaks loose, at uneven strides.</summary>
        private float Grab(float pushed)
        {
            if (drags <= 0.0f)
            {
                return 1.0f;
            }

            strideLeft -= Math.Abs(pushed);
            if (strideLeft <= 0.0f)
            {
                stride = 14.0f + ((float)dragRandom.NextDouble() * 34.0f);
                bite = 0.12f + ((float)dragRandom.NextDouble() * 0.3f);
                strideLeft = stride;
            }

            //--- The first part of a stride it holds, the rest it slips; never a constant creep.
            float done = 1.0f - (strideLeft / stride);
            float give = done < 0.6f ? bite : 1.5f;
            rock = done < 0.6f ? done / 0.6f : 1.0f - ((done - 0.6f) / 0.4f);
            rockSide = Math.Sign(pushed);
            return MathHelper.Lerp(1.0f, give, drags);
        }

        /// <summary>Falls until something solid is under it, so the authored Y need only be roughly right.</summary>
        public override void Update(GameTime gameTime)
        {
            //--- Broken is gone from the world, or hidden till its machine makes it again.
            if (Broken)
            {
                return;
            }

            Vector2 before = position;

            if (Game2x4.Trace != null && ++placeTick % 20 == 0 && position != tracedAt)
            {
                Game2x4.Trace.WriteLine("    " + (Id ?? "body") + " is at " + (int)position.X + "," + (int)position.Y);
                tracedAt = position;
            }

            //--- A hung body is not falling, riding or rolling: it is nailed where the file put it
            //--- until something cuts it loose. After that it is an ordinary body again.
            if (hanging)
            {
                WatchForRelease(Motion.ClampStep((float)gameTime.ElapsedGameTime.TotalSeconds));
            }
            else if (Sink(gameTime))
            {
                UpdateGrip();
            }
            else
            {
                Settle(gameTime);
                Roll(gameTime);
                UpdateGrip();
            }

            //--- Remembered while it is resting, so the shadow stays on the ground it left rather than
            //--- travelling with it through the air. Same reading the player's contact shadow gives.
            if (support != null)
            {
                shadowGroundY = CollisionRectangle.Bottom;
            }

            //--- What this crate did this frame, so a crate stacked on it rides it exactly as it
            //--- rides a platform. A stack is then just supports all the way down.
            Displacement = position - before;

            //--- Turned by the ground it actually covered, whatever moved it — rolling, a shove, or
            //--- gravity down a face. Carried motion is taken off first: a rock riding a platform
            //--- sideways is being carried, not rolling, and should not spin.
            if (isRoller && wheel == null)
            {
                //--- A shove lands in the collision pass, before this method took its snapshot, so it
                //--- is banked there and spent here. Otherwise a pushed rock slid without turning.
                Turn(pendingTurn + Displacement.X - carried.X);
                pendingTurn = 0.0f;
            }
            else
            {
                //--- A round trunk lying into the depth turns its end and its skin as it rolls, never its picture.
                pendingTurn = 0.0f;
                Lean(Motion.ClampStep((float)gameTime.ElapsedGameTime.TotalSeconds));
                //--- From where it stood last frame, not this frame's snapshot: a shove or a pull lands in the collision pass, before the snapshot.
                if (wheel != null)
                {
                    if (!float.IsNaN(wheelX))
                    {
                        wheelTurn += (position.X - wheelX - carried.X) / (wheel.Width * 0.5f * scale);
                    }
                    wheelX = position.X;
                }

                if (Game2x4.Trace != null && Displacement != Vector2.Zero && ++shoveTick % 20 == 0)
                {
                    Game2x4.Trace.WriteLine("    " + (Id ?? "crate") + " at " + ((int)position.X) + "," + ((int)position.Y) + (support == null ? ", unsupported" : string.Empty));
                }
            }
        }

        /// <summary>Leans a resting crate along the surface under it, so a box on a hill is not a box in the air.</summary>
        private void Lean(float elapsed)
        {
            float target = 0.0f;
            ISurfaced surfaced = support as ISurfaced;

            if (surfaced != null)
            {
                float middle = CollisionRectangle.Center.X;
                float floor = CollisionRectangle.Bottom - StepHeight;
                float uphill;
                float downhill;

                //--- Measured across its own width rather than at a point: what the eye compares is the
                //--- base against the line it sits on, and a sample either side of the middle reads a
                //--- lip the crate half overhangs the same way the crate does.
                float reach = Math.Max(SlopeSample, CollisionRectangle.Width * 0.5f);

                if (TryHighestSurfaceY(surfaced, middle - reach, floor, out uphill)
                    && TryHighestSurfaceY(surfaced, middle + reach, floor, out downhill))
                {
                    target = (float)Math.Atan2(downhill - uphill, reach * 2.0f);
                }
            }

            //--- Going over an edge it leans out over the drop until it lands or floats.
            if (tipping != 0)
            {
                target = tipping * TipLean;
            }

            //--- A dragged body tips onto its leading edge as it catches and drops back as it slips; at rest it settles.
            target += drags * 0.07f * rock * rockSide;
            rock *= (float)Math.Pow(0.9f, elapsed * Motion.ReferenceFramesPerSecond);

            //--- Eased, not set: a crate dropped onto a hill should settle into the lean, and one
            //--- shoved over a crest should come back level as it goes rather than snapping flat.
            rotation += (target - rotation) * (1.0f - (float)Math.Pow(LeanEase, elapsed * Motion.ReferenceFramesPerSecond));

            if (Math.Abs(target - rotation) < 0.001f)
            {
                rotation = target;
            }
        }

        /// <summary>Cuts a hung body loose. Gravity has it from here and it behaves like any other.</summary>
        public void Release()
        {
            if (!hanging)
            {
                return;
            }

            hanging = false;
            swayAngle = 0.0f;
            Announce(releaseSignal);
        }

        /// <summary>Out of the world and hung at that point (its picture's top left), as a machine's ball is while inside it.</summary>
        public void Stow(Vector2 at)
        {
            Mend();
            Hidden = true;
            hanging = true;
            sea = null;
            position = at;
            support = null;
            rollSpeed = 0.0f;
            rollRemainder = 0.0f;
            rotation = 0.0f;
            fallSpeed = 0.0f;
            restingBottom = null;
            landRoll = null;
            shadowGroundY = float.MinValue;
        }

        /// <summary>Back in the world where it was stowed, falling with a little drift, and rolling at that speed once it lands.</summary>
        public void Drop(float roll, float drift)
        {
            Hidden = false;
            hanging = false;
            awake = true;
            rollSpeed = drift;
            landRoll = roll;
        }

        /// <summary>A body that Sinks, once in water: it bobs half under a while, drifting on from where it rolled in, then goes down slowly and is gone past the water's floor.</summary>
        private bool Sink(GameTime gameTime)
        {
            if (sinks <= 0.0f || Broken || level == null)
            {
                return false;
            }

            float elapsed = Motion.ClampStep((float)gameTime.ElapsedGameTime.TotalSeconds);
            Rectangle box = CollisionRectangle;

            if (sea == null)
            {
                sea = level.WaterUnder(box);
                if (sea == null || sea.Submersion(box) <= 0.0f)
                {
                    sea = null;
                    return false;
                }

                wet = 0.0f;
                sunk = box.Center.Y - sea.SurfaceAt(box.Center.X);
                seaDrift = rollSpeed;
                rollSpeed = 0.0f;
                fallSpeed = 0.0f;
                support = null;
                Game2x4.Trace?.WriteLine("    " + (Id ?? "body") + " goes into the water at " + (int)position.X + "," + (int)position.Y);
            }

            if (elapsed <= 0.0f)
            {
                return true;
            }

            wet += elapsed;
            if (wet < sinks)
            {
                //--- Afloat a while, a little under its middle, rocked by the swell.
                sunk += (6.0f - sunk) * (1.0f - (float)Math.Exp(-3.0f * elapsed));
            }
            else
            {
                sunk += SinkSpeed * MathHelper.Clamp((wet - sinks) / 1.5f, 0.0f, 1.0f) * elapsed;
            }

            seaDrift *= (float)Math.Exp(-0.9f * elapsed);
            float bob = 3.0f * (float)Math.Sin(wet * 2.6f) * MathHelper.Clamp(1.0f - ((wet - sinks) / 2.0f), 0.0f, 1.0f);
            position.X += seaDrift * elapsed;
            position.Y += sea.SurfaceAt(box.Center.X) + sunk + bob - box.Center.Y;

            if (box.Top > sea.CollisionRectangle.Bottom)
            {
                Broken = true;
                sea = null;
                Game2x4.Trace?.WriteLine("    " + (Id ?? "body") + " sank out of sight at " + (int)position.X);
            }

            return true;
        }

        /// <summary>Puts a signal on the bus, if the level named one for this moment.</summary>
        private void Announce(string signal)
        {
            if (!string.IsNullOrWhiteSpace(signal) && level != null)
            {
                level.Events.Publish(signal);
            }
        }

        /// <summary>
        /// A hung body with no signal named drops when the player walks into the column beneath it,
        /// which is the whole of the trap: the ceiling is the thing you did not look at.
        /// </summary>
        private void WatchForRelease(float elapsed)
        {
            if (waitsForSignal || Hidden || Player == null)
            {
                return;
            }

            Rectangle mine = CollisionRectangle;
            Rectangle body = Player.CollisionRectangle;

            //--- Warned: it shakes on its rope as he comes near, a little harder, till the rope parts (Fabio, 2026-11-25: no wide swing, then subtler).
            if (warns > 0.0f)
            {
                if (swayClock < 0.0f && Math.Abs(body.Center.X - mine.Center.X) < warns && Math.Abs(body.Bottom - mine.Bottom) < 700)
                {
                    swayClock = 0.0f;
                    Announce(Id == null ? null : Id + ".sways");
                }

                if (swayClock >= 0.0f)
                {
                    swayClock += elapsed;
                    float grown = MathHelper.Clamp(swayClock / sways, 0.0f, 1.0f);
                    float shake = (float)(Math.Sin(swayClock * MathHelper.TwoPi / 0.11f) + (0.5 * Math.Sin(swayClock * MathHelper.TwoPi / 0.17f)));
                    swayAngle = (0.002f + (0.006f * grown)) * shake;
                    if (swayClock >= sways)
                    {
                        Release();
                        return;
                    }
                }
            }

            if (body.Right > mine.Left && body.Left < mine.Right && body.Top >= mine.Bottom)
            {
                Release();
            }
        }

        /// <summary>
        /// Dangerous while the world is moving it — falling, rolling, or carried — and not while the
        /// player is merely shoving it about. Asked of what is driving it rather than of whether its
        /// position changed, or leaning on a fallen block to push it would count as being hit by it.
        /// </summary>
        public override bool HazardActive { get { return fallSpeed > 0.0f || rollSpeed != 0.0f || carried != Vector2.Zero; } }

        /// <summary>Passes a refusal down the stack: a crate cannot turn round, but what carries it can.</summary>
        public void TurnBackVertically()
        {
            IYieldsToLoad yielding = support as IYieldsToLoad;

            if (yielding != null)
            {
                yielding.TurnBackVertically();
            }
        }

        private void Settle(GameTime gameTime)
        {
            float elapsed = Motion.ClampStep((float)gameTime.ElapsedGameTime.TotalSeconds);
            if (elapsed <= 0.0f)
            {
                return;
            }

            //--- Before gravity, so a platform rising under the crate lifts it instead of being fallen through.
            RideSupport();

            //--- Water answers for it instead of the ground. A floating body has no support and no
            //--- landing: it is held at the surface by the same buoyancy that holds the player there,
            //--- and since it still sets Displacement it can be ridden and stacked exactly as ever.
            WaterObject water = floats && level != null ? level.WaterUnder(CollisionRectangle) : null;

            if (water != null)
            {
                tipping = 0;
                Float(water, elapsed);
                return;
            }

            afloat = false;

            //--- An authored Y that lands inside the ground would otherwise fall through it for ever,
            //--- since a surface above a body is never a landing. Put on top of it once instead.
            if (!placed)
            {
                PlaceOnGround();
            }

            if (CollectedByRiser())
            {
                return;
            }

            //--- Sitting on something is a state, not a fall that happens to stop. Letting gravity
            //--- re-land the crate every frame made it judder by a pixel on a descending platform,
            //--- and on the frames it missed it lost its support and was left behind at the reversal.
            if (SettleOnSupport() || HandOverSupport())
            {
                restingBottom = CollisionRectangle.Bottom;
                TipOff(elapsed);
                return;
            }

            fallSpeed = MathHelper.Clamp(fallSpeed + Gravity * elapsed, 0.0f, MaxFallSpeed);

            int step = (int)Math.Round(fallSpeed * elapsed);
            if (step <= 0)
            {
                //--- Support is left as it was: a resting crate only re-lands every other frame.
                return;
            }

            Rectangle current = CollisionRectangle;
            Rectangle moved = current;
            moved.Y += step;

            level.QuerySolids(moved, neighbours);

            int landing = int.MaxValue;
            StillObject landedOn = null;

            for (int i = 0; i < neighbours.Count; i++)
            {
                StillObject other = neighbours[i];

                //--- Only surfaces already below the crate count, so it never snaps up through one.
                if (ReferenceEquals(other, this) || !other.IsSolid)
                {
                    continue;
                }

                //--- Floor only: a strip over the body head is a ledge it is falling past, not a
                //--- landing, and answering with it hides the ground underneath entirely.
                int top;
                if (!TryGroundY(other, moved, out top, current.Bottom - StepHeight))
                {
                    continue;
                }

                //--- A platform climbing into the crate has already crossed its feet by the time the two
                //--- boxes overlap, so a surface strictly at or below them is never found and the lift
                //--- rises straight through. A riser may reach up by a step to collect the crate instead.
                int reach = other is IMotorised riser && riser.ActiveForMotion && riser.Speed.Y < 0.0f ? StepHeight : 0;

                //--- And within the step it actually took. A sloped piece is gated on its bounding box,
                //--- which for a hill is hundreds of pixels tall, so a body high inside that box was
                //--- landing on the surface far below the instant it was let go — it did not fall, it
                //--- arrived. The ground has to be inside the sweep, not merely somewhere under it.
                if (top >= current.Bottom - reach && top <= moved.Bottom && top < landing)
                {
                    landing = top;
                    landedOn = other;
                }
            }

            if (landing == int.MaxValue)
            {
                if (!restingBottom.HasValue)
                {
                    restingBottom = current.Bottom;
                }

                position.Y += step;
                support = null;

                //--- A crate shoved off the edge is gone. Swept rather than falling for ever, and
                //--- the restart rebuilds it from the level file like everything else.
                if (position.Y > OutOfWorldY)
                {
                    Broken = true;

                    if (Game2x4.Trace != null)
                    {
                        Game2x4.Trace.WriteLine("    " + (Id ?? "body") + " fell out of the world from " + ((int)position.X));
                    }
                }

                return;
            }

            support = landedOn;
            tipping = 0;

            //--- Collecting a crate is still a lift, so it obeys the lid like every other upward move.
            int rise = landing - current.Bottom;
            position.Y += rise < 0 ? -CeilingClearance(-rise) : rise;

            //--- Only a real fall lands. A crate settling a pixel onto a platform is not an impact,
            //--- and announcing one every time gravity nudged it would fire the thud all chapter.
            if (fallSpeed >= ImpactSpeed)
            {
                Announce(impactSignal);
            }

            //--- Old wood measured by the drop, not the speed: it reaches its top speed within a hand's height.
            float drop = restingBottom.HasValue ? landing - restingBottom.Value : 0.0f;
            restingBottom = landing;

            if (landRoll.HasValue)
            {
                rollSpeed = landRoll.Value;
                landRoll = null;
            }

            if (thuds && drop >= ThudDrop)
            {
                level.Thud(CollisionRectangle, drop);
            }

            if (drop > 0.0f)
            {
                landedOn.TakeDroppedLoad(drop, Id);

                if (BreaksOnLanding > 0.0f && drop >= BreaksOnLanding)
                {
                    RequestBreak("landed from a drop of " + (int)drop + "px");
                }
            }

            fallSpeed = 0.0f;
        }

        /// <summary>Bottom it last rested at, so a landing knows how far it fell. Null before it has rested or fallen.</summary>
        private int? restingBottom;

        /// <summary>True while it is riding water, so the trace says it once rather than every frame.</summary>
        private bool afloat;

        /// <summary>Borne by water, as a log in the river.</summary>
        public bool Afloat { get { return afloat; } }

        /// <summary>One frame afloat: buoyancy against how far under it is, and drag on what is left.</summary>
        /// <summary>True when his feet are on this deck, which is what lets him row it.</summary>
        private bool Carries(UserControlledSprite rider)
        {
            Rectangle body = rider.ContactRectangle;
            Rectangle deck = MeetBox(rider, body);

            return body.Right > deck.Left
                && body.Left < deck.Right
                && Math.Abs(body.Bottom - deck.Top) <= 6;
        }

        private void Float(WaterObject water, float elapsed)
        {
            float under = water.Submersion(CollisionRectangle);

            if (!afloat)
            {
                afloat = true;

                if (Game2x4.Trace != null)
                {
                    Game2x4.Trace.WriteLine("    " + (Id ?? "body") + " is afloat at " + ((int)position.X) + "," + ((int)position.Y));
                }
            }

            UserControlledSprite rider = Player != null && !Player.IsDead() && Carries(Player) ? Player : null;

            fallSpeed += (Gravity + (rider != null && !steers ? RiderPress : 0.0f) - (FloatBuoyancy * under)) * elapsed;
            fallSpeed = Motion.ApplyDrag(fallSpeed, FloatDrag, elapsed);
            fallSpeed = MathHelper.Clamp(fallSpeed, -MaxFallSpeed, MaxFallSpeed);

            //--- Afloat the motion is slow, often under a pixel a frame, so it is kept exact and only the drawn place is
            //--- rounded; rounded each frame, a log pushed gently in never sank to its line and a current never moved it.
            if (float.IsNaN(exact.X) || Math.Abs(exact.X - position.X) >= 1.0f || Math.Abs(exact.Y - position.Y) >= 1.0f)
            {
                exact = position;
            }

            exact.Y += fallSpeed * elapsed;
            position.Y = (float)Math.Round(exact.Y);

            //--- Rowed, and carried by the sea. Standing in a boat his steering drives the boat rather
            //--- than only his feet, which is the whole verb of a crossing and the only way to make
            //--- ground against a current; a boat that ignored the current would sit nailed to the tide.
            float shift = water.Current * elapsed;

            if (rider != null && steers)
            {
                shift += rider.Steering * RowSpeed * elapsed;
                rider.Aboard = true;
            }

            if (!steers)
            {
                shift += drift * elapsed;
                drift *= (float)Math.Pow(DriftKeep, elapsed);
            }

            float wasX = position.X;
            float target = (float)Math.Round(exact.X + shift);

            //--- A log comes to rest against a bank, a snag, another log: it does not float through them.
            if (!steers && target != position.X && IsBlocked(target))
            {
                if (!resting && Game2x4.Trace != null)
                {
                    Game2x4.Trace.WriteLine("    " + (Id ?? "body") + " comes to rest against something at " + ((int)position.X) + "," + ((int)position.Y));
                }

                resting = true;
                drift = 0.0f;
                target = position.X;
                exact.X = position.X;
            }
            else
            {
                resting = resting && target == position.X;
                exact.X += shift;
            }

            position.X = target;

            //--- A boat that moves out from under its passenger is not a boat.
            if (rider != null)
            {
                rider.Position = new Vector2(rider.Position.X + (position.X - wasX), rider.Position.Y);
            }

            //--- Nothing under it, so anything standing on it is riding the water rather than a ledge.
            support = null;
        }

        public override void HandleCollisions(Sprite sprite, float elapsed = 0, CollisionAxis axis = CollisionAxis.Both)
        {
            //--- A trap is stood in, so it has to be passable — and a passable solid returns from the
            //--- base before the push path, which is the same path a wall uses. Shoved here instead,
            //--- so it gives way and he still walks through it.
            if (!IsSolid && !Broken && ActiveInScreen && axis != CollisionAxis.Vertical)
            {
                ShoveThrough(sprite, elapsed);
                return;
            }

            base.HandleCollisions(sprite, elapsed, axis);
        }

        /// <summary>Moves a passable body by what the player walked into it, without ever blocking him.</summary>
        private void ShoveThrough(Sprite sprite, float elapsed)
        {
            UserControlledSprite pusher = sprite as UserControlledSprite;

            if (pusher == null || elapsed <= 0.0f || !CollisionRectangle.Intersects(sprite.CollisionRectangle))
            {
                return;
            }

            //--- Same footing a solid shove asks for: feet on something, or swimming into a float.
            if (!sprite.OnGround && !(afloat && pusher.InWater))
            {
                return;
            }

            //--- Driven by the ground he covered this frame, not by how deep he is in it. There is no
            //--- penetration to measure in something he can stand inside: the overlap grows to the
            //--- body's whole width and would fling it away on the frame he steps in.
            float shift = sprite.Direction.X * elapsed / weight;
            float target = (float)Math.Round(position.X + shift);

            if (maxX > minX)
            {
                target = MathHelper.Clamp(target, minX, maxX);
            }

            if (target == position.X || IsBlocked(target))
            {
                return;
            }

            position.X = target;

            if (Game2x4.Trace != null && ++shoveTick % 20 == 0)
            {
                Game2x4.Trace.WriteLine("    " + (Id ?? "body") + " shoved through to " + ((int)position.X));
            }
        }

        protected override void ResolveHorizontal(Sprite sprite, Vector2 depth)
        {
            UserControlledSprite pusher = sprite as UserControlledSprite;

            //--- A shove needs feet on something — except afloat, where there is nothing to brace
            //--- against and a raft is shifted by swimming into it. Without this a floating body is
            //--- a wall across the middle of the pool, which is the opposite of what it is for.
            bool canShove = pusher != null && (sprite.OnGround || (afloat && pusher.InWater));

            if (!canShove)
            {
                base.ResolveHorizontal(sprite, depth);
                return;
            }

            //--- Whether it gives or not, he is leaning on it, and that is his pose.
            pusher.PushAgainst(this);

            //--- Heavier things give less. The shove is divided by the weight and whatever the body
            //--- does not absorb ejects the player instead, so leaning on a boulder slows him down.
            float give = 1.0f / weight;
            float shift = -depth.X * give;
            shift *= Grab(shift);

            //--- Overlap comes in whole pixels, so a heavy body's share of one is under half and would round to nothing
            //--- every frame: anything over about two never moved. The fraction is kept, and it creeps.
            if (Math.Sign(shift) != Math.Sign(shoveCarry))
            {
                shoveCarry = 0.0f;
            }

            float target = position.X + shift + shoveCarry;

            if (maxX > minX)
            {
                target = MathHelper.Clamp(target, minX, maxX);
            }

            if (target == position.X || IsBlocked(target) && !ShoveRow((float)Math.Round(target) - position.X))
            {
                shoveCarry = 0.0f;
                base.ResolveHorizontal(sprite, depth);
                return;
            }

            float before = position.X;
            position.X = (float)Math.Round(target);
            shoveCarry = MathHelper.Clamp(target - position.X, -0.99f, 0.99f);

            //--- Whatever the body did not take comes out of the player, measured from what it actually
            //--- moved rather than what it was asked to. The body rounds to whole pixels, and the
            //--- fraction left over was enough overlap for the next pass to resolve upward instead —
            //--- which, against something this tall, put the player on top of it.
            float moved = position.X - before;
            sprite.Position = new Vector2(sprite.Position.X + depth.X + moved, sprite.Position.Y);

            //--- A round thing keeps what it was given. Momentum is the whole point of a boulder:
            //--- shove it and it goes on without you, then rolling resistance takes it back down.
            if (isRoller)
            {
                //--- From the pusher own speed, not from how far it was displaced. Taken from the
                //--- displacement, a body resting against someone standing perfectly still was handed
                //--- momentum every frame it touched him, and could never settle anywhere near him.
                float pushed = MathHelper.Clamp(sprite.CurrentVelocity.X / weight, -MaxRollSpeed, MaxRollSpeed);

                if (Math.Abs(pushed) > Math.Abs(rollSpeed))
                {
                    rollSpeed = pushed;
                }

                awake = true;
            }

            pendingTurn += moved;

            //--- A log shoved afloat goes on without him, as Limbo's does, until the water takes it back.
            if (afloat && !steers)
            {
                float given = MathHelper.Clamp(sprite.CurrentVelocity.X / weight, -MostDrift, MostDrift);

                if (Math.Abs(given) > Math.Abs(drift))
                {
                    drift = given;
                }
            }

            //--- Uphill: the crate rides up with the push. Downhill is left to gravity on the next frame.
            if (stepUp > 0)
            {
                position.Y -= stepUp;
                fallSpeed = 0.0f;
            }

            sprite.ReportHorizontalContact(depth.X);
            this.SpriteIsAbove = false;
        }

        /// <summary>
        /// Keeps the crate sitting exactly on the support it already had, following it up or down.
        /// False once that support has moved out from under it, which hands the crate back to gravity.
        /// </summary>
        private bool SettleOnSupport()
        {
            if (support == null || !support.IsSolid || support.Broken)
            {
                return false;
            }

            //--- Probed a few pixels down, because a crate resting exactly on a surface does not
            //--- overlap it, and because the support may have moved either way this frame.
            Rectangle probe = CollisionRectangle;
            probe.Y -= SettleReach;
            probe.Height += SettleReach * 2;

            int top;
            if (!TryGroundY(support, probe, out top, CollisionRectangle.Bottom - SettleReach))
            {
                //--- A support that has climbed clear above a crate pinned under a lid has not abandoned
                //--- it: it comes back down the same way it went up. Only one that moved out sideways lets go.
                return SupportRoseAbove() && CeilingClearance(1) == 0;
            }

            int drop = top - CollisionRectangle.Bottom;

            //--- A support that has risen past a crate held under a lid has not left it: it will come back
            //--- down to where the lid is holding it. Falling here drops the crate straight through that
            //--- platform, because a surface above the crate is never a landing. Asked of the lid rather
            //--- than of this frame's carry, which is already zero once the platform turns round.
            if (drop < -SettleReach)
            {
                return CeilingClearance(1) == 0;
            }

            if (Math.Abs(drop) > SettleReach)
            {
                return false;
            }

            //--- Pushed past its balance it slides off the edge by itself, leaning out, and drops once its end clears it.
            tipping = Overhang(CollisionRectangle, top);

            //--- Settling upward is a lift like any other and obeys the same ceiling. Without this the
            //--- crate creeps through a lid a pixel at a time, since a slow platform stays inside SettleReach.
            if (drop < 0)
            {
                drop = -CeilingClearance(-drop);
            }

            position.Y += drop;
            fallSpeed = 0.0f;
            return true;
        }

        /// <summary>
        /// Which way a flat body resting at top would go over an edge: 0 when it balances, with ground under its middle or under
        /// both its ends (a plank across a gap); else the side with nothing under it. Fabio, 2026-12-12: L3's gorge log stayed
        /// level on the lip by one corner, "no weight, no real gravity". A round body goes by its middle already (TryGroundY).
        /// </summary>
        private int Overhang(Rectangle box, int top)
        {
            if (isRoller || level == null || hanging)
            {
                return 0;
            }

            int inset = Math.Min(FootInset, box.Width / 4);
            int reach = Math.Max(StepHeight, box.Height / 2);
            if (GroundAt(box.Center.X, top, reach))
            {
                return 0;
            }

            bool west = GroundAt(box.Left + inset, top, reach);
            bool east = GroundAt(box.Right - inset, top, reach);
            return west == east ? 0 : (west ? 1 : -1);
        }

        /// <summary>True when something solid offers ground at x no higher than a step over top and no lower than reach under it.</summary>
        private bool GroundAt(int x, int top, int reach)
        {
            Rectangle probe = new Rectangle(x, top - StepHeight, 1, StepHeight + reach);
            level.QuerySolids(probe, underfoot);

            for (int i = 0; i < underfoot.Count; i++)
            {
                StillObject other = underfoot[i];
                int y;

                if (!ReferenceEquals(other, this) && other.IsSolid && !other.Broken && TryGroundY(other, probe, out y, top - StepHeight) && y <= top + reach)
                {
                    return true;
                }
            }

            return false;
        }

        /// <summary>Resting past its balance, it slides toward the open side until its end leaves the edge and gravity has it.</summary>
        private void TipOff(float elapsed)
        {
            if (tipping == 0 || support == null)
            {
                return;
            }

            float target = (float)Math.Round(position.X + (tipping * TipSlide * elapsed));
            if (!IsBlocked(target))
            {
                position.X = target;
            }
        }

        /// <summary>Off the end of one ground piece onto the next, which may start a few pixels higher: carried across rather than dropped into it, since a surface above its feet is never a landing.</summary>
        private bool HandOverSupport()
        {
            if (support == null || level == null)
            {
                return false;
            }

            Rectangle probe = CollisionRectangle;
            probe.Y -= SettleReach;
            probe.Height += SettleReach * 2;
            level.QuerySolids(probe, neighbours);

            int bottom = CollisionRectangle.Bottom;
            int best = int.MaxValue;
            StillObject next = null;

            for (int i = 0; i < neighbours.Count; i++)
            {
                StillObject other = neighbours[i];

                if (ReferenceEquals(other, this) || ReferenceEquals(other, support) || !other.IsSolid || other.Broken)
                {
                    continue;
                }

                int top;
                if (TryGroundY(other, probe, out top, bottom - StepHeight) && top >= bottom - StepHeight && top <= bottom + SettleReach && top < best)
                {
                    best = top;
                    next = other;
                }
            }

            if (next == null)
            {
                return false;
            }

            int drop = best - bottom;
            position.Y += drop < 0 ? -CeilingClearance(-drop) : drop;
            support = next;
            fallSpeed = 0.0f;
            return true;
        }

        /// <summary>A platform rising into a body that rests on something else takes it up; resting, it was only ever asked of its own support, and the deck rose straight through it.</summary>
        private bool CollectedByRiser()
        {
            if (level == null)
            {
                return false;
            }

            Rectangle here = CollisionRectangle;
            level.QuerySolids(here, neighbours);

            for (int i = 0; i < neighbours.Count; i++)
            {
                StillObject other = neighbours[i];

                if (ReferenceEquals(other, this) || ReferenceEquals(other, support) || !other.IsSolid
                    || !(other is IMotorised riser) || !riser.ActiveForMotion || riser.Speed.Y >= 0.0f)
                {
                    continue;
                }

                int top;
                if (TryGroundY(other, here, out top, here.Bottom - StepHeight) && top < here.Bottom && top >= here.Bottom - StepHeight)
                {
                    support = other;
                    position.Y -= CeilingClearance(here.Bottom - top);
                    fallSpeed = 0.0f;
                    return true;
                }
            }

            return false;
        }

        /// <summary>Lifts a body that was authored inside the ground onto the surface it is buried in.</summary>
        private void PlaceOnGround()
        {
            placed = true;

            if (level == null)
            {
                return;
            }

            Rectangle box = CollisionRectangle;
            level.QuerySolids(box, neighbours);

            int highest = int.MaxValue;

            for (int i = 0; i < neighbours.Count; i++)
            {
                StillObject other = neighbours[i];

                if (ReferenceEquals(other, this) || !other.IsSolid)
                {
                    continue;
                }

                //--- Only a surface the body is actually buried in. One at or above its head is a lid it
                //--- has already fallen past, and one at or below its feet is the ordinary case.
                int top;
                if (!TryGroundY(other, box, out top, box.Top) || top <= box.Top || top >= box.Bottom)
                {
                    continue;
                }

                if (top < highest)
                {
                    highest = top;
                }
            }

            if (highest == int.MaxValue)
            {
                return;
            }

            position.Y += highest - box.Bottom;

            if (Game2x4.Trace != null)
            {
                Game2x4.Trace.WriteLine("    " + (Id ?? "body") + " was authored inside the ground and put on top of it at " + ((int)position.X) + "," + ((int)position.Y));
            }
        }

        /// <summary>Moves the crate with whatever it is standing on, so a support cannot slide out from under it.</summary>
        private void RideSupport()
        {
            carried = Vector2.Zero;

            //--- Any solid that moved will do, not only a motor: a crate riding a crate riding a
            //--- platform is a stack, and each one carries the one above it the same way.
            if (support == null)
            {
                return;
            }

            //--- What the support actually did last frame, rather than what its motor intended. A
            //--- platform rounds its own position to whole pixels, so this is already whole pixels
            //--- and a rider cannot drift a fraction away from the thing it stands on.
            int dx = (int)support.Displacement.X;
            int dy = (int)support.Displacement.Y;

            //--- Only lifted, never lowered. Riding a descending platform down would put the crate
            //--- below the surface it is standing on, the landing check would find no ground at or
            //--- under it, and the crate would drop into free fall and outrun the platform.
            //--- Following a platform down is gravity's job, and gravity is faster than any of them.
            if (dy > 0)
            {
                dy = 0;
            }

            //--- A rising support may not drive the crate into a ceiling. The crate's mass is not
            //--- discarded: the support is turned back, and a carried crate passes that refusal on
            //--- to its own support, so a whole stack stops as one column against the lid.
            if (dy < 0)
            {
                int room = CeilingClearance(-dy);

                if (room < -dy)
                {
                    if (Game2x4.Trace != null && !ceilingBlocked)
                    {
                        Game2x4.Trace.WriteLine("    crate " + (Id ?? "unnamed") + " stopped by a ceiling at " + (int)position.X + "," + (int)position.Y);
                    }

                    IYieldsToLoad yielding = support as IYieldsToLoad;

                    if (yielding != null)
                    {
                        yielding.TurnBackVertically();
                    }
                }

                ceilingBlocked = room < -dy;
                dy = -room;
            }
            else
            {
                ceilingBlocked = false;
            }

            if (dx == 0 && dy == 0)
            {
                return;
            }

            //--- Rails bound where the player may shove a crate, not where a machine may carry one.
            //--- Clamping here would have a railed crate slide along a platform it is riding.
            carried = new Vector2(dx, dy);

            position.X += dx;
            position.Y += dy;
        }

        /// <summary>True when the support has risen clear above the crate rather than moved out from under it.</summary>
        private bool SupportRoseAbove()
        {
            Rectangle mine = CollisionRectangle;
            Rectangle box = support.CollisionRectangle;

            return box.Bottom <= mine.Top && box.Right > mine.Left && box.Left < mine.Right;
        }

        /// <summary>Free space above the crate, capped at the rise asked for. The level owns the rules.</summary>
        private int CeilingClearance(int rise)
        {
            return level.ClearanceAbove(CollisionRectangle, rise, this, support);
        }

        /// <summary>Passes the crate's own ride on to whatever is standing on it.</summary>
        protected override void ResolveVertical(Sprite sprite, Vector2 depth)
        {
            //--- Come down on a body standing on the ground, it puts him out to the nearer side. Pressed down, he went through the floor,
            //--- which is only a line under his feet (Fabio, 2026-11-01: the deadfall's log landing on him).
            if (depth.Y > 0.0f && sprite.OnGround)
            {
                Rectangle mine = CollisionRectangle;
                Rectangle body = sprite.CollisionRectangle;
                int aside = body.Center.X < mine.Center.X ? mine.Left - body.Right : mine.Right - body.Left;
                base.ResolveHorizontal(sprite, new Vector2(aside, 0.0f));
                return;
            }

            base.ResolveVertical(sprite, depth);

            //--- Only a body resting on top, never one that hit the underside.
            if (depth.Y < 0.0f && carried != Vector2.Zero)
            {
                sprite.Position = new Vector2(sprite.Position.X + carried.X, sprite.Position.Y + carried.Y);
            }
        }

        /// <summary>
        /// Top of the ground this solid actually offers under a footprint, which for a sloped object is
        /// its surface line rather than its box. A piece may carry several strips, and the highest of
        /// them is not always the floor: <paramref name="notAbove"/> discards anything overhead, so a
        /// body looking for what to land on cannot be answered with a ledge above its own head.
        /// </summary>
        private bool TryGroundY(StillObject other, Rectangle footprint, out int top, float notAbove = float.MinValue)
        {
            top = 0;

            if (passesLedges && other.OneWay)
            {
                return false;
            }

            ISurfaced surfaced = other as ISurfaced;
            if (surfaced == null)
            {
                top = other.CollisionRectangle.Top;

                //--- A ball stands on a box only where its middle is over it; past the edge it rolls off, as it does off a slope.
                if (isRoller && (footprint.Center.X < other.CollisionRectangle.Left || footprint.Center.X >= other.CollisionRectangle.Right))
                {
                    return false;
                }

                return other.CollisionRectangle.Intersects(footprint);
            }

            if (!other.CollisionRectangle.Intersects(footprint))
            {
                return false;
            }

            int inset = Math.Min(FootInset, footprint.Width / 4);
            float highest = float.MaxValue;
            bool found = false;

            //--- A flat bottom rests on the highest line under its whole width, so it balances on a rise
            //--- instead of sinking into it. A round one touches at a single point, and taking its
            //--- uphill edge instead left it floating there — and fighting whatever put it back down,
            //--- a pixel up and a pixel down, every frame it crossed a slope.
            float[] samples = isRoller
                ? new float[] { footprint.Center.X }
                : new float[] { footprint.Left + inset, footprint.Center.X, footprint.Right - inset };
            for (int s = 0; s < surfaced.Surfaces.Count; s++)
            {
                for (int i = 0; i < samples.Length; i++)
                {
                    float y;
                    float slope;
                    if (SurfaceSolver.TryGetSurfaceY(surfaced.Surfaces[s], samples[i], out y, out slope, notAbove) && y >= notAbove && y < highest)
                    {
                        highest = y;
                        found = true;
                    }
                }
            }

            top = (int)Math.Round(highest);
            return found;
        }

        /// <summary>A round body shoved into another round one shoves that one on, and it the next: a row of balls goes together
        /// (Fabio's head mill, 2026-11-21: its balls gathered against each other and stood as a wall).</summary>
        private bool ShoveRow(float dx)
        {
            PushableObject next = blocker;
            if (dx == 0.0f || !isRoller || next == null || !next.isRoller || next.hanging || !next.Nudge(dx, 4))
            {
                return false;
            }

            return !IsBlocked(position.X + dx);
        }

        /// <summary>Moves a round body dx along its ground if it can go, shoving on the round ones in its way, up to depth more.</summary>
        private bool Nudge(float dx, int depth)
        {
            float target = (float)Math.Round(position.X + dx);
            if (IsBlocked(target))
            {
                PushableObject next = blocker;
                if (depth <= 0 || next == null || !next.isRoller || next.hanging || !next.Nudge(dx, depth - 1) || IsBlocked(target))
                {
                    return false;
                }
            }

            if (stepUp > 0)
            {
                position.Y -= stepUp;
            }

            pendingTurn += target - position.X;
            position.X = target;
            awake = true;
            return true;
        }

        /// <summary>True when another solid already occupies where the crate would land. A surface it can be shoved up onto is not one.</summary>
        private bool IsBlocked(float targetX)
        {
            blocker = null;
            Rectangle moved = CollisionRectangle;
            moved.X += (int)Math.Round(targetX - position.X);

            level.QuerySolids(moved, neighbours);
            stepUp = 0;

            for (int i = 0; i < neighbours.Count; i++)
            {
                StillObject other = neighbours[i];

                if (ReferenceEquals(other, this) || !other.IsSolid || !other.CollisionRectangle.Intersects(moved) || other.OneWay)
                {
                    continue;
                }

                //--- A box is a wall wherever it overlaps; a slope is only a wall where it rises faster than the crate can climb.
                if (!(other is ISurfaced))
                {
                    //--- A box wholly behind its middle is one it is leaving: neither wall nor step. Read as a step, it lifted a rock tipping off a ledge back on top, over and over.
                    bool leaving = targetX > position.X
                        ? other.CollisionRectangle.Right <= moved.Center.X
                        : other.CollisionRectangle.Left >= moved.Center.X;

                    if (leaving)
                    {
                        continue;
                    }

                    //--- Except where the overlap is only the floor. A rising platform laps a pixel
                    //--- or two over the crate standing on it, and reading that as a wall left the
                    //--- crate unpushable for the whole of the ascent.
                    int lip = moved.Bottom - other.CollisionRectangle.Top;

                    if (lip <= SettleReach)
                    {
                        continue;
                    }

                    //--- A low box is a step, as a gentle rise is: shoved up onto it, not stopped by a 5px lip.
                    if (lip <= StepHeight)
                    {
                        stepUp = Math.Max(stepUp, lip);
                        continue;
                    }

                    blocker = other as PushableObject;
                    return true;
                }

                //--- Asked of the segments rather than of a height read off the whole piece, and asked
                //--- the same way the player asks it. A traced outline runs up and over, so the topmost
                //--- line at an x is a ledge as often as it is the ground: reading that as the answer
                //--- let a rock through a face that happened to stand under an overhang.
                ISurfaced surfaced = (ISurfaced)other;
                float way = targetX - position.X;

                for (int s = 0; s < surfaced.Surfaces.Count; s++)
                {
                    float push;
                    float climb;

                    if (SurfaceSolver.TryWall(surfaced.Surfaces[s], moved, moved.Bottom, StepHeight, way, out push, out climb))
                    {
                        return true;
                    }

                    if (climb > stepUp)
                    {
                        stepUp = (int)Math.Round(climb);
                    }
                }
            }

            return false;
        }
    }
}
