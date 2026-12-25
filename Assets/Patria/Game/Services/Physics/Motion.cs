using System;

namespace PMGuanabo2x4.Services.Physics
{
    /// <summary>
    /// Frame-rate independent building blocks for the movement solvers.
    /// </summary>
    public static class Motion
    {
        /// <summary>
        /// Rate the old per-frame drag was tuned against (IsFixedTimeStep at 60Hz).
        /// </summary>
        public const float ReferenceFramesPerSecond = 60.0f;

        /// <summary>
        /// Longest step to integrate at once, so a stall cannot tunnel a body through a wall.
        /// </summary>
        public const float MaxStepSeconds = 1.0f / 30.0f;

        /// <summary>
        /// Exponential drag over an arbitrary step; matches the old per-frame decay at 60fps.
        /// </summary>
        public static float ApplyDrag(float velocity, float dragPerFrame, float elapsed)
        {
            if (dragPerFrame >= 1.0f)
            {
                return velocity;
            }

            if (dragPerFrame <= 0.0f)
            {
                return 0.0f;
            }

            return velocity * (float)Math.Pow(dragPerFrame, elapsed * ReferenceFramesPerSecond);
        }

        /// <summary>
        /// Clamps a raw elapsed time to a safely integrable step.
        /// </summary>
        public static float ClampStep(float elapsed)
        {
            if (elapsed <= 0.0f)
            {
                return 0.0f;
            }

            return elapsed > MaxStepSeconds ? MaxStepSeconds : elapsed;
        }
    }
}
