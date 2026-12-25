using Microsoft.Xna.Framework;

namespace PMGuanabo2x4
{
    /// <summary>The church's one-point camera (tools/ballpen/lens.py) for a beat drawn in depth: s into the depth from his line, v up from the ground, t east of x0.</summary>
    public readonly struct Lens
    {
        public readonly float X0, Ground, CamT, F, Eye;

        public Lens(float[] entry)
        {
            X0 = entry[0];
            Ground = entry[1];
            CamT = entry[2];
            F = entry[3];
            Eye = entry[4];
        }

        /// <summary>A point in the world.</summary>
        public Vector2 World(float s, float v, float t)
        {
            float z = F - s;
            return new Vector2(X0 + CamT + (F * (t - CamT) / z), Ground - Eye + (F * (Eye - v) / z));
        }

        /// <summary>The world y a level face at height v is seen at, s deep.</summary>
        public float Y(float s, float v)
        {
            return Ground - Eye + (F * (Eye - v) / (F - s));
        }

        /// <summary>The s where a level face at height v is seen at world y.</summary>
        public float DepthAt(float y, float v)
        {
            return F - (F * (Eye - v) / (y - Ground + Eye));
        }
    }
}
