using System;
using System.Collections.Generic;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Services.Combat;
using PMGuanabo2x4.Models;
using PMGuanabo2x4.Services;
using PMGuanabo2x4.Services.Physics;

namespace PMGuanabo2x4.Sprites
{
    public class AutomatedSprite : Sprite
    {
        protected readonly UserControlledSprite player;
        protected readonly Level level;
        private int currentLife = 50;

        //--- Falls and clamps only; five unread drag/jump constants were dropped here.
        protected readonly MovementProfile physics = MovementProfile.CreateWalker();

        //--- Reused each step so the broadphase query does not allocate.
        private readonly List<StillObject> solidCandidates = new List<StillObject>();

        /// <summary>Patrol speed kept aside, because Velocity.X is both the patrol and the knockback.</summary>
        private readonly float patrolSpeed;

        //--- Flags and counters
        private int takeHitDelay = 599;//--- time that takes to do the loop or iterate through frames !!!
        private int takeHitTime = 0;
        private bool takingHit = false;

        private SpriteState currentState = SpriteState.Walk;

        public AutomatedSprite(Texture2D textureImage, Vector2 position, Point frameSize, int collisionOffset, Point currentFrame, Point sheetSize, Vector2 speed, int millisecondsPerFrame, string collisionCueName, float scale, UserControlledSprite player, Level level)
            : base(textureImage, position, frameSize, collisionOffset, currentFrame, sheetSize, speed, millisecondsPerFrame, collisionCueName, 10, scale)
        {
            this.player = player;
            this.level = level;
            this.patrolSpeed = Math.Abs(speed.X);
            StepHeight = physics.StepHeight;
            MaxWalkableSlopeDegrees = physics.MaxWalkableSlopeDegrees;
        }

        public override Vector2 Direction
        {
            get { return Velocity; }
        }

        /// <summary>True when the player is beside this actor, both horizontally and vertically.</summary>
        protected bool IsPlayerWithin(float horizontalRange, float verticalSlack)
        {
            if (Math.Abs(this.player.Position.X - this.position.X) > horizontalRange)
            {
                return false;
            }

            Rectangle mine = this.CollisionRectangle;
            mine.Inflate(0, (int)verticalSlack);
            Rectangle theirs = this.player.CollisionRectangle;

            return mine.Top <= theirs.Bottom && theirs.Top <= mine.Bottom;
        }

        public override bool IsDead() { return this.currentLife <= 0; }

        public override void Update(GameTime gameTime, Rectangle clientBounds)
        {
            this.EnforcePhysics(gameTime);
            this.EndureDamage(gameTime);
            base.Update(gameTime, clientBounds);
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
            if (CollisionRectangle.Intersects(this.player.CollisionRectangle))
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

        public void EnforcePhysics(GameTime gameTime)
        {
            float elapsed = Motion.ClampStep((float)gameTime.ElapsedGameTime.TotalSeconds);
            if (elapsed <= 0.0f)
            {
                return;
            }

            BeginPhysicsStep();

            Velocity.Y = MathHelper.Clamp(Velocity.Y + physics.Gravity * elapsed, -physics.MaxFallSpeed, physics.MaxFallSpeed);

            Velocity.X = MathHelper.Clamp(Velocity.X, -physics.MaxMoveSpeed, physics.MaxMoveSpeed);

            this.MoveAndCollide(elapsed);

            if (ContactBelow || ContactAbove)
            {
                Velocity.Y = 0;
            }
        }

        private void EndureDamage(GameTime gameTime)
        {
            //--- TAKE HIT {
            if (currentState == SpriteState.TakeHit && !takingHit)
            {
                takeHitTime = takeHitDelay;
                Game2x4.PlayCue(this.collisionCueName);
                CreateCarcassExplosionParticleEngine();
                takingHit = true;
            }
            else if (takingHit)
            {
                if (takeHitTime > 0)
                {
                    takeHitTime -= gameTime.ElapsedGameTime.Milliseconds;
                }
                else if (takeHitTime <= 0)
                {
                    takingHit = false;
                    this.currentState = SpriteState.Walk;

                    //--- Knockback adds into Velocity.X, which for a walker is its patrol speed, and nothing decays it.
                    Velocity.X = Velocity.X < 0.0f ? -patrolSpeed : patrolSpeed;

                    // finished taking the hit
                }
            }
        }

        public override void UpdateGroundState(CollisionType collisionType, Rectangle collisionRectangle = default(Rectangle), Surface surface = null)
        {
            base.UpdateGroundState(collisionType, collisionRectangle, surface);

            this.OnGround = true;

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


        private void CreateCarcassExplosionParticleEngine()
        {
            // coupling with level due to particle engine

            //--- Carcass fragments
            var rectangle = new Rectangle(
                this.CollisionRectangle.X,
                this.CollisionRectangle.Y + (this.CollisionRectangle.Height * 1 / 2),
                this.CollisionRectangle.Width / 2,
                this.CollisionRectangle.Height / 8);
            this.level.ParticleEngines.Add(this.level.ParticleEngineBuilder.CreateExplosionEngine(this.TextureImage, rectangle));

            //--- Blood
            this.level.ParticleEngines.Add(this.level.ParticleEngineBuilder.CreateExplosionEngineGroovy(rectangle));
        }

        public override void TakeHit(int hitStrength = 25)
        {
            if (this.takingHit)
            {
                return;
            }

            this.currentLife -= hitStrength;
            this.currentState = SpriteState.TakeHit;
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
    }
}
