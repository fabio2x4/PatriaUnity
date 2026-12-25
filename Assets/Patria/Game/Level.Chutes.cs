using System;
using System.Collections.Generic;
using Microsoft.Xna.Framework;

namespace PMGuanabo2x4
{
    /// <summary>Chutes: stretches of steep ground he goes down on his seat, feet first, and what the ground's slope is under him.</summary>
    public partial class Level
    {
        private List<ChuteModel> chutes = new List<ChuteModel>();

        /// <summary>The chute whose span holds x, or null.</summary>
        public ChuteModel ChuteAt(float x)
        {
            for (int i = 0; i < chutes.Count; i++)
            {
                if (x >= chutes[i].From && x <= chutes[i].To)
                {
                    return chutes[i];
                }
            }

            return null;
        }

        /// <summary>How far the ground falls per pixel east across x, read either side of his feet; false where either side has none near them.</summary>
        public bool GroundSlopeAt(float x, float feet, out float fall)
        {
            const float Half = 18.0f;
            const float Look = 48.0f;

            float west = GroundBelow(x - Half, feet - Look);
            float east = GroundBelow(x + Half, feet - Look);
            fall = 0.0f;

            if (west == float.MaxValue || east == float.MaxValue || Math.Abs(west - feet) > 2 * Look || Math.Abs(east - feet) > 2 * Look)
            {
                return false;
            }

            fall = (east - west) / (2 * Half);
            return true;
        }
    }
}
