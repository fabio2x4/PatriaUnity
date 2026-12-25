using Microsoft.Xna.Framework;

namespace PMGuanabo2x4.Services.Combat
{
    /// <summary>
    /// One hit: how much it hurts, which way it throws the target, and how hard it lands.
    /// </summary>
    public struct DamageInfo
    {
        /// <summary>
        /// Life removed from the target.
        /// </summary>
        public int Amount;

        /// <summary>
        /// Unit vector from attacker to target; the direction knockback is applied along.
        /// </summary>
        public Vector2 Direction;

        /// <summary>
        /// Speed added along Direction, in the same units as Velocity.
        /// </summary>
        public float Knockback;

        /// <summary>
        /// Upward speed added on top of Knockback, so hits pop the target rather than just sliding it.
        /// </summary>
        public float KnockUp;

        /// <summary>
        /// Frames the whole simulation freezes on impact, which is what gives a hit its weight.
        /// </summary>
        public int HitStopFrames;

        /// <summary>
        /// Builds the direction from two world positions, falling back to a sideways push.
        /// </summary>
        public static Vector2 DirectionBetween(Vector2 from, Vector2 to)
        {
            Vector2 delta = to - from;
            if (delta.LengthSquared() < 0.0001f)
            {
                return new Vector2(1f, 0f);
            }

            delta.Normalize();
            return delta;
        }
    }
}
