using System.Collections.Generic;
using Microsoft.Xna.Framework;

namespace PMGuanabo2x4.Services.Physics
{
    /// <summary>
    /// Broadphase over the level's solids: statics binary-searched by X, movers always tested.
    /// </summary>
    public sealed class SolidIndex
    {
        private readonly List<StillObject> statics = new List<StillObject>();
        private readonly List<StillObject> movers = new List<StillObject>();

        /// <summary>
        /// Left edges of <see cref="statics"/>, ascending, so they can be binary searched.
        /// </summary>
        private int[] lefts = new int[0];

        /// <summary>
        /// Widest static collider, the distance an overlapping box can start before the query.
        /// </summary>
        private int widest;

        private bool dirty = true;

        /// <summary>
        /// Indexed static solids, for the debug console.
        /// </summary>
        public int StaticCount { get { return statics.Count; } }

        /// <summary>
        /// Always-tested movers, for the debug console.
        /// </summary>
        public int MoverCount { get { return movers.Count; } }

        /// <summary>
        /// Candidates returned by the most recent query, for the debug console.
        /// </summary>
        public int LastCandidateCount { get; private set; }

        /// <summary>
        /// Marks the index stale. Call whenever the level's solid list gains or loses an object.
        /// </summary>
        public void Invalidate()
        {
            dirty = true;
        }

        /// <summary>
        /// Fills <paramref name="results"/> with the solids that could overlap <paramref name="bounds"/>.
        /// </summary>
        public void Query(List<StillObject> source, Rectangle bounds, List<StillObject> results)
        {
            results.Clear();

            if (dirty)
            {
                Rebuild(source);
            }

            // Anything starting further left than the widest collider cannot reach us.
            int i = LowerBound(bounds.Left - widest);
            for (; i < statics.Count && lefts[i] <= bounds.Right; i++)
            {
                if (statics[i].CollisionRectangle.Right >= bounds.Left)
                {
                    results.Add(statics[i]);
                }
            }

            // Movers change X every frame, so they are not worth indexing.
            for (int m = 0; m < movers.Count; m++)
            {
                results.Add(movers[m]);
            }

            LastCandidateCount = results.Count;
        }

        private void Rebuild(List<StillObject> source)
        {
            statics.Clear();
            movers.Clear();

            for (int i = 0; i < source.Count; i++)
            {
                StillObject solid = source[i];

                //--- Anything whose X can change must stay unindexed; a cached left edge goes stale
                //--- the moment it moves, and the binary search then walks straight past it.
                if (solid.Intent == Intent.Moving || solid.Intent == Intent.SlopedMoving || solid.Intent == Intent.Pushable)
                {
                    movers.Add(solid);
                }
                else
                {
                    statics.Add(solid);
                }
            }

            statics.Sort(CompareByLeft);

            if (lefts.Length != statics.Count)
            {
                lefts = new int[statics.Count];
            }

            widest = 0;
            for (int i = 0; i < statics.Count; i++)
            {
                Rectangle r = statics[i].CollisionRectangle;
                lefts[i] = r.Left;
                if (r.Width > widest)
                {
                    widest = r.Width;
                }
            }

            dirty = false;
        }

        private static int CompareByLeft(StillObject a, StillObject b)
        {
            return a.CollisionRectangle.Left.CompareTo(b.CollisionRectangle.Left);
        }

        /// <summary>
        /// First index into <see cref="lefts"/> whose value is at least <paramref name="x"/>.
        /// </summary>
        private int LowerBound(int x)
        {
            int lo = 0;
            int hi = statics.Count;
            while (lo < hi)
            {
                int mid = lo + ((hi - lo) >> 1);
                if (lefts[mid] < x)
                {
                    lo = mid + 1;
                }
                else
                {
                    hi = mid;
                }
            }

            return lo;
        }
    }
}
