using System;
using System.Collections.Generic;
using System.Linq;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Services.Combat;
using PMGuanabo2x4.Models;
using PMGuanabo2x4.Services;
using PMGuanabo2x4.Services.Actors;
using PMGuanabo2x4.Services.Physics;
using PMGuanabo2x4.Services.Sheets;
using PMGuanabo2x4.Sprites.Characters;

namespace PMGuanabo2x4.Sprites
{
    public class EvolvedAutomatedSprite : Sprite
    {
        readonly UserControlledSprite player;

        //--- False means it passes through the player rather than ejecting him from its body.
        private readonly bool solid;

        //--- Throttles the --trace line; sixty a second is unreadable.
        private int traceTick;
        private Level level;
        public string AttackCueName { get; set; }
        public string DieCueName { get; set; }
        public string JumpCueName { get; set; }
        public string TakeHitCueName { get; set; }
        public string ThrowLowCueName { get; set; }

        //--- Two unread drag constants dropped; the longer 0.63s jump arc lives in the profile.
        private readonly MovementProfile physics = MovementProfile.CreateEvolvedFoe();

        //--- Reused each step so the broadphase query does not allocate.
        private readonly List<StillObject> solidCandidates = new List<StillObject>();

        //--- Resolved once at construction; these were loaded from a property getter on every
        //--- attack frame, reaching through the Game2x4.currentLevelComponent static to do it.
        private readonly Texture2D flameTexture;
        private readonly Texture2D lowProjectileTexture;

        /// <summary>Set from the character: a flier is never pulled down.</summary>
        private readonly bool flies;
        private readonly Vector2 defaultVelocity = new Vector2(100, 0);
        bool wantsToJump = false;
        bool wantsToThrow = false;
        bool wantsToThrowLow = false;
        private bool wasJumping;
        private float jumpTime;
        private bool falling = false;
        private int fallingDelay = 2333;
        private int fallingDownTime = 0;
        private int takeHitDelay = 999;//--- time that takes to do the loop or iterate through frames !!!
        private int takeHitTime = 0;
        private bool takingHit = false;
        private int bleedingDelay = 453;
        private int bleedingTime = 0;
        private bool bleeding = false;
        //---
        private int attackDelay = 1999;
        private int attackCountDown = 0;

        /// <summary>Decides what this actor wants each time it is free to choose.</summary>
        private readonly Brain brain;
        private readonly ActorContext context;
        private SpriteState currentState = SpriteState.Walk;
        private bool loopStatus = true;
        private bool isAlive = true;
        private int currentLife = 50;
        private bool forceReadFrame = true;
        private SpriteSheetState currentSheetState;
        private List<SpriteSheetState> sheetStatesInfo;

        public EvolvedAutomatedSprite(
            Texture2D textureImage,
            Character character,
            Vector2 position,
            int collisionOffset,
            Point currentFrame,
            Vector2 speed,
            UserControlledSprite player,
            Level level)
            : base(textureImage, position, character.FrameSize, collisionOffset, currentFrame, character.SheetSize, speed, character.MillisecondsPerFrame, character.TakeHitCueName, 999, character.Scale)
        {
            this.player = player;
            this.level = level;
            this.flameTexture = level.Content.Load<Texture2D>(@"Images\SM005FRT");
            this.lowProjectileTexture = level.Content.Load<Texture2D>(@"Images\SM006THRLW");
            this.flies = character.Flies;
            StepHeight = physics.StepHeight;
            MaxWalkableSlopeDegrees = physics.MaxWalkableSlopeDegrees;
            //--- A baked table wins; the list below is the fallback, in the sheet's own row order.
            if (!AnimationTable.TryLoad(character.TextureName, out this.sheetStatesInfo))
            {
                this.sheetStatesInfo = HandTypedStates();
            }

            AnimationTable.CheckCoverage(character.TextureName, this.sheetStatesInfo, PlayableStates);

            //--- Behaviour is data now. A character without a Brain gets the old one: attack within 500, else walk.
            this.brain = Brain.FromModel(character.Brain);
            this.context = new ActorContext();

            foreach (Behavior b in this.brain.Behaviors)
            {
                if (b is RangedAttackBehavior ranged)
                {
                    this.attackDelay = ranged.CooldownMilliseconds;
                    break;
                }
            }

            //--- The opening row is looked up, not counted to. Index 2 was Stand in the hand-typed
            //--- table and threw the moment a sheet had fewer rows, which a one-row flier does.
            this.currentSheetState = StartingRow(SpriteState.Walk);
            this.defaultVelocity = speed;
            this.currentState = SpriteState.Walk;
            this.AttackCueName = character.AttackCueName;
            this.DieCueName = character.DieCueName;
            this.JumpCueName = character.JumpCueName;
            this.TakeHitCueName = character.TakeHitCueName;
            this.ThrowLowCueName = character.ThrowLowCueName;
            this.attackCountDown = this.attackDelay;
            this.currentLife = character.MaxBlood;
            this.isForDebug = character.IsForDebug;
            this.DrawDepth = character.DrawDepth;
            this.solid = character.Solid;

            this.RestoreBehavior(); // need to establish the expected behaviour here and the current look-at value, otherwise on its first attack currentLookAt will not have been initialzed.
        }

        /// <summary>Every state this actor can enter, so a sheet missing one is reported rather than silently wrong.</summary>
        private static readonly SpriteState[] PlayableStates =
        {
            SpriteState.Walk, SpriteState.Spit, SpriteState.Stand, SpriteState.Jump,
            SpriteState.ThrowLow, SpriteState.TakeHit, SpriteState.OutOfBlood,
        };

        /// <summary>The row to open on: the wanted state if the sheet has it, otherwise the first row it does have.</summary>
        private SpriteSheetState StartingRow(SpriteState wanted)
        {
            int row = RowFor(wanted);
            return sheetStatesInfo[row < 0 ? 0 : row];
        }

        /// <summary>Row this state plays, or -1 when the sheet has no row for it.</summary>
        private int RowFor(SpriteState state)
        {
            for (int i = 0; i < sheetStatesInfo.Count; i++)
            {
                if (sheetStatesInfo[i].State == state)
                {
                    return i;
                }
            }

            return -1;
        }

        private static List<SpriteSheetState> HandTypedStates()
        {
            return new List<SpriteSheetState>() {
                new SpriteSheetState(){ State = SpriteState.Walk, FrameWidth = 90, FrameLength = 7, Loop = true},//Walk
                new SpriteSheetState(){ State = SpriteState.Spit, FrameWidth = 90, FrameLength = 6},//Throw flame
                new SpriteSheetState(){ State = SpriteState.Stand, FrameWidth = 70, FrameLength = 4, Loop = true},//Stand
                new SpriteSheetState(){ State = SpriteState.Jump, FrameWidth = 80, FrameLength = 5},//Jump
                new SpriteSheetState(){ State = SpriteState.ThrowLow, FrameWidth = 100, FrameLength = 5},//Throw low
                new SpriteSheetState(){ State = SpriteState.TakeHit, FrameWidth = 55, FrameLength = 10},//Take Hit
                new SpriteSheetState(){ State = SpriteState.OutOfBlood, FrameWidth = 80, FrameLength = 5},//Out of blood
            };
        }

        public SpriteState State
        {
            get { return currentState; }
            set { currentState = value; }
        }

        public override Vector2 Direction
        {
            get { return Velocity; }
        }

        private FlyingSprite Flame
        {
            get
            {
                bool playerOnTheLeft = this.player.Circle.Center.X < this.Circle.Center.X;
                Vector2 speed = new Vector2(playerOnTheLeft ? -5 : 5, 0);
                Vector2 shotOffSet = new Vector2(playerOnTheLeft ? -5 : 112, 39 * this.scale);

                var sheetSize = new Point(6, 1);
                var frameSize = new Point(35, 27);
                var scale = 1.0f;

                return new FlyingSprite(
                    flameTexture,
                    position + shotOffSet,
                    frameSize,
                    5,
                    new Point(0, 0),
                    sheetSize,
                    speed,
                    60,
                    scale,
                    SpriteState.Spit.ToString());
            }
        }

        private FlyingSprite LowProjectile
        {
            get
            {
                bool playerOnTheLeft = this.player.Circle.Center.X < this.Circle.Center.X;
                Vector2 speed = new Vector2(playerOnTheLeft ? -4 : 4, 0);
                Vector2 shotOffSet = new Vector2(playerOnTheLeft ? -5 : 112, 53 * this.scale);

                var sheetSize = new Point(4, 1);
                var frameSize = new Point(54, 31);
                var scale = 1.0f;

                return new FlyingSprite(
                    lowProjectileTexture,
                    position + shotOffSet,
                    frameSize,
                    5,
                    new Point(0, 0),
                    sheetSize,
                    speed,
                    60,
                    scale,
                    SpriteState.ThrowLow.ToString());
            }
        }

        public override void Update(GameTime gameTime, Rectangle clientBounds)
        {
            this.EnforcePhysics(gameTime);
            this.Attack(gameTime);
            this.ThrowFlame(gameTime);
            this.ThrowLow(gameTime);
            this.DoJump(gameTime);
            this.EndureDamage(gameTime, clientBounds);
            this.ReadFrame(gameTime);

            if (this.isForDebug && Game2x4.Trace != null && ++this.traceTick % 20 == 0)
            {
                Game2x4.Trace.WriteLine(this.brain.RunningBehavior
                    + "  me=" + this.Position.X.ToString("F0") + "," + this.Position.Y.ToString("F0")
                    + "  you=" + this.player.Position.X.ToString("F0") + "," + this.player.Position.Y.ToString("F0")
                    + "  dx=" + ((int)this.context.DistanceX) + "  dy=" + ((int)this.context.DistanceY)
                    + "  state=" + this.currentState + "  frame=" + this.currentFrame.X);
            }
        }

        public override void Draw(GameTime gameTime, SpriteBatch spriteBatch)
        {
            base.Draw(gameTime, spriteBatch);
        }

        private void MoveAndCollide(float elapsed)
        {
            this.level.QuerySolids(SweptBounds(elapsed), solidCandidates);

            //--- Rounded as part of each move, before resolving; see UserControlledSprite.
            Position = new Vector2((float)Math.Round(Position.X + Velocity.X * elapsed), Position.Y);
            for (int i = 0; i < solidCandidates.Count; i++)
            {
                solidCandidates[i].HandleCollisions(this, elapsed, CollisionAxis.Horizontal);
            }

            Position = new Vector2(Position.X, (float)Math.Round(Position.Y + Velocity.Y * elapsed));
            for (int i = 0; i < solidCandidates.Count; i++)
            {
                solidCandidates[i].HandleCollisions(this, elapsed, CollisionAxis.Vertical);
            }

            // Save the new bounds bottom.
            previousBottom = CollisionRectangle.Bottom;

            // Handle collisions with the player
            if (this.solid && CollisionRectangle.Intersects(this.player.CollisionRectangle))
            {
                Vector2 depth = GeometryExtensions.GetIntersectionDepth(this.player.CollisionRectangle, this.CollisionRectangle);
                if (depth != Vector2.Zero)
                {
                    float absDepthX = Math.Abs(depth.X);
                    float absDepthY = Math.Abs(depth.Y);

                    if (absDepthY < absDepthX)
                    {
                        this.player.Position = new Vector2(this.player.Position.X, this.player.Position.Y + depth.Y);
                        this.player.Bounce();
                    }
                    else /*if (absDepthY >= absDepthX)*/
                    {
                        this.player.Position = new Vector2(this.player.Position.X + depth.X, this.player.Position.Y);
                    }
                }
            }
        }

        private void EnforcePhysics(GameTime gameTime)
        {
            float elapsed = Motion.ClampStep((float)gameTime.ElapsedGameTime.TotalSeconds);
            if (elapsed <= 0.0f)
            {
                return;
            }

            BeginPhysicsStep();

            //--- A flier keeps the altitude it was authored at. Nothing here makes it climb or dive;
            //--- it simply is not pulled down, which is enough for something that circles and leaves.
            if (!flies)
            {
                Velocity.Y = MathHelper.Clamp(Velocity.Y + physics.Gravity * elapsed, -physics.MaxFallSpeed, physics.MaxFallSpeed);
            }

            Velocity.X = MathHelper.Clamp(Velocity.X, -physics.MaxMoveSpeed, physics.MaxMoveSpeed);

            this.MoveAndCollide(elapsed);

            if (ContactBelow || ContactAbove)
            {
                Velocity.Y = 0;
            }
        }

        /// <summary>Decides what this actor wants. The choice comes from its brain; the actions below carry it out.</summary>
        private void Attack(GameTime gameTime)
        {
            //--- Filled before anything can return: the context describes the world, not the decision,
            //--- and anything reading it on a frame the actor happened not to think found it empty.
            context.Actor = this;
            context.Player = this.player;
            context.Level = this.level;
            context.ElapsedMilliseconds = gameTime.ElapsedGameTime.Milliseconds;

            // if can attack - move to method
            if (currentState == SpriteState.OutOfBlood || currentState == SpriteState.Dead || currentState == SpriteState.TakeHit)
            {
                return;
            }

            //--- Intents are left alone while an action runs; a jump spans frames and rethinking would cut it short.
            if (attackCountDown > 0)
            {
                attackCountDown -= gameTime.ElapsedGameTime.Milliseconds;
                return;
            }

            brain.Think(context);

            //--- Movement first, so facing is applied over it rather than derived from it.
            if (context.Intent.Move.HasValue)
            {
                Velocity.X = context.Intent.Move.Value * Math.Abs(defaultVelocity.X);
            }

            //--- Only a flier steers vertically. Anything else has its Y owned by gravity and the ground.
            if (flies && context.Intent.MoveY.HasValue)
            {
                Velocity.Y = context.Intent.MoveY.Value * Math.Abs(defaultVelocity.X);
            }

            if (context.Intent.FacePlayer == true)
            {
                this.FacePlayer();
            }
            else if (context.Intent.FacePlayer == false)
            {
                this.FaceAwayFromPlayer();
            }

            //--- After facing, because Turn reverses a velocity that points away from the player.
            if (flies)
            {
                this.SteerAround(context);
            }

            this.wantsToThrow = context.Intent.Throw;
            this.wantsToThrowLow = context.Intent.ThrowLow;
            this.wantsToJump = context.Intent.Jump;
        }

        /// <summary>Pixels a detour keeps between a flier and the end of what it is going round.</summary>
        private const float DetourMargin = 12.0f;

        /// <summary>Seconds a detour may take before the brain steers again.</summary>
        private const float DetourSeconds = 2.5f;

        /// <summary>Where a flier heads instead of where its brain points, while it goes round a line in its way.</summary>
        private Vector2? detour;
        private float detourMinX;
        private float detourMaxX;
        private float detourEdgeY;
        private bool detourDown;
        private float detourLeft;

        /// <summary>A flier pressed on a line with its target beyond it goes round the nearer end instead of pushing for ever.</summary>
        private void SteerAround(ActorContext ctx)
        {
            Rectangle body = CollisionRectangle;
            Rectangle target = this.player.CollisionRectangle;
            int wantX = ctx.Intent.Move ?? 0;
            int wantY = ctx.Intent.MoveY ?? 0;

            if (detour == null)
            {
                //--- Down only counts with the player below its feet; otherwise the line is the ground he stands on.
                bool pinnedOnTop = ContactBelow && wantY > 0 && target.Center.Y > body.Bottom;
                bool pinnedUnder = ContactAbove && wantY < 0;

                if (pinnedOnTop || pinnedUnder)
                {
                    BeginDetour(body, target, pinnedOnTop);
                }
                else if ((ContactLeft && wantX < 0) || (ContactRight && wantX > 0))
                {
                    //--- A wall or a slope met side on is climbed over, still leaning the way it was going.
                    Velocity.Y = -Math.Abs(defaultVelocity.X);
                }
            }

            if (detour == null)
            {
                return;
            }

            detourLeft -= ctx.ElapsedMilliseconds / 1000.0f;
            bool outside = body.Right < detourMinX || body.Left > detourMaxX;
            bool past = detourDown ? body.Top > detourEdgeY : body.Bottom < detourEdgeY;

            if ((outside && past) || detourLeft <= 0.0f)
            {
                detour = null;
                return;
            }

            float pace = Math.Abs(defaultVelocity.X);
            Vector2 to = detour.Value - new Vector2(body.Center.X, body.Center.Y);
            Velocity.X = Math.Abs(to.X) > 4.0f ? Math.Sign(to.X) * pace : 0.0f;
            Velocity.Y = Math.Abs(to.Y) > 4.0f ? Math.Sign(to.Y) * pace : 0.0f;

            if (Velocity.X != 0.0f)
            {
                this.currentLookAt = Velocity.X < 0.0f ? PlayerLookAtOrientation.Left : PlayerLookAtOrientation.Right;
            }
        }

        /// <summary>Finds the line it is pressed on and picks the end that makes the shorter way to the target.</summary>
        private void BeginDetour(Rectangle body, Rectangle target, bool down)
        {
            float edge = down ? body.Bottom : body.Top;
            float best = 16.0f;
            Surface found = null;
            Rectangle box = Rectangle.Empty;

            this.level.QuerySolids(new Rectangle(body.X - 4, body.Y - 4, body.Width + 8, body.Height + 8), solidCandidates);

            for (int i = 0; i < solidCandidates.Count; i++)
            {
                StillObject solid = solidCandidates[i];

                if (solid is ISurfaced surfaced)
                {
                    foreach (Surface surface in surfaced.Surfaces)
                    {
                        foreach (float x in new float[] { body.Center.X, body.Left, body.Right })
                        {
                            float? y = SurfaceY(surface, x, edge);

                            if (y.HasValue && Math.Abs(y.Value - edge) < best)
                            {
                                best = Math.Abs(y.Value - edge);
                                found = surface;
                                box = Rectangle.Empty;
                            }
                        }
                    }
                }
                else if (solid.IsSolid && solid.CollisionRectangle.Right > body.Left && solid.CollisionRectangle.Left < body.Right)
                {
                    float y = down ? solid.CollisionRectangle.Top : solid.CollisionRectangle.Bottom;

                    if (Math.Abs(y - edge) < best)
                    {
                        best = Math.Abs(y - edge);
                        found = null;
                        box = solid.CollisionRectangle;
                    }
                }
            }

            if (found == null && box == Rectangle.Empty)
            {
                return;
            }

            detourMinX = found != null ? found.MinX : box.Left;
            detourMaxX = found != null ? found.MaxX : box.Right;

            float half = (body.Width / 2.0f) + DetourMargin;
            float left = detourMinX - half;
            float right = detourMaxX + half;
            bool goLeft = Math.Abs(body.Center.X - left) + Math.Abs(target.Center.X - left) <= Math.Abs(body.Center.X - right) + Math.Abs(target.Center.X - right);

            if (found != null)
            {
                detourEdgeY = SurfaceY(found, goLeft ? detourMinX : detourMaxX, edge) ?? edge;
            }
            else
            {
                detourEdgeY = down ? box.Bottom : box.Top;
            }

            float height = (body.Height / 2.0f) + DetourMargin;
            detourDown = down;
            detourLeft = DetourSeconds;
            detour = new Vector2(goLeft ? left : right, down ? detourEdgeY + height : detourEdgeY - height);

            if (this.isForDebug)
            {
                Game2x4.Trace?.WriteLine("    flier going round " + (int)detourMinX + ".." + (int)detourMaxX + " by the " + (goLeft ? "left" : "right") + " end, " + (down ? "under" : "over") + " it");
            }
        }

        /// <summary>Height of a surface at x, taking the line nearest a reference height where it doubles back.</summary>
        private static float? SurfaceY(Surface surface, float x, float near)
        {
            float? best = null;

            foreach (Line line in surface.Lines)
            {
                float a = Math.Min(line.PointA.X, line.PointB.X);
                float b = Math.Max(line.PointA.X, line.PointB.X);

                if (x < a || x > b)
                {
                    continue;
                }

                float t = b > a ? (x - line.PointA.X) / (line.PointB.X - line.PointA.X) : 0.0f;
                float y = line.PointA.Y + ((line.PointB.Y - line.PointA.Y) * t);

                if (!best.HasValue || Math.Abs(y - near) < Math.Abs(best.Value - near))
                {
                    best = y;
                }
            }

            return best;
        }

        private void ThrowFlame(GameTime gameTime)
        {
            // if can attack - move to method
            if (currentState == SpriteState.OutOfBlood || currentState == SpriteState.Dead || currentState == SpriteState.TakeHit)
            {
                return;
            }

            if (this.wantsToThrow)
            {
                currentState = SpriteState.Spit;
                Velocity.X = 0;
                forceReadFrame = true;
                attackCountDown = attackDelay;
                this.wantsToThrow = false;

                Game2x4.currentLevelComponent.EnemiesProjectiles.Add(this.Flame);
                this.PlaySound();
            }
        }

        private void ThrowLow(GameTime gameTime)
        {
            // if can attack - move to method
            if (currentState == SpriteState.OutOfBlood || currentState == SpriteState.Dead || currentState == SpriteState.TakeHit)
            {
                return;
            }

            if (this.wantsToThrowLow)
            {
                currentState = SpriteState.ThrowLow;
                Velocity.X = 0;
                forceReadFrame = true;
                attackCountDown = attackDelay;
                this.wantsToThrowLow = false;

                Game2x4.currentLevelComponent.EnemiesProjectiles.Add(this.LowProjectile);
                this.PlaySound();
            }
        }

        /// <summary>How much slower a standing actor's cycle runs than a walking one.</summary>
        private const int StandingSlowdown = 5;

        /// <summary>True when it is on the ground, going nowhere, and playing nothing but its walk.</summary>
        private bool StandingStill()
        {
            return currentState == SpriteState.Walk
                && OnGround
                && Velocity.X == 0.0f
                && !forceReadFrame;
        }

        private void DoJump(GameTime gameTime)
        {
            // if can attack - move to method
            if (currentState == SpriteState.OutOfBlood || currentState == SpriteState.Dead || currentState == SpriteState.TakeHit)
            {
                return;
            }

            // If the sprite wants to jump
            if (wantsToJump)
            {
                // Begin or continue a jump
                if ((!wasJumping && OnGround) || jumpTime > 0.0f)
                {
                    if (jumpTime == 0.0f)
                    {
                        currentState = SpriteState.Jump;
                        PlaySound();
                        OnGround = false;
                        forceReadFrame = true;
                        attackCountDown = attackDelay;
                    }
                    jumpTime += (float)gameTime.ElapsedGameTime.TotalSeconds;
                }

                // If we are in the ascent of the jump
                if (0.0f < jumpTime && jumpTime <= physics.MaxJumpTime)
                {
                    // Fully override the vertical velocity with a power curve that gives players more control over the top of the jump
                    Velocity.Y = physics.JumpLaunchVelocity * (1.0f - (float)Math.Pow(jumpTime / physics.MaxJumpTime, physics.JumpControlPower));
                }
                else
                {
                    // Reached the apex of the jump
                    jumpTime = 0.0f;
                    wantsToJump = false;
                }
            }
            else
            {
                // Continues not jumping or cancels a jump in progress
                jumpTime = 0.0f;
            }
            wasJumping = wantsToJump;
        }

        private void EndureDamage(GameTime gameTime, Rectangle clientBounds)
        {
            //--- TAKE HIT {
            if (currentState == SpriteState.TakeHit && !takingHit)
            {
                takeHitTime = takeHitDelay;
                this.PlaySound();
                takingHit = true;
            }
            else if (takingHit)
            {
                Velocity.X = 0;
                if (takeHitTime > 0)
                {
                    takeHitTime -= gameTime.ElapsedGameTime.Milliseconds;
                }
                else if (takeHitTime <= 0)
                {
                    takingHit = false;
                    this.RestoreBehavior();

                    // finished taking the hit
                }
            }
            //--- TAKE HIT }

            //--- FALL {
            if (this.HasFallen(clientBounds))
            {
                this.currentState = SpriteState.Fall;
            }

            if (currentState == SpriteState.Fall && !falling)
            {
                OnGround = false;
                falling = true;
                PlaySound();
            }
            else if (falling)// not getting hit cause the sprite is removed from the Level's enemy list. Status Dead should be considered there.
            {
                Velocity.X = 0;
                if (fallingDownTime > 0)
                    fallingDownTime -= gameTime.ElapsedGameTime.Milliseconds;

                else if (fallingDownTime <= 0)
                {
                    falling = false;
                    fallingDownTime = fallingDelay;

                    //--- DIE
                    this.currentState = SpriteState.Dead;
                }
            }

            // OUT OF BLOOD
            if (currentState == SpriteState.OutOfBlood && !bleeding)
            {
                bleedingTime = bleedingDelay;
                this.PlaySound();
                bleeding = true;
            }
            else if (bleeding)
            {
                Velocity.X = 0;
                if (bleedingTime > 0)
                {
                     bleedingTime -= gameTime.ElapsedGameTime.Milliseconds;
                }
                else if (bleedingTime <= 0)
                {
                    bleeding = false;

                    // finished bleeding
                    currentState = SpriteState.Dead;

                    this.CreateCarcassExplosionParticleEngine();
                }
            }
        }

        public override void TakeHit(int hitStrength = 25)
        {
            if (this.takingHit)
            {
                return;
            }

            this.currentLife -= hitStrength;
            this.currentState = this.currentLife <= 0 ? SpriteState.OutOfBlood : SpriteState.TakeHit;
            forceReadFrame = true;

            //--- Blood
            this.level.ParticleEngines.Add(this.level.ParticleEngineBuilder.CreateExplosionEngineGroovy(this.CollisionRectangle));
        }

        public override void TakeHit(DamageInfo damage)
        {
            if (this.takingHit)
            {
                return;
            }

            TakeHit(damage.Amount);
            ApplyKnockback(damage);
            HitStop.Request(damage.HitStopFrames);
        }

        /// <summary>Turns to the player, and swings its walk that way too if it is moving.</summary>
        private void FacePlayer()
        {
            Turn(this.player.Circle.Center.X < this.Circle.Center.X);
        }

        /// <summary>Turns its back on the player, for actors that would rather leave than fight.</summary>
        private void FaceAwayFromPlayer()
        {
            Turn(this.player.Circle.Center.X >= this.Circle.Center.X);
        }

        /// <summary>Sets facing outright, so a stopped actor can still look; velocity follows only if it was moving.</summary>
        private void Turn(bool toTheLeft)
        {
            this.currentLookAt = toTheLeft ? PlayerLookAtOrientation.Left : PlayerLookAtOrientation.Right;

            if ((toTheLeft && Velocity.X > 0.0f) || (!toTheLeft && Velocity.X < 0.0f))
            {
                Velocity.X = -Velocity.X;
            }
        }

        private void RestoreBehavior()
        {
            this.currentState = SpriteState.Walk;
            bool playerOnTheLeft = this.player.Circle.Center.X < this.Circle.Center.X;

            if (playerOnTheLeft)
            {
                this.Velocity = new Vector2(-100, this.defaultVelocity.Y);
                this.currentLookAt = PlayerLookAtOrientation.Left;
            }
            else
            {
                this.Velocity = new Vector2(100, this.defaultVelocity.Y);
                this.currentLookAt = PlayerLookAtOrientation.Right;
            }
        }

        private void ReadFrame(GameTime gameTime)
        {
            timeSinceLastFrame += gameTime.ElapsedGameTime.Milliseconds;

            //--- A walk cycle at full speed on the spot reads as running in place; frozen reads as
            //--- broken. Until a sheet carries a Stand row, standing still just breathes.
            int perFrame = StandingStill() ? millisecondsPerFrame * StandingSlowdown : millisecondsPerFrame;
            if ((timeSinceLastFrame > perFrame || forceReadFrame) && currentState != SpriteState.Dead)
            {
                timeSinceLastFrame = 0;

                // sprite sheet axis X
                ++currentFrame.X;

                if (forceReadFrame)
                {
                    currentFrame.X = 0;
                }

                if (currentFrame.X >= currentSheetState.FrameLength)
                {
                    if (!loopStatus)
                    {
                        //--- Revert State
                        //--- Relies on time controlling variables of non-looped actions being >= that the time that takes to do the loop or iterate through the frames of the action.

                        if (isAlive)
                        {
                            currentFrame.X = 0;
                            forceReadFrame = true;

                            this.RestoreBehavior();
                        }
                        else
                        {
                            currentState = SpriteState.Dead;
                        }
                    }
                    else
                    {
                        currentFrame.X = 0;
                    }
                }

                // sprite sheet axis Y
                if (forceReadFrame)
                {
                    //--- Row and loop come from the table, so a rebaked sheet in another order still works.
                    int row = RowFor(currentState);

                    if (row >= 0)
                    {
                        currentFrame.Y = row;
                        loopStatus = sheetStatesInfo[row].Loop;
                        isAlive = currentState != SpriteState.OutOfBlood;
                    }

                    forceReadFrame = false;
                    currentSheetState = sheetStatesInfo[currentFrame.Y];
                    frameSize.X = currentSheetState.FrameWidth;
                }
            }
        }

        public override void UpdateGroundState(CollisionType collisionType, Rectangle collisionRectangle = default(Rectangle), Surface surface = null)
        {
            base.UpdateGroundState(collisionType, collisionRectangle, surface);

            this.OnGround = true;

            if (this.State == SpriteState.Jump)
            {
                this.State = SpriteState.Walk;
            }

            switch (collisionType)
            {
                case CollisionType.LineCircle:

                    if ((this.Circle.Center.X <= surface.MinX && this.Direction.X < 0)
                        || (this.Circle.Center.X >= surface.MaxX && this.Direction.X > 0))
                    {
                        this.InvertVelocity();
                    }
                    break;
                case CollisionType.RectangleRectangle:
                    if ((this.CollisionRectangle.Left <= collisionRectangle.Left && this.Direction.X < 0)
                        || (this.CollisionRectangle.Right >= collisionRectangle.Right && this.Direction.X > 0))
                    {
                        this.InvertVelocity();
                    }
                    break;
                default:
                    break;
            }
        }

        public override void UpdateHorizontalState()
        {
            this.InvertVelocity();
        }

        public override bool IsDead() { return this.currentState == SpriteState.Dead; }

        private void PlaySound()
        {
            switch (currentState)
            {
                case SpriteState.TakeHit:
                    Game2x4.PlayCue(this.TakeHitCueName);
                    break;
                case SpriteState.Jump:
                    Game2x4.PlayCue(this.JumpCueName);
                    break;
                case SpriteState.Spit:
                    Game2x4.PlayCue(this.AttackCueName);
                    break;
                case SpriteState.Fall:
                    Game2x4.PlayCue(this.DieCueName);
                    break;
                case SpriteState.OutOfBlood:
                    Game2x4.PlayCue(this.DieCueName);
                    break;
                case SpriteState.ThrowLow:
                    Game2x4.PlayCue(this.ThrowLowCueName);
                    break;
                default:
                    break;
            }
        }

        private void CreateCarcassExplosionParticleEngine()
        {
            // coupling with level due to particle engine

            //--- Carcass fragments
            var rectangle = new Rectangle(
                this.CollisionRectangle.X,
                this.CollisionRectangle.Y + (this.CollisionRectangle.Height * 3 / 4),
                this.CollisionRectangle.Width / 2,
                this.CollisionRectangle.Height / 8);
            this.level.ParticleEngines.Add(this.level.ParticleEngineBuilder.CreateExplosionEngine(this.TextureImage, rectangle));

            //--- Blood
            this.level.ParticleEngines.Add(this.level.ParticleEngineBuilder.CreateExplosionEngineGroovy(rectangle));
        }
    }
}
