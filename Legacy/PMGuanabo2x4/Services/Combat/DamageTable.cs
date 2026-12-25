using Microsoft.Xna.Framework;

namespace PMGuanabo2x4.Services.Combat
{
    /// <summary>
    /// Every damage value in the game, previously scattered as defaults and call-site literals.
    /// </summary>
    public static class DamageTable
    {
        /// <summary>
        /// The player's kick. Was the literal 30 in Level.UpdateSprites.
        /// </summary>
        public static DamageInfo Kick(Vector2 direction)
        {
            return new DamageInfo
            {
                Amount = 30,
                Direction = direction,
                Knockback = 520f,
                KnockUp = 260f,
                HitStopFrames = 5,
            };
        }

        /// <summary>
        /// Touching something authored to hurt: spikes, a crusher, a rolling rock. The amount comes
        /// from the level file, so one table entry covers every hazard in the game.
        /// </summary>
        public static DamageInfo Hazard(Vector2 direction, int amount)
        {
            return new DamageInfo
            {
                Amount = amount,
                Direction = direction,
                Knockback = 300f,
                KnockUp = 200f,
                HitStopFrames = 6,
            };
        }

        /// <summary>
        /// An enemy projectile striking the player. Was TakeHit's 10 default.
        /// </summary>
        public static DamageInfo EnemyProjectile(Vector2 direction)
        {
            return new DamageInfo
            {
                Amount = 10,
                Direction = direction,
                Knockback = 340f,
                KnockUp = 180f,
                HitStopFrames = 4,
            };
        }
    }
}
