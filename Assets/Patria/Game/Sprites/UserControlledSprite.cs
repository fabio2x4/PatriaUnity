using System;
using System.Collections.Generic;
using System.Linq;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using Microsoft.Xna.Framework.Input;
using PMGuanabo2x4.Services;
using PMGuanabo2x4.Services.Combat;
using PMGuanabo2x4.Models;
using PMGuanabo2x4.Services.Physics;
using PMGuanabo2x4.Services.Sheets;

namespace PMGuanabo2x4.Sprites
{
    public partial class UserControlledSprite : Sprite
    {
        #region FIELDS
        Level CurrentLevel;

        /// <summary>The chapter he is in, for what hangs in it and must find its ground: a rope's tail.</summary>
        public Level InLevel { get { return CurrentLevel; } }
        SpriteState currentState = SpriteState.Stand;
        SpriteState previousState = SpriteState.Stand;
        private readonly string[] throwSounds = new string[] { /*"ThrowDhalsim",*/ "ThrowGuile", "ThrowKen", "ThrowSagat" };
        private readonly string[] failSounds = new string[] { "SHKLaugh", "SHKLaugh2", "SHKLaugh3", "SHKLaugh4" };

        //--- STATE CONTROLLER VARIABLES
        private int shotDelay = 955;
        private int shotCountDown = 0;
        private bool falling = false;
        private bool wasBelowView;
        private bool fellIntoPit;
        private int fallingDelay = 2333;
        private int fallingDownTime = 2333;
        private int takeHitDelay = 399;//--- time that takes to do the loop or iterate through frames !!!
        private int takeHitTime = 0;
        private bool takingHit = false;
        private bool throwingSpit;
        private bool throwingKick;
        //---

        //--- PLAYER PHYSICS
        //--- Tuning now lives in MovementProfile so it is shared and editable in one place.
        private readonly MovementProfile physics = MovementProfile.CreatePlayer();

        //--- Horizontal
        private bool run;
        private float movement;

        //--- Vertical
        bool isJumping = false;
        private bool wasJumping;
        private bool wasBounced;
        private float jumpTime;
        private float bounceTime;
        /// <summary>Sent up off a creature he came down on: a jump he did not ask for.</summary>
        bool bounced = false;

        //--- Forgiveness timers, counted down in EnforcePhysics.
        private float coyoteRemaining;
        private float jumpBufferRemaining;

        //--- Reused each step so the broadphase query does not allocate.
        private readonly List<StillObject> solidCandidates = new List<StillObject>();

        private int traceTick;

        //--- Feel: hit reaction and landing.
        private float invulnerableRemaining;
        private float squashRemaining;
        private const float SquashDuration = 0.12f;
        //---

        //--- PLAYER SPRITE FRAME READING
        protected int timeSinceLastFramePlayer = 0;
        bool loopStatus = true;
        bool isAlive = true;
        bool forceReadFrame = true;
        //---

        //--- PLAYER ITEMS, PERKS, HOLDINGS, LIFE
        public const int MaxLife = RunState.MaxPlayerLife;

        /// <summary>
        /// Forwards to RunState so health resets with the rest of the run, not separately.
        /// </summary>
        public static int CurrentLife
        {
            get { return Game2x4.CurrentRun.PlayerLife; }
            set { Game2x4.CurrentRun.PlayerLife = value; }
        }
        //---

        //--- PLAYER TEXTURE DATA
        private List<SpriteSheetState> sheetStatesInfo;
        private SpriteSheetState currentSheetState;
        //---

        InputState previousInput;
        private bool winning;
        private int winningTime;
        private int winningDelay;

        #endregion

        public UserControlledSprite(Texture2D textureImage, Vector2 position, Point frameSize, int collisionOffset, Point currentFrame, Point sheetSize, int millisecondsPerFrame, float scale, string spriteName, Level level)
            : base(textureImage, position, frameSize, collisionOffset, currentFrame, sheetSize, Vector2.Zero, millisecondsPerFrame, "", 0, scale)
        {
            base.SpriteName = spriteName;
            StepHeight = physics.StepHeight;
            MaxWalkableSlopeDegrees = physics.MaxWalkableSlopeDegrees;
            CurrentLevel = level;
            CurrentLife = MaxLife;
            CurrentLevel.Menu.playerLifeLength = CurrentLife; //--- High Coupling Shit
            LoadContent();

            //--- Where his feet start, not 0: a ledge he spawns under would read 0 as coming down onto it.
            previousBottom = CollisionRectangle.Bottom;
        }

        private void LoadContent()
        {
            //--- A baked table wins. The list below is the fallback for sheets that predate PMNGInk,
            //--- and its order is the sheet's row order, because the sprite indexes it by row.
            Pages = SheetPages.Load(CurrentLevel.Content, TextureImage.Name, true);
            TextureImage = Pages.First;
            sheetStatesInfo = Pages.Rows ?? HandTypedStates();

            AnimationTable.CheckCoverage(Pages.File, sheetStatesInfo, PlayableStates);
            density = Pages.Density;
            throwGrip = sheetStatesInfo.FirstOrDefault(r => r.State == SpriteState.Throw && r.Carry == null).Grip;
            MeasureStanding();
            beltHeight = Pages.Mark("Belt", BeltHeight + collisionOffset) - collisionOffset;

            //--- A man baked with the machete on his hip has it, whatever the chapter lists (Maceo and Gómez, 2026-12-10).
            if (Pages.Mark("Machete", 0.0f) > 0.0f && !Game2x4.CurrentRun.Has("machete"))
            {
                Game2x4.CurrentRun.Carry(new[] { "machete" });
            }

            //--- Looked up rather than counted to: a baked sheet may list its rows in any order.
            currentSheetState = StartingRow(SpriteState.Stand);

            //--- His width now, not on the first frame read: until then it was 470, and a body that wide spawned
            //--- beside a crate or a rock was shoved out sideways before he had drawn once.
            frameSize.X = currentSheetState.FrameWidth;
            artWidth = frameSize.X;
            bodyWidth = frameSize.X;
        }

        /// <summary>Every state the player can enter, so a sheet missing one is reported rather than silently wrong.</summary>
        private static readonly SpriteState[] PlayableStates =
        {
            SpriteState.Walk, SpriteState.Stand, SpriteState.ExertForce, SpriteState.Run,
            SpriteState.Kick, SpriteState.ClimbBack, SpriteState.Morph, SpriteState.Jump,
            SpriteState.Spit, SpriteState.TakeHit, SpriteState.OutOfBlood, SpriteState.Win,
            SpriteState.Push, SpriteState.ClimbLedge, SpriteState.ClimbRope, SpriteState.SwingRope, SpriteState.Strain,
            SpriteState.Swim, SpriteState.Crouch, SpriteState.LieDown, SpriteState.Crawl, SpriteState.Throw, SpriteState.Slide,
            SpriteState.PushLow, SpriteState.PushHigh,
        };

        /// <summary>The row to open on: the wanted state if the sheet has it, otherwise the first row it does have.</summary>
        private SpriteSheetState StartingRow(SpriteState wanted)
        {
            int row = RowFor(wanted);
            return sheetStatesInfo[row < 0 ? 0 : row];
        }

        /// <summary>The plain row this state plays, or -1 when the sheet has no row for it.</summary>
        private int RowFor(SpriteState state)
        {
            return RowFor(state, null);
        }

        /// <summary>The row this state plays with a carry: the sheet's row for both, or the state's plain row.</summary>
        private int RowFor(SpriteState state, string carry)
        {
            int plain = -1;

            for (int i = 0; i < sheetStatesInfo.Count; i++)
            {
                if (sheetStatesInfo[i].State != state)
                {
                    continue;
                }

                if (carry != null && string.Equals(sheetStatesInfo[i].Carry, carry, StringComparison.OrdinalIgnoreCase))
                {
                    return i;
                }

                if (plain < 0 && sheetStatesInfo[i].Carry == null)
                {
                    plain = i;
                }
            }

            return plain;
        }

        private static List<SpriteSheetState> HandTypedStates()
        {
            return new List<SpriteSheetState>() {
                 new SpriteSheetState(){ State = SpriteState.Walk, FrameWidth = 70, FrameLength = 9, Loop = true},//Walk
                    new SpriteSheetState(){ State = SpriteState.Stand, FrameWidth = 70, FrameLength = 10, Loop = true},//Stand
                    new SpriteSheetState(){ State = SpriteState.ExertForce, FrameWidth = 90, FrameLength = 6},//Exert force on a lever
                    new SpriteSheetState(){ State = SpriteState.Run, FrameWidth = 100, FrameLength = 16, Loop = true, HipX = 58},//Run
                    new SpriteSheetState(){ State = SpriteState.Kick, FrameWidth = 110, FrameLength = 8},//Kick 2
                    new SpriteSheetState(){ State = SpriteState.ClimbBack, FrameWidth = 70, FrameLength = 6},//Climb a ladder, back to the view
                    new SpriteSheetState(){ State = SpriteState.Morph, FrameWidth = 105, FrameLength = 6},//Punch
                    new SpriteSheetState(){ State = SpriteState.Jump, FrameWidth = 80, FrameLength = 10, Loop = true},//Jump
                    new SpriteSheetState(){ State = SpriteState.Spit, FrameWidth = 70, FrameLength = 6},//Shoot 5
                    new SpriteSheetState(){ State = SpriteState.TakeHit, FrameWidth = 65, FrameLength = 6},//Take Hit (Original FrameLength = 8)
                    new SpriteSheetState(){ State = SpriteState.OutOfBlood, FrameWidth = 110, FrameLength = 6},//Out of blood - length here is 7 but if it's set with 7 the player disappears from the screen.
                    new SpriteSheetState(){ State = SpriteState.JumpWithRoll, FrameWidth = 75, FrameLength = 11},//Jump with roll
                    new SpriteSheetState(){ State = SpriteState.Win, FrameWidth = 90, FrameLength = 7},//Win - Beat level
                    new SpriteSheetState(){ State = SpriteState.Push, FrameWidth = 110, FrameLength = 8, Loop = true},//Push and pull
                    new SpriteSheetState(){ State = SpriteState.ClimbLedge, FrameWidth = 126, FrameLength = 7},//Climb a ledge
                    new SpriteSheetState(){ State = SpriteState.ClimbRope, FrameWidth = 80, FrameLength = 8, Loop = true},//Climb a vine
                    new SpriteSheetState(){ State = SpriteState.SwingRope, FrameWidth = 116, FrameLength = 8, Loop = true},//Hang from a rope
                    new SpriteSheetState(){ State = SpriteState.Strain, FrameWidth = 110, FrameLength = 6, Loop = true},//Strain at what will not move
                    new SpriteSheetState(){ State = SpriteState.Swim, FrameWidth = 158, FrameLength = 6, Loop = true},//Front crawl
                    new SpriteSheetState(){ State = SpriteState.Crouch, FrameWidth = 110, FrameLength = 7},//Down to a crouch
                    new SpriteSheetState(){ State = SpriteState.LieDown, FrameWidth = 135, FrameLength = 7},//Down to sleep on the floor
                    new SpriteSheetState(){ State = SpriteState.Crawl, FrameWidth = 110, FrameLength = 8, Loop = true},//Walking crouched
                    new SpriteSheetState(){ State = SpriteState.Throw, FrameWidth = 110, FrameLength = 8}//Overhand, a stone
            };
        }

        #region PROPERTIES
        public override Vector2 Direction
        {
            get { return Velocity; }
        }

        public Rectangle PlayerBoundingRectangleInWorld
        {
            get
            {
                int left = (int)Math.Round(Position.X) + CollisionRectangle.X;
                int top = (int)Math.Round(Position.Y) + CollisionRectangle.Y;

                return new Rectangle(left, top, CollisionRectangle.Width, CollisionRectangle.Height);
            }
        }

        public SpriteState State
        {
            get { return currentState; }
            set { currentState = value; }
        }

        /// <summary>
        /// States that accept steering. Air states are included now; AirControl scales the force.
        /// </summary>
        public bool CanBeMoved
        {
            get
            {
                return State == SpriteState.Stand || State == SpriteState.Walk || State == SpriteState.Run || State == SpriteState.Turn
                    || State == SpriteState.Jump
                    || IsPush(State) || State == SpriteState.Strain || State == SpriteState.ClimbRope || State == SpriteState.ClimbBack || State == SpriteState.ClimbVine || State == SpriteState.SwingRope
                    || State == SpriteState.Swim || State == SpriteState.Tread || State == SpriteState.Crouch || State == SpriteState.Crawl || State == SpriteState.Slide;
            }
        }

        /// <summary>
        /// True while the player cannot be hit again, just after taking damage.
        /// </summary>
        public bool IsInvulnerable
        {
            get { return invulnerableRemaining > 0.0f; }
        }

        private bool CanShoot
        {
            get
            {
                //--- A chapter carried by movement alone has no firing at all, not merely nothing to hit.
                return CurrentLevel.Chapter.CombatEnabled && FreeToAct;
            }
        }

        /// <summary>The kick, his whenever he is free to act.</summary>
        private bool CanKick
        {
            get { return CurrentLevel.CanKick && FreeToAct; }
        }

        /// <summary>False while he lies, sits, stands held for a scene or dies: no button prompt then.</summary>
        public bool Prompted
        {
            get { return !Dying && !takingHit && !LyingDown && !StandingStill; }
        }

        private bool FreeToAct
        {
            get
            {
                return !throwingSpit && !throwingKick && !throwingPunch && !takingHit && !Dying
                    && !Crouched && !LyingDown && !StandingStill && !Throwing && !Wielding;
            }
        }

        public float Life
        {
            get { return CurrentLife; }
        }

        #endregion

        public override void Update(GameTime gameTime, Rectangle clientBounds)
        {
            StandFromFidget();
            Move(Motion.ClampStep((float)gameTime.ElapsedGameTime.TotalSeconds));
            EnforcePhysics(gameTime);

            //--- CLIENT SCREEN POSITION TEMP {
            if (position.Y < (CurrentLevel != null ? CurrentLevel.TopY : 0.0f))
                position.Y = CurrentLevel != null ? CurrentLevel.TopY : 0.0f;
            //--- The chapter says where the bottom of its world is; without one this is the old
            //--- plane a screen down. FrameSizeY/2 so he does not die the moment his feet pass it.
            //--- Only an authored pit kills; anywhere else a fall out of the world is a level bug and he is put back.
            //--- Decided as his feet leave the view, not at the death line, which air steering may carry him past the pit to.
            bool belowView = CollisionRectangle.Bottom > (CurrentLevel != null ? CurrentLevel.WorldBottom : clientBounds.Height);
            if (belowView && !wasBelowView && CurrentLevel != null)
            {
                fellIntoPit = CurrentLevel.IsInPit(CollisionRectangle.Center.X);
            }

            wasBelowView = belowView;

            if (CurrentLevel != null && !fellIntoPit)
            {
                if (position.Y > CurrentLevel.RecoverY && !falling)
                {
                    CurrentLevel.RecoverFromFall();
                }
            }
            else if (position.Y > (CurrentLevel != null ? CurrentLevel.DeathY : clientBounds.Height - FrameSizeY / 2))
            {
                if (!falling)
                {
                    PlayerFall();
                }
            }

            if (position.X <= 0)
            {
                position.X = 0;
            }
            //--- Not while the camera has cut away: the right edge is then somewhere else entirely,
            //--- and clamping to it would drag the player across the level.
            if (position.X >= CurrentLevel.MaxPlayerPosition && !CurrentLevel.CameraIsFocused)
            {
                position.X = CurrentLevel.MaxPlayerPosition;
            }
            //--- }

            //--- Actions {
            this.UpdateThrow(Motion.ClampStep((float)gameTime.ElapsedGameTime.TotalSeconds));
            this.UpdateMachete(Motion.ClampStep((float)gameTime.ElapsedGameTime.TotalSeconds));
            this.PitchSpit(gameTime);
            this.GetDamaged(gameTime);
            this.ThrowKick(gameTime);
            this.ThrowPunch(gameTime);
            this.UpdateDying(Motion.ClampStep((float)gameTime.ElapsedGameTime.TotalSeconds));
            this.DoBounce(gameTime);
            this.InteractWithLevelLogic(gameTime);
            //--- Actions }

            previousInput = Controls.Now;

            ChoosePose(Motion.ClampStep((float)gameTime.ElapsedGameTime.TotalSeconds));
            UpdateStates();
            ReadFrame(gameTime);
            ReleaseStoneIfDue();

            Game2x4.PlayerConsole = "PLAYER" + Environment.NewLine
                + "State: " + State.ToString() + Environment.NewLine
                + "Speed: " + "( " + Velocity.X.ToString("F1") + "; " + Velocity.Y.ToString("F1") + " )" + Environment.NewLine
                + "Position: " + "( " + Position.X.ToString("F1") + "; " + Position.Y.ToString("F1") + " )" + Environment.NewLine
                + "Frame: " + "( " + currentFrame.X + "; " + currentFrame.Y + " )" + Environment.NewLine
                + SheetLine() + Environment.NewLine
                + "OnGround: " + this.OnGround + Environment.NewLine
                + "LookAt: " + this.currentLookAt.ToString() + Environment.NewLine
           ;
        }

        /// <summary>Texture pixels per sheet pixel; everything else about the sheet is in sheet pixels.</summary>
        private int density = 1;

        /// <summary>His sheet's page textures; companions draw from them too.</summary>
        public SheetPages Pages { get; private set; }

        /// <summary>Puts on the look worn now at once, so the change waits here and not in the middle of a draw.</summary>
        public void KeepLook()
        {
            Pages.Keep();
            TextureImage = Pages.First;
        }

        /// <summary>The console's line for the page the current frame comes from.</summary>
        private string SheetLine()
        {
            if (Pages == null || currentFrame.Y < 0 || currentFrame.Y >= sheetStatesInfo.Count)
            {
                return "Sheet: -";
            }

            return "Sheet: " + Pages.File + " " + (Pages.PageOf(currentFrame.Y) + 1) + "/" + Pages.Count;
        }

        /// <summary>True while a Mount draws him on horseback (L13's Cerro): his own sprite is not drawn.</summary>
        public bool Mounted { get; set; }

        public override void Draw(GameTime gameTime, SpriteBatch spriteBatch)
        {
            // the only reason for overriding the base method is to draw a color other than white.
            if (Mounted)
            {
                return;
            }

            // Squash on landing: wider and shorter, easing back to normal.
            Vector2 drawScale = new Vector2(scale, scale);
            if (squashRemaining > 0.0f)
            {
                float amount = (squashRemaining / SquashDuration) * 0.18f;
                drawScale = new Vector2(scale * (1.0f + amount), scale * (1.0f - amount));
            }

            Vector2 at, origin;
            float turn;
            ArtPlacement(out at, out turn, out origin);
            SpriteSheetState shown = currentFrame.Y >= 0 && currentFrame.Y < sheetStatesInfo.Count ? sheetStatesInfo[currentFrame.Y] : default;
            Texture2D page = Pages.Cell(shown, currentFrame.Y, currentFrame.X, artWidth, frameSize.Y, out Rectangle cell, out Point pad);
            Vector2 placed = at + new Vector2(0.0f, FrameSizeY * (1.0f - (drawScale.Y / scale)));
            //--- Art past the cell is drawn around it; facing left the image is mirrored, so its left columns fall behind him.
            Vector2 padded = origin + new Vector2((ShownFlip & SpriteEffects.FlipHorizontally) != 0 ? 0 : pad.X, pad.Y);

            spriteBatch.Draw(
              page,
              placed,
              cell,
              IsInvulnerable ? Color.LightCoral : Pages.InkOf(Inks.Player),
              turn,
              padded * density,
              drawScale / density,
              ShownFlip,
              this.DrawDepth);

            bool holding = DrawHeldStone(spriteBatch);

            if (DrawWeapon(spriteBatch, shown) || holding)
            {
                DrawNearArm(spriteBatch, shown, placed, origin, turn, drawScale);
            }

            DrawShadow(spriteBatch);
        }

        /// <summary>In the air his shadow falls on what is straight under him: a ledge, a crate, a board, the ground.</summary>
        protected override float ShadowFloor(float x, float fromY)
        {
            return CurrentLevel != null ? CurrentLevel.ShadowFloor(x, fromY) : float.NaN;
        }

        /// <summary>
        /// The ground shadow, drawn whether or not the sprite itself is visible this frame.
        /// </summary>
        private void DrawShadow(SpriteBatch spriteBatch)
        {
            //--- Afloat there is no ground under him to cast on, only water.
            if (InWater || (CurrentLevel != null && CurrentLevel.Casting))
            {
                return;
            }

            DrawGroundShadow(spriteBatch);
        }

        /// <summary>Lighter where the light throws his own shadow (Level.Square.cs), but there: in a jump it is how he reads where he lands.</summary>
        protected override float ContactShadow { get { return MathHelper.Lerp(1.0f, 0.5f, SquareStage.Share); } }

        public void Move(float elapsed)
        {
            InputState input = Controls.Now;

            //--- Lying down is the end of something; nothing he presses gets him up. Stood still at an end, the same, after his last steps.
            if (LyingDown || StandingStill || Embracing || Dying)
            {
                movement = 0.0f;
                run = false;
                isJumping = false;

                if (StandingStill)
                {
                    Settle(elapsed);
                }

                Steering = movement;
                return;
            }

            if (HoldForMachete(input))
            {
                return;
            }

            if (input.Held(Act.Right) && CanBeMoved)
            {
                run = input.Held(Act.Run);
                movement = 1.0f;

                // Only on the ground: steering in mid-air must not cancel the jump animation.
                if (OnGround && currentState != SpriteState.Walk && !run)
                {
                    currentState = SpriteState.Walk;
                }

                if (currentLookAt != PlayerLookAtOrientation.Right && Gripped == null)
                {
                    StartTurn(false);
                    currentLookAt = PlayerLookAtOrientation.Right;
                    FlipSpriteEffect = SpriteEffects.None;//--- Oh Dude!
                    /*
                     Fixes Bug of throwing projectiles backwards, when Velocity.X keeps being = 0.
                     So Sprite.Draw() which checks for Velocity to flip image skips this and doesn't perform the flipping.
                     This should be in UserControllSprite Update or Draw methods, but in this section of code currentLookAt is
                     checked
                     */
                }
            }

            else if (input.Held(Act.Left) && CanBeMoved)
            {
                run = input.Held(Act.Run);
                movement = -1.0f;
                // Only on the ground: steering in mid-air must not cancel the jump animation.
                if (OnGround && currentState != SpriteState.Walk && !run)
                {
                    currentState = SpriteState.Walk;
                }

                if (currentLookAt != PlayerLookAtOrientation.Left && Gripped == null)
                {
                    StartTurn(true);
                    currentLookAt = PlayerLookAtOrientation.Left;
                    FlipSpriteEffect = SpriteEffects.FlipHorizontally;//--- Oh Dude!
                }
            }

            else if (!input.Held(Act.Right) && !input.Held(Act.Left))
            {
                if (movement != 0.0f)
                {
                    movement = 0.0f;
                    run = false;
                }

                if (OnGround && (currentState == SpriteState.Walk || currentState == SpriteState.Run))
                {
                    currentState = SpriteState.Stand;
                }
            }

            if (run && CanBeMoved)
            {
                if (Math.Abs(movement) == 1.0f)
                    movement *= 2.0f;

                if (OnGround && currentState != SpriteState.Run)
                {
                    currentState = SpriteState.Run;
                }
            }

            //--- On horseback (L13's Cerro) the horse does not jump.
            isJumping = input.Held(Act.Jump) && !Mounted;

            //--- Reaching out for a rope. Held rather than tapped, so it can be pressed before arriving.
            IsReachingOut = input.Held(Act.Grab);

            //--- Hands on a crate: no running, and backing away is as slow as the crate is heavy.
            if (Gripped != null && !IsReachingOut)
            {
                Gripped = null;
            }
            else if (Gripped != null)
            {
                movement = Math.Sign(movement);

                if (movement == -GripSide)
                {
                    movement *= PullPace / Gripped.Weight;
                }
            }

            UpdateCrouch(input);

            //--- Winding up and throwing, he stands his ground.
            if (Throwing)
            {
                movement = 0.0f;
                run = false;
            }

            //--- Still holding on after a plank threw him: back in to the boards, whichever way he leans.
            if (stepIn != 0)
            {
                movement = stepIn;
                run = false;
                Face(stepIn);
                currentState = OnGround ? SpriteState.Walk : currentState;
                stepIn = 0;
            }

            Steering = movement;

            //--- Struggling out of a trap is measured in fresh presses, not in how long a key is held,
            //--- or leaning on one direction would work as well as fighting and the panic would go out of it.
            bool holdingDirection = input.Held(Act.Left) || input.Held(Act.Right);
            TappedDirection = holdingDirection && !wasHoldingDirection;
            wasHoldingDirection = holdingDirection;
        }

        private bool wasHoldingDirection;

        private void UpdateStates()
        {
            if (currentState != previousState)
            {
                forceReadFrame = true;
                previousState = currentState;
            }
        }

        public override void UpdateGroundState(CollisionType collisionType, Rectangle collisionRectangle = default(Rectangle), Surface surface = null)
        {
            base.UpdateGroundState(collisionType, collisionRectangle, surface);

            this.OnGround = true;
            if (this.State == SpriteState.Jump)
            {
                this.State = SpriteState.Stand;
            }
        }

        /// <summary>True while the act key is held. Reaching for a rope is a decision, not a collision.</summary>
        public bool IsReachingOut { get; private set; }

        /// <summary>Fraction of his walk left to him while he drags a crate that weighs one.</summary>
        private const float PullPace = 0.55f;

        /// <summary>The crate he has hold of, or null. It follows him as he backs away from it.</summary>
        public PushableObject Gripped { get; private set; }

        /// <summary>Which side of him the gripped crate is on: 1 right, -1 left.</summary>
        public int GripSide { get; private set; }

        public void Grip(PushableObject crate, int side)
        {
            Gripped = crate;
            GripSide = side;
            currentLookAt = side > 0 ? PlayerLookAtOrientation.Right : PlayerLookAtOrientation.Left;
        }

        public void LetGo()
        {
            Gripped = null;
        }

        /// <summary>The rope he is holding, or null. While it is set, the rope owns where he is.</summary>
        public RopeObject AttachedRope { get; private set; }

        /// <summary>The trap or the coils that have him, or null. A rope is taken; these take him.</summary>
        public WorldObjects.IHolds HeldBy { get; private set; }

        /// <summary>True on the frame a direction is freshly pressed, which is what struggling is made of.</summary>
        public bool TappedDirection { get; private set; }

        /// <summary>Caught. He keeps nothing of his own momentum and cannot walk or jump out of it.</summary>
        public void CaughtIn(WorldObjects.IHolds holder)
        {
            HeldBy = holder;
            ForceStand();
            Velocity = Vector2.Zero;
            this.State = SpriteState.Stand;
        }

        /// <summary>Out of the jaws. He is left standing where he was, with nothing built up.</summary>
        public void BreakFree()
        {
            HeldBy = null;
            Velocity = Vector2.Zero;
        }

        /// <summary>True while any part of him is in water deep enough to float in, for the pose and for whatever else asks.</summary>
        public bool InWater { get; private set; }

        /// <summary>The water carrying him back to its shallows, until he is there.</summary>
        private WaterObject driftingIn;

        /// <summary>How near its DriftTo he must be carried before he stands again.</summary>
        private const float DriftHome = 6.0f;

        /// <summary>The shallow water he is walking in, or null.</summary>
        public WaterObject WadingIn { get; private set; }

        /// <summary>
        /// Which way he is steering, -1 to 1. Kept apart from movement, because standing in a boat his
        /// own walk is cancelled and the boat still has to be able to read what he asked for.
        /// </summary>
        public float Steering { get; private set; }

        /// <summary>Set by a boat carrying him, cleared as he reads it. One frame late and imperceptible.</summary>
        public bool Aboard { get; set; }

        /// <summary>How much of a stroke the jump key is worth, per second held.</summary>
        private const float StrokeAcceleration = 2200.0f;

        /// <summary>Fastest he may rise on strokes, so a held key cannot fire him out of a pool.</summary>
        private const float MaxStrokeSpeed = 260.0f;

        /// <summary>What a frame keeps of his speed on the slickest top, against the ground's 0.48: he slides.</summary>
        private const float SlickDrag = 0.92f;

        /// <summary>Fraction of the dry acceleration he steers with while swimming: 100 pixels a second against the water's drag.</summary>
        private const float SwimControl = 2.0f / 3.0f;

        /// <summary>The same in water with a current, where his stroke is worth 90.</summary>
        private const float CarriedControl = 0.6f;

        /// <summary>
        /// One frame in the water. Buoyancy replaces gravity and is scaled by how far under he is, so
        /// he sinks a little, comes back up on his own and settles at the surface with his head out
        /// rather than being shot into the air. The jump key becomes a stroke, which is what makes
        /// getting out as easy as getting in — the bank is at the surface, so he simply swims to it.
        /// </summary>
        /// <summary>How far over his head a deck can still be hauled onto. A hand's reach, no more.</summary>
        private const int HaulReach = 12;

        /// <summary>How far to either side he can haul out: where his hands are in the Swim row, past his body.</summary>
        private const int HaulSide = 52;

        /// <summary>
        /// Climbs out of the water onto whatever is beside him — a raft, a bank, a crate. A swimmer has
        /// no feet on anything, so pushing into a floating body only shoves it and he stays in the water
        /// alongside it for ever, which is the opposite of what a boat is for.
        /// </summary>
        private bool HaulOut()
        {
            Rectangle me = CollisionRectangle;
            Rectangle probe = me;
            probe.Inflate(HaulSide, 0);

            CurrentLevel.QuerySolids(probe, solidCandidates);

            StillObject deck = null;
            int top = int.MaxValue;
            int over = 0;

            for (int i = 0; i < solidCandidates.Count; i++)
            {
                StillObject solid = solidCandidates[i];

                if (!solid.IsSolid || !solid.CollisionRectangle.Intersects(probe))
                {
                    continue;
                }

                //--- Something he could pull himself onto: its top somewhere between his feet and a
                //--- hand's reach over his head. Lower than his feet is the bed he is swimming above,
                //--- higher than that is a wall he would need a ladder for. A body floating with its
                //--- head out sits deeper than it looks, so this is a span and not a distance.
                int x;
                int deckTop = DeckTop(solid, probe, me.Top - HaulReach, me.Bottom, out x);

                if (deckTop >= top)
                {
                    continue;
                }

                deck = solid;
                top = deckTop;
                over = x;
            }

            if (deck == null)
            {
                return false;
            }

            //--- Onto it rather than up its side: he is beside the thing he is climbing, so he has to be
            //--- put over it as well as on top of it.
            float middle = me.Center.X;
            position.X += over - middle;

            position.Y += top - me.Bottom;
            Velocity = Vector2.Zero;
            OnGround = true;
            InWater = false;
            driftingIn = null;

            if (Game2x4.Trace != null)
            {
                Game2x4.Trace.WriteLine("    player climbed out onto " + (deck.Id ?? deck.Intent.ToString())
                    + " at " + ((int)position.X) + "," + ((int)position.Y));
            }

            return true;
        }

        /// <summary>
        /// The top of a solid within his reach between two heights, and the x over it he would be put at; int.MaxValue for none.
        /// A box's top over its nearest stretch; ground by its surface, since a piece of terrain's box over a pool is not a deck.
        /// </summary>
        private int DeckTop(StillObject solid, Rectangle probe, int above, int below, out int x)
        {
            Rectangle box = solid.CollisionRectangle;
            Rectangle reach = Rectangle.Intersect(box, probe);
            int middle = CollisionRectangle.Center.X;
            x = middle;

            if (!(solid is ISurfaced surfaced))
            {
                if (box.Top >= below || box.Top < above)
                {
                    return int.MaxValue;
                }

                x = MathHelper.Clamp(middle, box.Left, box.Right);
                return box.Top;
            }

            int best = int.MaxValue;

            for (int sx = reach.Left; sx < reach.Right; sx += 4)
            {
                for (int s = 0; s < surfaced.Surfaces.Count; s++)
                {
                    float y;
                    float slope;

                    //--- A face too steep to stand on is no deck, or a bank's wall would put him inside the bank.
                    if (SurfaceSolver.TryGetSurfaceY(surfaced.Surfaces[s], sx, out y, out slope, above) && y >= above && y < below
                        && Math.Abs(slope) <= MaxWalkableSlopeDegrees
                        && ((int)y < best || ((int)y == best && Math.Abs(sx - middle) > Math.Abs(x - middle))))
                    {
                        best = (int)y;
                        x = sx;
                    }
                }
            }

            //--- Half his width on past where his hands are, so he stands on the bank rather than on its edge.
            x += Math.Sign(x - middle) * CollisionRectangle.Width / 2;
            return best;
        }

        private void Swim(WaterObject water, float elapsed)
        {
            float under = water.Submersion(CollisionRectangle);

            //--- A stroke beside something standing out of the water is a climb, not a stroke.
            if (isJumping && !wasJumping && HaulOut())
            {
                return;
            }

            //--- Down while he is still mostly out of it, up once he is in: the crossover is what makes
            //--- a surface rather than a trampoline.
            Velocity.Y += (physics.Gravity - (water.Buoyancy * under)) * elapsed;

            if (isJumping)
            {
                Velocity.Y -= StrokeAcceleration * elapsed;
            }

            Velocity.X += movement * physics.MoveAcceleration * (water.DriftTo.HasValue ? CarriedControl : SwimControl) * elapsed;

            //--- Water with a current: he swims the same, and it bears him back toward the shallows he came from.
            if (water.DriftTo.HasValue)
            {
                if (Carry(water, elapsed))
                {
                    return;
                }
            }
            else
            {
                //--- The sea itself, whether or not he is steering. Added after his own effort and before
                //--- the drag, so a current he is swimming against costs him ground rather than speed.
                position.X += water.Current * elapsed;
            }

            //--- Water drags everything, which is what stops a swimmer skating and what makes the
            //--- whole medium read as thick.
            Velocity.X = Motion.ApplyDrag(Velocity.X, water.Drag, elapsed);
            Velocity.Y = Motion.ApplyDrag(Velocity.Y, water.Drag, elapsed);

            Velocity.X = MathHelper.Clamp(Velocity.X, -physics.MaxMoveSpeed * SwimControl, physics.MaxMoveSpeed * SwimControl);
            Velocity.Y = MathHelper.Clamp(Velocity.Y, -MaxStrokeSpeed, physics.MaxFallSpeed * 0.45f);

            //--- A pool with a bed stops him at its own bottom, so it needs no terrain under it and
            //--- can be as deep as the chapter's kill line allows rather than as deep as its floor.
            float? floor = water.Floor;

            if (floor.HasValue && Velocity.Y > 0.0f && CollisionRectangle.Bottom >= floor.Value)
            {
                Velocity.Y = 0.0f;
                OnGround = true;
            }

            swimmingIn = water;

            //--- Laid down in the Swim row (ChoosePose drives its frames, and puts him upright in Tread when he steers nowhere), or the in-air pose on a sheet without one.
            if (State != SpriteState.TakeHit && State != SpriteState.Tread)
            {
                State = RowFor(SpriteState.Swim) >= 0 ? SpriteState.Swim : SpriteState.Jump;
            }
        }

        /// <summary>Borne toward the water's DriftTo on top of his own stroke, so a DriftSpeed past his swimming pace cannot be swum; true when it carried him onto something afloat.</summary>
        private bool Carry(WaterObject water, float elapsed)
        {
            float toward = water.DriftTo.Value - CollisionRectangle.Center.X;
            int home = Math.Sign(toward);


            //--- Carried into something afloat, he climbs onto it rather than shoving it ahead of him for ever; never while he swims away from it.
            if (home != 0 && Math.Sign(Steering) != -home && FloatingAhead(home) && HaulOut())
            {
                return true;
            }

            carry = home * Math.Min(Math.Abs(toward) / elapsed, water.DriftSpeed);
            return false;
        }

        /// <summary>The current's share of his speed this frame, in pixels a second toward its DriftTo.</summary>
        private float carry;

        private float carryOwed;

        /// <summary>The move with the current added, in whole pixels and the rest owed: the move rounds, and half a pixel a frame would never leave.</summary>
        private void MoveCarried(float elapsed)
        {
            float own = Velocity.X;
            carryOwed += (own + carry) * elapsed;
            float whole = (float)Math.Truncate(carryOwed);
            carryOwed -= whole;

            Velocity.X = whole / elapsed;
            MoveAndCollide(elapsed);
            Velocity.X = own;
        }

        /// <summary>True when a floating body touches him on the side he is being carried toward.</summary>
        private bool FloatingAhead(int side)
        {
            Rectangle me = CollisionRectangle;
            Rectangle probe = new Rectangle(side > 0 ? me.Right : me.Left - 4, me.Top, 4, me.Height);
            CurrentLevel.QuerySolids(probe, solidCandidates);

            for (int i = 0; i < solidCandidates.Count; i++)
            {
                if (solidCandidates[i] is PushableObject body && body.Afloat && body.CollisionRectangle.Intersects(probe))
                {
                    return true;
                }
            }

            return false;
        }

        /// <summary>Catches a rope. He keeps no momentum of his own from here; the swing has him.</summary>
        public void GrabRope(RopeObject rope)
        {
            AttachedRope = rope;
            ForceStand();
            Velocity = Vector2.Zero;
            OnGround = false;
            this.State = SpriteState.Jump;
        }

        /// <summary>
        /// Lets go, with the speed the swing had built. Letting go at the bottom throws him along the
        /// ground and at the top drops him almost still, which is the whole skill of a rope.
        /// </summary>
        public void ReleaseRope()
        {
            if (AttachedRope == null)
            {
                return;
            }

            Velocity = AttachedRope.RiderVelocity;

            if (Game2x4.Trace != null)
            {
                Game2x4.Trace.WriteLine("    player lets go of " + (AttachedRope.Id ?? "a rope") + " at " + (int)position.X + "," + (int)position.Y
                    + ", " + (int)MathHelper.ToDegrees(AttachedRope.Angle) + " degrees, moving " + (int)Velocity.X + "," + (int)Velocity.Y);
            }

            AttachedRope.LetGo();
            AttachedRope = null;
            ClimbingRope = false;
        }

        /// <summary>True on a frame he went up or down the rope hand over hand, for the climbing pose.</summary>
        public bool ClimbingRope { get; private set; }

        /// <summary>One frame on a rope: lean to pump, Up and Down along it, leap off, Down at its end lets go; a wall stops the swing.</summary>
        private void RideRope(float elapsed)
        {
            RopeObject rope = AttachedRope;
            float up = Controls.Held(Act.Up) ? -1.0f : Controls.Held(Act.Down) ? 1.0f : 0.0f;
            ClimbingRope = up != 0.0f && !(up > 0.0f && rope.AtEnd);

            if (up > 0.0f && rope.AtEnd && Pressed(Act.Down))
            {
                ReleaseRope();
                return;
            }

            float before = rope.Angle;
            float heldBefore = rope.Held;
            int overlapBefore = RopeOverlap();
            rope.Climb(up, elapsed);
            rope.Advance(elapsed, movement);
            rope.PlaceRider(this);

            //--- Refused only going deeper in: caught a hair inside a wall, he can still swing out of it.
            if (RopeOverlap() > overlapBefore)
            {
                rope.Stop(before, heldBefore);
                rope.PlaceRider(this);

                //--- Climbed down onto the ground: he stands there and lets go.
                if (up > 0.0f)
                {
                    ReleaseRope();
                    Velocity = Vector2.Zero;
                    return;
                }
            }

            rope.StepRidden(elapsed);
            TraceStep("on rope, held " + (int)rope.Held + ", " + (int)MathHelper.ToDegrees(rope.Angle) + " degrees");

            //--- The leap key, not jump: Up is a jump on the ground and the climb here, as on a vine.
            if (Pressed(Act.Leap))
            {
                ReleaseRope();
            }
        }

        /// <summary>How far the body the rope has put him in is inside walls or the ground: the blocking solids' overlap with it, in square pixels.</summary>
        private int RopeOverlap()
        {
            if (CurrentLevel == null)
            {
                return 0;
            }

            Rectangle body = CollisionRectangle;
            CurrentLevel.QuerySolids(body, solidCandidates);
            int overlap = 0;

            for (int i = 0; i < solidCandidates.Count; i++)
            {
                if (solidCandidates[i].Blocks(body))
                {
                    //--- A traced ground's box is mostly air: what counts is how far its line rises into him.
                    ISurfaced surfaced = solidCandidates[i] as ISurfaced;
                    Rectangle shared = Rectangle.Intersect(body, solidCandidates[i].CollisionRectangle);
                    overlap += surfaced == null ? Math.Max(1, shared.Width * shared.Height) : SurfaceDepth(surfaced, body);
                }
            }

            return overlap;
        }

        /// <summary>How far a traced surface rises into the body at its two sides and its middle, summed and weighed by its width.</summary>
        private static int SurfaceDepth(ISurfaced surfaced, Rectangle body)
        {
            float depth = 0.0f;

            for (int s = 0; s < surfaced.Surfaces.Count; s++)
            {
                for (int k = 0; k < 3; k++)
                {
                    int x = k == 0 ? body.Left : k == 1 ? body.Center.X : body.Right;

                    if (SurfaceSolver.TryGetSurfaceY(surfaced.Surfaces[s], x, out float y, out _, body.Top) && y > body.Top && y < body.Bottom)
                    {
                        depth += body.Bottom - y;
                    }
                }
            }

            return Math.Max(1, (int)(depth * body.Width / 3.0f));
        }

        public void EnforcePhysics(GameTime gameTime)
        {
            // Clamped so a stall cannot hand us a step large enough to tunnel through a wall.
            float elapsed = Motion.ClampStep((float)gameTime.ElapsedGameTime.TotalSeconds);
            if (elapsed <= 0.0f)
            {
                return;
            }

            BeginPhysicsStep();
            pushedCrate = null;

            //--- On a rope, the rope owns him: no gravity, no ground, no walking. He leans to work the
            //--- swing and jumps to leave it, and nothing else about his movement applies until he does.
            if (AttachedRope != null)
            {
                RideRope(elapsed);
                wasJumping = isJumping;
                return;
            }

            //--- On a vine or a ladder the climb owns him, as the rope does.
            if (Climbing != null)
            {
                Climb(elapsed);
                return;
            }

            //--- On a fence's mesh, or going over its top, the fence owns him.
            if (OnFence != null)
            {
                ClimbFence(elapsed);
                return;
            }

            //--- Holding a hand wheel he stands at it, and his steering turns it.
            if (Turning != null)
            {
                TurnWheel(elapsed);
                return;
            }

            if (TryTakeFence())
            {
                return;
            }

            if (TryTakeClimbable(elapsed))
            {
                return;
            }

            //--- Hanging from a ledge or pulling up onto it, the ledge owns him.
            if (UpdateLedge(elapsed))
            {
                return;
            }

            //--- Down and jump on a ledge drops him through it instead of jumping.
            if (oneWayFooting > 0 && isJumping && !wasJumping && Controls.Held(Act.Down))
            {
                DropThroughLedge();
            }

            oneWayFooting = Math.Max(0, oneWayFooting - 1);
            dropThroughRemaining = Math.Max(0.0f, dropThroughRemaining - elapsed);

            //--- In a trap he keeps gravity but loses everything he steers with, so the ground going
            //--- out from under a trap cannot leave him hanging in the air while it counts down.
            if (HeldBy != null)
            {
                HeldBy.Hold(this, elapsed, TappedDirection);
                movement = 0.0f;
                isJumping = false;
            }

            //--- Standing in a boat, his input is the oar and not his feet. Without this he walks
            //--- straight off the bow and swims while the boat is left behind — which is exactly what
            //--- the first crossing did, and it read as a boat that could not be used at all.
            bool rowing = Aboard;
            Aboard = false;

            if (rowing)
            {
                movement = 0.0f;
            }

            //--- In water the medium answers for him instead of gravity. Everything else about the
            //--- frame is unchanged — he still collides, still lands, still walks out the far side —
            //--- because water is a region and not a state he has to be let out of.
            WaterObject water = CurrentLevel == null ? null : CurrentLevel.WaterAt(CollisionRectangle);

            //--- Once the current has him it carries him all the way back before he finds his feet, or at the edge
            //--- of the shallows he would wade and float in turn every frame.
            if (driftingIn != null)
            {
                Rectangle deep = driftingIn.CollisionRectangle;
                int middle = CollisionRectangle.Center.X;
                bool home = Math.Abs(middle - driftingIn.DriftTo.Value) <= DriftHome;

                //--- Only in it, or in the shallows on its home side: swum out the far side he is let go.
                bool homeward = water != null && (driftingIn.DriftTo.Value - deep.Center.X) * (middle - deep.Center.X) > 0.0f;
                bool held = !home && (deep.Intersects(CollisionRectangle) || homeward);

                water = held ? driftingIn : water;
                driftingIn = held ? driftingIn : null;
            }

            if (water != null && !water.Wade && water.DriftTo.HasValue)
            {
                driftingIn = water;
            }

            //--- Shallow water is walked, not swum: he keeps his feet and is only slowed.
            WadingIn = water != null && water.Wade ? water : null;
            water = WadingIn != null ? null : water;

            if ((water != null) != InWater)
            {
                InWater = water != null;

                if (Game2x4.Trace != null)
                {
                    Game2x4.Trace.WriteLine("    player " + (InWater ? "entered" : "left") + " the water at "
                        + ((int)position.X) + "," + ((int)position.Y));
                }
            }

            if (InWater)
            {
                carry = 0.0f;
                Swim(water, elapsed);

                MoveCarried(elapsed);

                wasJumping = isJumping;
                UpdateStates();
                TraceStep("swimming");
                return;
            }

            bool wasOnGround = OnGround;
            bool sliding = UpdateSlide(elapsed);

            if (sliding || HeldStill)
            {
                movement = 0.0f;
                run = false;
            }

            if (HeldStill)
            {
                isJumping = false;
            }

            // Base velocity is a combination of horizontal movement control and
            // acceleration downward due to gravity.
            // Air authority governs turning, not holding speed. Damping forward acceleration
            // in mid-air bled a run back down to walking pace during the jump.
            float authority = 1.0f;
            if (!OnGround && movement * Velocity.X < 0.0f)
            {
                authority = physics.AirControl;
            }

            //--- Mud takes the same share of his push as of his pace, since pace is push against drag.
            float keep = OnGround && CurrentLevel != null ? CurrentLevel.MudAt(CollisionRectangle) : 1.0f;

            if (OnGround && WadingIn != null)
            {
                keep = Math.Min(keep, WadingIn.WadeKeep);
            }

            //--- Wet bark: his feet hold less, so he is slower to get going and slower to stop, at the same pace.
            float grip = OnGround && CurrentLevel != null ? CurrentLevel.GripAt(CollisionRectangle) : 1.0f;
            float groundDrag = physics.GroundDrag;

            if (grip < 1.0f)
            {
                groundDrag = MathHelper.Lerp(physics.GroundDrag, SlickDrag, 1.0f - grip);
                keep *= ((1.0f - groundDrag) * physics.GroundDrag) / ((1.0f - physics.GroundDrag) * groundDrag);
            }

            Velocity.X += movement * physics.MoveAcceleration * authority * keep * elapsed;
            Velocity.Y = MathHelper.Clamp(Velocity.Y + physics.Gravity * elapsed, -physics.MaxFallSpeed, physics.MaxFallSpeed);

            DoJump(gameTime, elapsed);

            // Exponential, not per-frame: identical at 60fps, unchanged at any other rate.
            Velocity.X = Motion.ApplyDrag(Velocity.X, OnGround ? groundDrag : physics.AirDrag, elapsed);

            // Prevent the player from running faster than his top speed.
            Velocity.X = MathHelper.Clamp(Velocity.X, -physics.MaxMoveSpeed, physics.MaxMoveSpeed);

            // Let drag actually finish, instead of trailing a residual forever.
            if (Math.Abs(Velocity.X) < physics.RestSpeed)
            {
                Velocity.X = 0.0f;
            }

            //--- On a chute the ground takes him, not his feet.
            if (sliding)
            {
                Velocity.X = SlideVelocityX;
            }

            // Position is deliberately not rounded here; that happens once, at draw time.
            MoveAndCollide(elapsed);

            // If a collision stopped the move, drop the velocity into it.
            if (ContactBelow || ContactAbove)
            {
                Velocity.Y = 0;
            }

            if (ContactLeft || ContactRight)
            {
                Velocity.X = 0;
            }

            //--- A jump that fell just short of a ledge takes hold of its edge.
            if (!ContactBelow)
            {
                TryCatchLedge();
            }

            UpdateGroundTimers(wasOnGround, elapsed);
            UpdateFeelTimers(wasOnGround, elapsed);

            highestBottom = OnGround ? CollisionRectangle.Bottom : Math.Min(highestBottom, CollisionRectangle.Bottom);

            //--- Where his feet last stood, kept through the landing frame so a trigger can tell a fall in from a hop inside.
            LandedFrom = ContactBelow && !wasStanding ? standingBottom : (int?)null;
            if (ContactBelow)
            {
                standingBottom = CollisionRectangle.Bottom;
            }

            wasStanding = ContactBelow;
            if (LandedFrom.HasValue && Game2x4.Trace != null && LandedFrom.Value < CollisionRectangle.Bottom - 40)
            {
                Game2x4.Trace.WriteLine("    player lands at " + CollisionRectangle.Center.X + "," + CollisionRectangle.Bottom + " from feet y " + LandedFrom.Value);
            }

            TraceStep(OnGround ? "on ground" : "in air");
        }

        /// <summary>Feet's y on the ground he last stood on.</summary>
        private int standingBottom = int.MaxValue;

        /// <summary>Whether something was under his feet last frame.</summary>
        private bool wasStanding;

        /// <summary>On the frame he lands, the feet's y on the ground he left; null on every other frame.</summary>
        public int? LandedFrom { get; private set; }

        /// <summary>Highest his feet have been since he last stood on something.</summary>
        private int highestBottom = int.MaxValue;

        /// <summary>How far he has come down since the top of this time in the air: what old wood measures a stomp by.</summary>
        public float DropHeight
        {
            get { return highestBottom == int.MaxValue ? 0.0f : Math.Max(0, CollisionRectangle.Bottom - highestBottom); }
        }

        /// <summary>Under --trace, so where he got to and what was holding him up reads off a run nobody watched.</summary>
        private void TraceStep(string state)
        {
            if (Game2x4.Trace != null && ++traceTick % 20 == 0)
            {
                Game2x4.Trace.WriteLine("    player at " + ((int)position.X) + "," + ((int)position.Y)
                    + " " + state + ", vx " + Velocity.X.ToString("F0")
                    + (CurrentLevel != null && CurrentLevel.TopY < 0.0f ? ", camera y " + (int)CurrentLevel.CameraY : string.Empty)
                    + (CurrentLevel != null && CurrentLevel.Zoom < 1.0f ? ", zoom " + CurrentLevel.Zoom.ToString("F2") : string.Empty)
                    + (CurrentLevel != null ? CurrentLevel.RevealTrace : string.Empty));
            }
        }

        /// <summary>
        /// Counts down invulnerability and triggers the landing squash on touchdown.
        /// </summary>
        private void UpdateFeelTimers(bool wasOnGround, float elapsed)
        {
            if (invulnerableRemaining > 0.0f)
            {
                invulnerableRemaining -= elapsed;
            }

            if (squashRemaining > 0.0f)
            {
                squashRemaining -= elapsed;
            }

            // Landed this frame after real airtime: squash.
            if (!wasOnGround && ContactBelow && landingSpeed > 120.0f)
            {
                squashRemaining = SquashDuration;
            }

            landingSpeed = OnGround ? 0.0f : Velocity.Y;
        }

        private float landingSpeed;

        /// <summary>
        /// Maintains the coyote and jump-buffer windows; expires OnGround when no contact is reported.
        /// </summary>
        private void UpdateGroundTimers(bool wasOnGround, float elapsed)
        {
            if (ContactBelow)
            {
                OnGround = true;
                coyoteRemaining = physics.CoyoteTime;
            }
            else if (OnGround && !ContactBelow && Velocity.Y > 0.0f)
            {
                // Airborne and descending with nothing underneath: start the clock.
                coyoteRemaining -= elapsed;
                if (coyoteRemaining <= 0.0f)
                {
                    OnGround = false;
                    coyoteRemaining = 0.0f;
                }
            }
            else if (!OnGround)
            {
                coyoteRemaining -= elapsed;
                if (coyoteRemaining < 0.0f)
                {
                    coyoteRemaining = 0.0f;
                }
            }

            if (jumpBufferRemaining > 0.0f)
            {
                jumpBufferRemaining -= elapsed;
                if (jumpBufferRemaining < 0.0f)
                {
                    jumpBufferRemaining = 0.0f;
                }
            }
        }

        /// <summary>
        /// True while a jump is still permitted after leaving the ground.
        /// </summary>
        private bool CanStartJump
        {
            get { return OnGround || coyoteRemaining > 0.0f; }
        }

        /// <summary>The share of the launch this jump has: less than all of it when it started in mud.</summary>
        private float jumpScale = 1.0f;

        private const float MireJump = 0.5f;

        private void DoJump(GameTime gameTime, float elapsed)
        {
            if (Dying)
            {
                return;
            }

            // Remember a fresh press so a jump made just before landing still fires.
            if (isJumping && !wasJumping)
            {
                jumpBufferRemaining = physics.JumpBufferTime;
            }

            // If the player wants to jump
            if (isJumping)
            {
                // Starting a jump now needs ground or an unexpired coyote window.
                if ((jumpBufferRemaining > 0.0f && CanStartJump) || jumpTime > 0.0f)
                {
                    if (jumpTime == 0.0f)
                    {
                        //--- Out of mud a jump is a heave: about a quarter of the height.
                        jumpScale = WadingIn != null && WadingIn.Mire ? MireJump : CurrentLevel != null ? CurrentLevel.JumpAt(CollisionRectangle) : 1.0f;
                        currentState = SpriteState.Jump;
                        PlaySound();
                        OnGround = false;
                        coyoteRemaining = 0.0f;
                        jumpBufferRemaining = 0.0f;
                    }
                    jumpTime += elapsed;
                }

                // If we are in the ascent of the jump
                if (0.0f < jumpTime && jumpTime <= physics.MaxJumpTime)
                {
                    // Fully override the vertical velocity with a power curve that gives players more control over the top of the jump
                    Velocity.Y = jumpScale * physics.JumpLaunchVelocity * (1.0f - (float)Math.Pow(jumpTime / physics.MaxJumpTime, physics.JumpControlPower));
                }
                else
                {
                    // Reached the apex of the jump
                    jumpTime = 0.0f;
                }
            }
            else
            {
                // Released mid-ascent: cut the climb short for a variable jump height.
                if (wasJumping && Velocity.Y < 0.0f)
                {
                    Velocity.Y *= physics.JumpCutMultiplier;
                }

                jumpTime = 0.0f;
            }
            wasJumping = isJumping;
        }

        private void DoBounce(GameTime gameTime)
        {
            if (Dying)
            {
                return;
            }

            if (bounced)
            {
                if (!wasBounced || bounceTime > 0.0f)
                {
                    if (bounceTime == 0.0f)
                    {
                        //--- The plain jump's pose: the old mid-air roll is gone from the sheets (Fabio, 2026-12-12).
                        currentState = SpriteState.Jump;
                        Game2x4.PlayCue("JumpGotcha");
                        OnGround = false;
                        forceReadFrame = true;
                    }
                    bounceTime += (float)gameTime.ElapsedGameTime.TotalSeconds;
                }

                if (0.0f < bounceTime && bounceTime <= physics.MaxJumpTime)
                {
                    Velocity.Y = physics.JumpLaunchVelocity * (1.0f - (float)Math.Pow(bounceTime / physics.MaxJumpTime, physics.JumpControlPower));
                }
                else
                {
                    bounceTime = 0.0f;
                    bounced = false;
                }
            }
            else
            {
                bounceTime = 0.0f;
            }
            wasBounced = bounced;
        }

        /// <summary>
        /// Advances one axis at a time, resolving after each. OnGround expires in UpdateGroundTimers.
        /// </summary>
        private void MoveAndCollide(float elapsed)
        {
            CurrentLevel.QuerySolids(SweptBounds(elapsed), solidCandidates);

            //--- Horizontal. Rounded as part of the move, BEFORE resolving: the resolvers test
            //--- an int CollisionRectangle, so a fractional move leaves the collider unchanged,
            //--- reports no contact, and only takes effect a frame later.
            Position = new Vector2((float)Math.Round(Position.X + Velocity.X * elapsed), Position.Y);
            for (int i = 0; i < solidCandidates.Count; i++)
            {
                solidCandidates[i].HandleCollisions(this, elapsed, CollisionAxis.Horizontal);
            }

            //--- Vertical
            Position = new Vector2(Position.X, (float)Math.Round(Position.Y + Velocity.Y * elapsed));
            for (int i = 0; i < solidCandidates.Count; i++)
            {
                solidCandidates[i].HandleCollisions(this, elapsed, CollisionAxis.Vertical);
            }

            // Used next frame to tell "landed on top of" from "pushed up through".
            previousBottom = CollisionRectangle.Bottom;
        }

        private void ReadFrame(GameTime gameTime)
        {
            //--- Something taken in hand, put down or stowed: the same state on another row, from the frame it had reached.
            if (!forceReadFrame && !string.Equals(HeldCarry, rowCarry, StringComparison.OrdinalIgnoreCase))
            {
                int reached = currentFrame.X;
                ReadRow();
                currentFrame.X = Math.Min(reached, currentSheetState.FrameLength - 1);
            }

            //--- A pose shows the frame it is told, now, rather than whatever the clock has reached.
            if (drivenFrame >= 0 && currentState != SpriteState.Dead)
            {
                if (forceReadFrame)
                {
                    ReadRow();
                }

                currentFrame.X = Math.Min(drivenFrame, currentSheetState.FrameLength - 1);
                return;
            }

            timeSinceLastFramePlayer += gameTime.ElapsedGameTime.Milliseconds;
            if ((timeSinceLastFramePlayer > millisecondsPerFrame || forceReadFrame) && currentState != SpriteState.Dead)
            {
                timeSinceLastFramePlayer = 0;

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
                        //--- Relies on time controlling variables of non-looped actions being >= that the time that takes to do the loop or iterate through frames

                        if (isAlive)
                        {
                            currentFrame.X = 0;
                            currentState = SpriteState.Stand;
                            forceReadFrame = true;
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

                //--- SPRITESHEET FRAME Y {
                if (forceReadFrame)
                {
                    ReadRow();
                }
                //--- SPRITESHEET FRAME Y }
            }
        }

        private void ReadRow()
        {
            //--- Which row, and whether it loops, both come from the table. They used to be
            //--- a switch here, which meant a rebaked sheet in a different row order played
            //--- the wrong animation for every state with nothing to warn you.
            rowCarry = HeldCarry;
            int row = RowFor(currentState, rowCarry);

            if (row >= 0)
            {
                currentFrame.Y = row;
                loopStatus = sheetStatesInfo[row].Loop;
                isAlive = currentState != SpriteState.OutOfBlood;
            }

            forceReadFrame = false;
            currentSheetState = sheetStatesInfo[currentFrame.Y];
            artWidth = currentSheetState.FrameWidth;
            //--- A row placed by its hip (Walk, Run) is wider than him; his body stays his own width.
            frameSize.X = KeepsBody(currentSheetState.State) || IsBlow(currentSheetState.State) || currentSheetState.State == SpriteState.Run || currentSheetState.HipX > 0
                ? bodyWidth : PlainBody ? currentSheetState.Body : artWidth;
        }

        #region UPDATEABLE ACTIONS

        private void PitchSpit(GameTime gameTime)
        {
            if (shotCountDown <= 0)
            {
                if (throwingSpit)
                    throwingSpit = false;

                else if (Controls.Held(Act.PitchFire) && CanShoot)
                {
                    //--- State
                    //previousState = currentState;
                    currentState = SpriteState.Spit;
                    //forceReadFrame = true;//--- Force Frame Reading
                    shotCountDown = shotDelay;
                    throwingSpit = true;
                    PlaySound();
                }
            }
            else if (shotCountDown > 0 && throwingSpit)
                shotCountDown -= gameTime.ElapsedGameTime.Milliseconds;

            if (currentState == SpriteState.Spit)
            {
                Velocity.X = 0;
            }
            //END: { }
        }

        private void GetDamaged(GameTime gameTime)
        {
            //--- TAKE HIT {
            if (hurtClock == 0.0f && !takingHit)
            {
                takeHitTime = takeHitDelay;
                PlaySound();
                takingHit = true;
                //forceReadFrame = true;
                CurrentLevel.Menu.Show(StatusShowingType.Player);
            }
            else if (takingHit)
            {
                // Velocity is no longer zeroed here: that killed knockback on the frame it
                // was applied. Drag decays it instead.
                if (takeHitTime > 0)
                {
                    takeHitTime -= gameTime.ElapsedGameTime.Milliseconds;
                }
                else if (takeHitTime <= 0)
                {
                    takingHit = false;
                }
            }
            //--- TAKE HIT }

            //--- FALL {
            if (currentState == SpriteState.Fall && !falling)
            {
                OnGround = false;
                falling = true;
                PlaySound();
            }
            else if (falling)
            {
                Velocity.X = 0;
                if (fallingDownTime > 0)
                {
                    fallingDownTime -= gameTime.ElapsedGameTime.Milliseconds;
                }

                else if (fallingDownTime <= 0)
                {
                    falling = false;
                    fallingDownTime = fallingDelay;

                    //--- DIE
                    PlayerDie();
                }
            }
        }

        private void InteractWithLevelLogic(GameTime gameTime)
        {
            //--- beat level {
            if (currentState == SpriteState.Win && !winning)
            {
                winningTime = winningDelay;
                PlaySound();
                winning = true;
                //forceReadFrame = true;
            }
            else if (winning)
            {
                Velocity.X = 0;
                if (winningTime > 0)
                {
                    winningTime -= gameTime.ElapsedGameTime.Milliseconds;
                }
                else if (winningTime <= 0)
                {
                    winning = false;
                }
            }
            //--- beat level }
        }

        #endregion

        public void PlaySound()
        {
            switch (currentState)
            {
                case SpriteState.TakeHit:
                    Game2x4.PlayCue("HT003MKNightScream");
                    break;
                case SpriteState.Jump:
                    Game2x4.PlayCue("Jump");
                    break;
                case SpriteState.Spit:
                    Game2x4.PlayCue("SHT006");
                    break;
                case SpriteState.Morph:
                    Game2x4.PlayCue(throwSounds[Game2x4.rnd.Next(3)]);
                    break;
                case SpriteState.Kick:
                    Game2x4.PlayCue("HT002MKKungHum");
                    break;
                case SpriteState.Fall:
                    Game2x4.PlayCue(failSounds[Game2x4.rnd.Next(4)]);
                    break;
                default:
                    break;
            }
        }

        public void PlayerFall()
        {
            this.currentState = SpriteState.Fall;
        }

        public override void TakeHit(int hitStrength = 10)
        {
            if (IsInvulnerable || Dying)
            {
                return;
            }

            //--- Granted on the lethal blow too. It used to be set only when the hit was survivable,
            //--- so a body already at low life had no window at all and anything touching it landed
            //--- a hit every frame — invisible until a hazard could be stood next to indefinitely.
            invulnerableRemaining = physics.InvulnerabilityTime;

            if (CurrentLife - hitStrength <= 0)
            {
                StartDying();
            }
            else
            {
                TransitionToState(SpriteState.TakeHit);
                CurrentLife -= hitStrength;
            }
        }

        public override void TakeHit(DamageInfo damage)
        {
            if (IsInvulnerable || Dying)
            {
                return;
            }

            TakeHit(damage.Amount);
            ApplyKnockback(damage);
            HitStop.Request(damage.HitStopFrames);
        }

        public void TransitionToState(SpriteState playerState)
        {
            this.currentState = playerState;
            forceReadFrame = true;
            hurtClock = playerState == SpriteState.TakeHit ? 0.0f : -1.0f;
        }

        /// <summary>Sent up off what he landed on.</summary>
        public void Bounce()
        {
            this.bounced = true;
        }

        private void PlayerDie()
        {
            Game2x4.Trace?.WriteLine("    player dies at " + (int)position.X + "," + (int)position.Y);

            //--- No lives to spend: back to the last checkpoint, as often as it takes.
            CurrentLevel.RestartLevel();
            InitializePlayer();
        }

        /// <summary>
        /// Sets state properties of the user controlled sprite (player).
        /// </summary>
        /// <summary>Back at the respawn point, whole, as after a death; for a restart from the pause menu, which costs no life.</summary>
        public void Respawn()
        {
            InitializePlayer();
        }

        /// <summary>Carried back by a blow: his speed along x kept at least vx against his drag, called each frame it lasts.</summary>
        public void Carry(float vx)
        {
            if (Math.Sign(Velocity.X) != Math.Sign(vx) || Math.Abs(Velocity.X) < Math.Abs(vx))
            {
                Velocity.X = vx;
            }
        }

        /// <summary>Held by a leg in something's teeth: jerked along x, kept within a few pixels of where it took him. False once he is off his feet or dying.</summary>
        public bool Tugged(float x, float jerk)
        {
            if (!OnGround || Dying || InWater)
            {
                return false;
            }

            Velocity.X = jerk;
            position.X = MathHelper.Clamp(position.X, x - TugReach, x + TugReach);
            return true;
        }

        private const float TugReach = 7.0f;

        /// <summary>Sent off by what let him go or struck him, at that speed.</summary>
        public void Flung(Vector2 velocity)
        {
            Velocity = velocity;
            OnGround = false;
        }

        /// <summary>Life back, never past his full.</summary>
        public void Heal(int amount)
        {
            if (amount > 0)
            {
                CurrentLife = Math.Min(MaxLife, CurrentLife + amount);
            }
        }

        /// <summary>Back on his feet at a spot he stood on, still and with the life he had; after a fall the chapter did not mean.</summary>
        public void PutBack(Vector2 where)
        {
            position = where;
            ForceStand();
            LyingDown = false;
            StandingStill = false;
            Sliding = null;
            PryingAt = null;
            PushingOver = null;
            sitBackFor = -1.0f;
            exertClock = -1.0f;
            Velocity = Vector2.Zero;
            highestBottom = int.MaxValue;
            previousBottom = CollisionRectangle.Bottom;
            currentState = SpriteState.Stand;
            forceReadFrame = true;
            Gripped = null;
            HeldBy = null;
            driftingIn = null;
            CurrentLevel.SnapCamera();
        }

        private void InitializePlayer()
        {
            position = CurrentLevel.PlayerStartPosition;
            ForceStand();
            LyingDown = false;
            StandingStill = false;
            Sliding = null;
            PryingAt = null;
            PushingOver = null;
            sitBackFor = -1.0f;
            exertClock = -1.0f;
            HeldBy = null;
            driftingIn = null;
            highestBottom = int.MaxValue;
            previousBottom = CollisionRectangle.Bottom;
            currentState = SpriteState.Stand;
            this.currentLookAt = PlayerLookAtOrientation.Right;
            this.FlipSpriteEffect = SpriteEffects.None;
            this.fallingDownTime = fallingDelay;
            this.shotCountDown = 0;
            Held = null;
            HeldBurns = -1.0f;
            charge = -1.0f;
            releasing = -1.0f;
            stooping = -1.0f;
            CurrentLife = MaxLife;
            Game2x4.PlayCue("SoulflyBumbaBringTheShit");
            this.isAlive = true;
            falling = false;
            dyingClock = -1.0f;
            fallClock = -1.0f;
            hurtClock = -1.0f;
            takingHit = false;
            invulnerableRemaining = 0.0f;

            // After the position is set, or the camera would ease across the whole level.
            CurrentLevel.SnapCamera();
        }
    }
}

