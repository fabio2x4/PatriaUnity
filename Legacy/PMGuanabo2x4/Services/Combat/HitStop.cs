namespace PMGuanabo2x4.Services.Combat
{
    /// <summary>
    /// Freezes the simulation for a few frames on impact, so a hit reads as weight rather than a number.
    /// </summary>
    public static class HitStop
    {
        private static int framesRemaining;

        /// <summary>
        /// True while the world should hold still. Drawing continues as normal.
        /// </summary>
        public static bool IsActive
        {
            get { return framesRemaining > 0; }
        }

        /// <summary>
        /// Requests a freeze. The longest outstanding request wins, so a big hit is never shortened.
        /// </summary>
        public static void Request(int frames)
        {
            if (frames > framesRemaining)
            {
                framesRemaining = frames;
            }
        }

        /// <summary>
        /// Consumes one frame of freeze. Returns true if the caller should skip its update.
        /// </summary>
        public static bool Consume()
        {
            if (framesRemaining <= 0)
            {
                return false;
            }

            framesRemaining--;
            return true;
        }

        /// <summary>
        /// Drops any pending freeze, for level restarts and transitions.
        /// </summary>
        public static void Clear()
        {
            framesRemaining = 0;
        }
    }
}
