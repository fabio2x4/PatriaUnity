namespace PMGuanabo2x4.Services.Physics
{
    /// <summary>
    /// Tuning for one kind of moving body. Was duplicated as consts across the three sprite classes.
    /// </summary>
    public sealed class MovementProfile
    {
        //--- Horizontal
        public float MoveAcceleration = 11000.0f;
        public float MaxMoveSpeed = 1750.0f;

        /// <summary>
        /// Fraction of horizontal speed kept per 1/60s; applied via Motion.ApplyDrag.
        /// </summary>
        public float GroundDrag = 0.48f;
        public float AirDrag = 0.58f;

        //--- Vertical
        public float Gravity = 3400.0f;
        public float MaxFallSpeed = 550.0f;
        public float JumpLaunchVelocity = -3500.0f;
        public float MaxJumpTime = 0.35f;
        public float JumpControlPower = 0.14f;

        /// <summary>
        /// Grace period after leaving a ledge during which a jump still works.
        /// </summary>
        public float CoyoteTime = 0.10f;

        /// <summary>
        /// How long a jump press is remembered if it lands just before touchdown.
        /// </summary>
        public float JumpBufferTime = 0.12f;

        /// <summary>
        /// Vertical overlap up to which a solid counts as a step to climb rather than a wall to block.
        /// </summary>
        public float StepHeight = 20.0f;

        /// <summary>
        /// Sanity backstop only; what can actually be climbed is decided by StepHeight, not angle.
        /// </summary>
        public float MaxWalkableSlopeDegrees = 85.0f;

        /// <summary>
        /// Authority when reversing direction in mid-air; forward acceleration is never damped.
        /// </summary>
        public float AirControl = 0.35f;

        /// <summary>
        /// Upward speed kept when the jump button is released mid-ascent, giving variable jump height.
        /// </summary>
        public float JumpCutMultiplier = 0.45f;

        /// <summary>
        /// Seconds of immunity after taking a hit, during which the sprite flashes.
        /// </summary>
        public float InvulnerabilityTime = 0.9f;

        /// <summary>
        /// Below this the body is treated as stopped. Drag decays geometrically and never
        /// actually reaches zero, so a residual velocity kept the camera look-ahead alive
        /// long after the player had visibly stopped moving.
        /// </summary>
        public float RestSpeed = 1.0f;

        /// <summary>
        /// Player: full horizontal control, drag, controllable jump.
        /// </summary>
        public static MovementProfile CreatePlayer()
        {
            return new MovementProfile();
        }

        /// <summary>
        /// Walkers: gravity and a clamp only; steered by InvertVelocity at surface edges.
        /// </summary>
        public static MovementProfile CreateWalker()
        {
            return new MovementProfile
            {
                MoveAcceleration = 0.0f,
                GroundDrag = 1.0f,
                AirDrag = 1.0f,
            };
        }

        /// <summary>
        /// Evolved foes: gravity plus a longer jump arc.
        /// </summary>
        public static MovementProfile CreateEvolvedFoe()
        {
            return new MovementProfile
            {
                MoveAcceleration = 0.0f,
                GroundDrag = 1.0f,
                AirDrag = 1.0f,
                MaxJumpTime = 0.63f,
            };
        }
    }
}
