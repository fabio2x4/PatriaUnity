using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Services.Combat;
using PMGuanabo2x4.Models;
using PMGuanabo2x4.Services.Physics;

namespace PMGuanabo2x4.Sprites
{
    public enum SpriteState { Unknown, Stand, Walk, Run, TakeHit, Jump, ExertForce, ClimbBack, Morph, Spit, Fall, Kick, OutOfBlood, Dead, JumpWithRoll, ThrowLow, Win, Warp, Push, ClimbLedge, ClimbRope, SwingRope, Strain, Swim, Crouch, LieDown, Crawl, Throw, Punch, Block, Dizzy, GetUp, KnockBack, Slide, PushLow, PushHigh, Wheel, FenceOver, Tread, Embrace, Machete, Scratch, Yawn, Stretch, Scuff, ClimbVine, Turn };

    public abstract class Sprite
    {
        private Texture2D textureImage;

        protected Point frameSize;
        protected Point currentFrame;
        protected Point sheetSize;
        protected int collisionOffset;
        public float previousBottom;
        protected int timeSinceLastFrame = 0;
        protected int millisecondsPerFrame;
        const int defaultMillisecondsPerFrame = 16;
        protected Vector2 Velocity;

        /// <summary>What the body is moving at, for anything it leans on that needs to know how hard.</summary>
        public Vector2 CurrentVelocity { get { return Velocity; } }

        /// <summary>True while this body is dropping down through ledges it would otherwise stand on.</summary>
        public virtual bool DropsThroughOneWays { get { return false; } }
        protected string spriteName;
        protected Vector2 position;
        public bool OnGround = false;

        //--- Set by the resolvers, cleared each step. Replaces the old position-equality test.
        public bool ContactBelow;
        public bool ContactAbove;

        /// <summary>Sheet and authored position this actor was spawned from, so a checkpoint can remember it died.</summary>
        public string SpawnId;
        public bool ContactLeft;
        public bool ContactRight;

        /// <summary>
        /// Vertical overlap the horizontal pass treats as a step to climb rather than a wall.
        /// </summary>
        public float StepHeight { get; protected set; }

        /// <summary>
        /// Steepest surface this body can stand on; sharper ones block it instead.
        /// </summary>
        public float MaxWalkableSlopeDegrees { get; protected set; }

        /// <summary>
        /// Clears the contact flags. Call at the start of a physics step.
        /// </summary>
        public void BeginPhysicsStep()
        {
            ContactBelow = false;
            ContactAbove = false;
            ContactLeft = false;
            ContactRight = false;
        }

        /// <summary>
        /// Records a Y separation: negative pushed up (landed), positive pushed down (ceiling).
        /// </summary>
        public void ReportVerticalContact(float depthY)
        {
            if (depthY < 0.0f)
            {
                ContactBelow = true;
            }
            else if (depthY > 0.0f)
            {
                ContactAbove = true;
            }
        }

        /// <summary>
        /// Records an X separation: positive pushed right, negative pushed left.
        /// </summary>
        public void ReportHorizontalContact(float depthX)
        {
            if (depthX > 0.0f)
            {
                ContactLeft = true;
            }
            else if (depthX < 0.0f)
            {
                ContactRight = true;
            }
        }
        protected float scale = 1;
        protected float originalScale = 1;
        private Vector2 originalSpeed;

        public enum PlayerLookAtOrientation { Right, Left };

        private PlayerLookAtOrientation lookAt = PlayerLookAtOrientation.Right;

        /// <summary>Which way the sprite is drawn, independent of velocity so a stopped actor can still face.</summary>
        public PlayerLookAtOrientation currentLookAt
        {
            get { return lookAt; }
            set
            {
                lookAt = value;
                FlipSpriteEffect = value == PlayerLookAtOrientation.Left ? SpriteEffects.FlipHorizontally : SpriteEffects.None;
            }
        }

        protected SpriteEffects FlipSpriteEffect = SpriteEffects.None;

        public bool ActiveInScreen { get; set; }
        internal bool isForDebug { get; set; }

        public abstract Vector2 Direction
        {
            get;
        }

        /// <summary>Unscaled rows taken off the top of the collider, so a body kept low is low; the feet stay put.</summary>
        protected int Headroom;

        public Rectangle CollisionRectangle
        {
            get
            {
                return new Rectangle((int)(position.X + (collisionOffset * scale)),
                    (int)(position.Y + ((collisionOffset + Headroom) * scale)),
                    (int)((frameSize.X - (collisionOffset * 2)) * scale),
                    (int)((frameSize.Y - (collisionOffset * 2) - Headroom) * scale));
            }
        }

        /// <summary>The box a body meets him by; the player's is narrowed to his drawing (UserControlledSprite.Contact.cs).</summary>
        public virtual Rectangle ContactRectangle
        {
            get { return CollisionRectangle; }
        }

        //--- Collider edges at full precision. CollisionRectangle truncates to int, so resolving
        //--- a float position against it always leaves a sub-pixel residual and the body never
        //--- comes to rest - it oscillates by a pixel forever.

        public float CollisionLeft
        {
            get { return position.X + (collisionOffset * scale); }
        }

        public float CollisionRight
        {
            get { return CollisionLeft + ((frameSize.X - (collisionOffset * 2)) * scale); }
        }

        public float CollisionTop
        {
            get { return position.Y + ((collisionOffset + Headroom) * scale); }
        }

        public float CollisionBottom
        {
            get { return CollisionTop + ((frameSize.Y - (collisionOffset * 2) - Headroom) * scale); }
        }

        public Circle Circle
        {
            get
            {
                return new Circle(new Vector2(CollisionRectangle.Center.X, CollisionRectangle.Center.Y), CollisionRectangle.Height / 2);
            }
        }

        public Vector2 Position
        {
            get { return position; }
            set { position = value; }
        }

        protected PlayerLookAtOrientation GetCurrentLookAt() { return this.Velocity.X < 0 ? PlayerLookAtOrientation.Left : PlayerLookAtOrientation.Right; }

        public string collisionCueName { get; private set; }

        public int scoreValue { get; protected set; }

        public string SpriteName
        {
            get { return spriteName; }
            protected set { spriteName = value; }
        }

        public float FrameSizeX
        {
            get { return frameSize.X * scale; }
        }

        public float FrameSizeY
        {
            get { return frameSize.Y * scale; }
        }

        public Point FrameSize
        {
            get { return new Point((int)(frameSize.X * scale), (int)(frameSize.Y * scale)); }
        }

        public Point FrameSizeUnscaled//--- Used in Particle Engines to get colors from texture without scale
        {
            get { return new Point(frameSize.X, frameSize.Y); }
        }

        public Point CurrentFrame
        {
            get { return currentFrame; }
        }

        public Texture2D TextureImage { get => textureImage; protected set => textureImage = value; }

        public Sprite(Texture2D textureImage, Vector2 position, Point frameSize, int collisionOffset, Point currentFrame, Point sheetSize, Vector2 speed, string collisionCueName, int scoreValue)
            : this(textureImage, position, frameSize, collisionOffset, currentFrame, sheetSize, speed, defaultMillisecondsPerFrame, collisionCueName, scoreValue) { }

        public Sprite(Texture2D textureImage, Vector2 position, Point frameSize, int collisionOffset, Point currentFrame, Point sheetSize, Vector2 speed, int millisecondsPerFrame, string collisionCueName, int scoreValue)
        {
            this.textureImage = textureImage;
            this.position = position;
            this.frameSize = frameSize;
            this.collisionOffset = collisionOffset;
            this.currentFrame = currentFrame;
            this.sheetSize = sheetSize;
            this.Velocity = speed;
            originalSpeed = speed;
            this.millisecondsPerFrame = millisecondsPerFrame;
            this.collisionCueName = collisionCueName;
            this.scoreValue = scoreValue;
        }
        public Sprite(Texture2D textureImage, Vector2 position, Point frameSize, int collisionOffset, Point currentFrame, Point sheetSize, Vector2 speed, string collisionCueName, int scoreValue, float scale)
            : this(textureImage, position, frameSize, collisionOffset, currentFrame, sheetSize, speed, defaultMillisecondsPerFrame, collisionCueName, scoreValue)
        {
            this.scale = scale;
            this.originalScale = scale;
        }

        public Sprite(Texture2D textureImage, Vector2 position, Point frameSize, int collisionOffset, Point currentFrame, Point sheetSize, Vector2 speed, int millisecondsPerFrame, string collisionCueName, int scoreValue, float scale)
            : this(textureImage, position, frameSize, collisionOffset, currentFrame, sheetSize, speed, millisecondsPerFrame, collisionCueName, scoreValue)
        {
            this.scale = scale;
            this.originalScale = scale;
        }

        public virtual void Update(GameTime gameTime, Rectangle clientBounds)
        {
            timeSinceLastFrame += gameTime.ElapsedGameTime.Milliseconds;
            if (timeSinceLastFrame > millisecondsPerFrame)
            {
                timeSinceLastFrame = 0;

                ++currentFrame.X;
                if (currentFrame.X >= sheetSize.X)
                {
                    currentFrame.X = 0;
                    ++currentFrame.Y;
                    if (currentFrame.Y >= sheetSize.Y)
                    {
                        currentFrame.Y = 0;
                    }
                }
            }
        }

        /// <summary>
        /// Collider inflated by this step's displacement, covering everywhere the body could reach.
        /// </summary>
        protected Rectangle SweptBounds(float elapsed)
        {
            Rectangle bounds = CollisionRectangle;
            bounds.Inflate(
                (int)System.Math.Ceiling(System.Math.Abs(Velocity.X * elapsed)) + 1,
                (int)System.Math.Ceiling(System.Math.Abs(Velocity.Y * elapsed)) + 1);
            return bounds;
        }

        /// <summary>
        /// Whole-pixel draw position; simulation keeps sub-pixel precision.
        /// </summary>
        protected Vector2 DrawPosition
        {
            get { return new Vector2((float)System.Math.Round(position.X), (float)System.Math.Round(position.Y)); }
        }

        public virtual void Draw(GameTime gameTime, SpriteBatch spriteBatch)
        {
            // resolving the flipping of the sprite sheet element
            if (Velocity.X > 0 && this.FlipSpriteEffect != SpriteEffects.None)
            {
                this.FlipSpriteEffect = SpriteEffects.None;
            }
            else if (Velocity.X < 0 && this.FlipSpriteEffect != SpriteEffects.FlipHorizontally)
            {
                this.FlipSpriteEffect = SpriteEffects.FlipHorizontally;
            }

            spriteBatch.Draw(
                TextureImage,
                DrawPosition,
                new Rectangle(currentFrame.X * frameSize.X, currentFrame.Y * frameSize.Y, frameSize.X, frameSize.Y),
                Color.White,
                0.0f,
                Vector2.Zero,
                scale,
                this.FlipSpriteEffect,
                this.DrawDepth);

            DrawGroundShadow(spriteBatch);
        }

        /// <summary>Where this sprite sits in the draw order. Smaller is nearer the camera.</summary>
        public float DrawDepth { get; set; } = 0.02f;

        public bool IsOutOfBounds(Rectangle clientBounds, float cameraPosition, float cameraY = 0.0f)
        {
            if (position.X < -frameSize.X + cameraPosition || position.X > clientBounds.Width + cameraPosition ||
            position.Y < -frameSize.Y + cameraY || position.Y > clientBounds.Height + cameraY)
            {
                return true;
            }
            return false;
        }

        public bool IsInContact(Rectangle collisionRectangleOther)
        {
            if (this.CollisionRectangle.Intersects(collisionRectangleOther))
            {
                return true;
            }
            else if (
                (this.CollisionRectangle.X + this.CollisionRectangle.Width == collisionRectangleOther.X)
                || (collisionRectangleOther.X + collisionRectangleOther.Width == this.CollisionRectangle.X)
                || (this.CollisionRectangle.Y + this.CollisionRectangle.Height == collisionRectangleOther.Y)
                || (collisionRectangleOther.Y + collisionRectangleOther.Height == this.CollisionRectangle.Y))
            {
                return true;
            }

            return false;
        }

        public void ModifyScale(float modifier)
        {
            scale *= modifier;
        }
        public void ResetScale()
        {
            scale = originalScale;
        }

        public void ModifySpeed(float modifier)
        {
            Velocity.X += modifier;
        }

        public void ResetSpeed()
        {
            Velocity = originalSpeed;
        }

        /// <summary>Y of the last ground under this body, so its shadow stays there while it is in the air.</summary>
        private float groundShadowY;

        private bool hasGroundShadow;

        /// <summary>Height above the ground at which the shadow has shrunk and faded as far as it will.</summary>
        private const float ShadowFadeHeight = 260.0f;

        public virtual void UpdateGroundState(CollisionType collisionType, Rectangle collisionRectangle = default(Rectangle), Surface surface = null)
        {
            if (collisionType == CollisionType.RectangleRectangle)
            {
                groundShadowY = collisionRectangle.Top;
                hasGroundShadow = true;
                return;
            }

            //--- The solver has just set his feet on the line: that is the ground, not whatever line of the surface is highest at his middle.
            if (surface != null)
            {
                groundShadowY = CollisionBottom;
                hasGroundShadow = true;
            }
        }

        /// <summary>What a body in the air casts its shadow on: the top of whatever is straight under x below fromY, or NaN to keep the last ground.</summary>
        protected virtual float ShadowFloor(float x, float fromY)
        {
            return float.NaN;
        }

        /// <summary>
        /// The contact shadow. It stays on the ground the body last stood on rather than vanishing
        /// mid-jump, because where the shadow sits is how the player reads where they will land.
        /// </summary>
        protected void DrawGroundShadow(SpriteBatch spriteBatch)
        {
            if (!hasGroundShadow || Game2x4.DropShadow == null)
            {
                return;
            }

            //--- Standing, on what it stands on; in the air, on what is straight under it, which need not be where it took off.
            float floorY = groundShadowY;
            if (System.Math.Abs(groundShadowY - CollisionBottom) > 3.0f)
            {
                float under = ShadowFloor(CollisionRectangle.Center.X, CollisionBottom - 3.0f);
                if (float.IsNaN(under) == false)
                {
                    if (under == float.MaxValue)
                    {
                        return;
                    }

                    floorY = under;
                }
            }

            //--- How far the body has risen off that ground; negative once it has fallen past it.
            float height = floorY - CollisionBottom;

            //--- Fallen off its edge and below it, there is nothing there to cast on: the shadow would hang in the air.
            if (height < -8.0f)
            {
                return;
            }

            float away = MathHelper.Clamp(height / ShadowFadeHeight, 0.0f, 1.0f);

            //--- Falls away rather than disappearing: still readable at the top of a jump.
            float shadowScale = BaseShadowScale * MathHelper.Lerp(1.0f, 0.55f, away);
            float alpha = MathHelper.Lerp(0.5f, 0.15f, away) * ContactShadow;

            float width = Game2x4.DropShadow.Width * shadowScale;
            float shadowHeight = Game2x4.DropShadow.Height * shadowScale;

            Vector2 where = new Vector2(
                CollisionRectangle.Center.X - (width * 0.5f),
                floorY - (shadowHeight * 0.5f));

            //--- Between the sprites at 0 and the world objects from 0.099: over the ground, under the body.
            spriteBatch.Draw(Game2x4.DropShadow, where, null, Color.Black * alpha, 0, Vector2.Zero, shadowScale, SpriteEffects.None, 0.0505f);
        }

        private const float BaseShadowScale = 0.12f;

        /// <summary>How strong the blot under its feet is, 1 unless something else shows its shadow too.</summary>
        protected virtual float ContactShadow { get { return 1.0f; } }

        public virtual void UpdateHorizontalState() { }

        public virtual bool IsDead() { return false; }

        public virtual void TakeHit(int hitStrength = 25) { }

        /// <summary>
        /// Takes a hit carrying direction and impulse. Defaults to the amount-only path.
        /// </summary>
        public virtual void TakeHit(DamageInfo damage)
        {
            TakeHit(damage.Amount);
            ApplyKnockback(damage);
        }

        /// <summary>
        /// Throws the body along the hit direction and pops it upward.
        /// </summary>
        protected void ApplyKnockback(DamageInfo damage)
        {
            if (damage.Knockback <= 0.0f && damage.KnockUp <= 0.0f)
            {
                return;
            }

            Velocity.X += damage.Direction.X * damage.Knockback;
            Velocity.Y -= damage.KnockUp;
            OnGround = false;
        }

        public bool HasFallen(Rectangle clientBounds)
        {
            return (position.Y > clientBounds.Height - FrameSizeY / 2);//FrameSizeY/2 to avoid dying as soon as player bottom gets bigger than clientBounds.Height
        }

        public void InvertVelocity()
        {
            this.Velocity *= new Vector2(-1, 1);

            //--- A zero velocity has no direction; deriving facing from it used to point everything right.
            if (this.Velocity.X != 0.0f)
            {
                this.currentLookAt = this.Velocity.X < 0 ? PlayerLookAtOrientation.Left : PlayerLookAtOrientation.Right;
            }
        }
    }
}
