using System;
using System.Collections.Generic;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Models;
using PMGuanabo2x4.Services.Physics;

namespace PMGuanabo2x4
{
    /// <summary>The bottom of the world: the pits a chapter means, the gaps it does not, and putting him back when he finds one.</summary>
    public partial class Level
    {
        private List<PitModel> pits = new List<PitModel>();
        private bool everyGapIsAPit;

        /// <summary>Spans with no ground and no pit, as left and right world X, from the last coverage check.</summary>
        private readonly List<Point> groundGaps = new List<Point>();

        private string groundProblems = string.Empty;
        private string lastUnplannedFall = string.Empty;

        /// <summary>Where he last stood on ground that will still be there, or null before he has.</summary>
        private Vector2? lastSafeGround;

        private int safeGroundTick;

        /// <summary>1 the moment he is put back, easing to 0; the black laid over the view while it does.</summary>
        private float recoverFade;

        private readonly List<StillObject> groundCandidates = new List<StillObject>();

        /// <summary>Width of one column of the coverage check.</summary>
        private const int GroundColumn = 8;

        /// <summary>Narrower than this and no body fits through, so it is not worth reporting.</summary>
        private const int MinGroundGap = 24;

        private const float RecoverFadeSeconds = 0.6f;

        /// <summary>How far past each side of his middle the ground must carry on for a spot to count as safe.</summary>
        private const int SafeGroundHalfWidth = 28;

        /// <summary>How far above or below his feet that ground may be and still be what he stands on.</summary>
        private const int SafeGroundReach = 24;

        private const int SafeGroundEvery = 10;

        /// <summary>True inside a span the chapter authored as a pit.</summary>
        public bool IsInPit(float x)
        {
            if (everyGapIsAPit)
            {
                return true;
            }

            for (int i = 0; i < pits.Count; i++)
            {
                if (x >= pits[i].X && x < pits[i].X + pits[i].Width)
                {
                    return true;
                }
            }

            return false;
        }

        /// <summary>Below this, outside a pit, he has left the world by mistake: the death line, and never above the bottom of the view.</summary>
        public float RecoverY
        {
            get { return Math.Max(DeathY, WorldBottom); }
        }

        /// <summary>Puts him back on the last safe ground after a fall the chapter did not mean, at no cost. The trace names it as a level bug.</summary>
        public void RecoverFromFall()
        {
            Vector2 from = Player.Position;
            Vector2 back = lastSafeGround ?? PlayerStartPosition;

            lastUnplannedFall = "Unplanned fall at x " + (int)Player.CollisionRectangle.Center.X + ", back to " + Describe(back);

            if (Game2x4.Trace != null)
            {
                Game2x4.Trace.WriteLine("    UNPLANNED FALL at " + Describe(from) + " outside any pit; back to " + Describe(back));
            }

            Player.PutBack(back);
            recoverFade = 1.0f;
        }

        /// <summary>Remembers where he stands, every few frames, when what is under him is wide, still and lasting.</summary>
        private void NoteSafeGround()
        {
            if (++safeGroundTick < SafeGroundEvery)
            {
                return;
            }

            safeGroundTick = 0;

            if (!Player.OnGround || Player.InWater || Player.AttachedRope != null || Player.HeldBy != null)
            {
                return;
            }

            Rectangle body = Player.CollisionRectangle;
            int middle = body.Center.X;

            if (IsInPit(middle))
            {
                return;
            }

            int[] probes = { middle - SafeGroundHalfWidth, middle, middle + SafeGroundHalfWidth };

            for (int i = 0; i < probes.Length; i++)
            {
                float groundY;

                if (!TryGroundAt(probes[i], body.Bottom - SafeGroundReach, body.Bottom + SafeGroundReach, true, out groundY))
                {
                    return;
                }
            }

            lastSafeGround = Player.Position;
        }

        /// <summary>Eases the black off the view after he has been put back.</summary>
        private void UpdateRecoverFade(GameTime gameTime)
        {
            if (recoverFade > 0.0f)
            {
                recoverFade = Math.Max(0.0f, recoverFade - ((float)gameTime.ElapsedGameTime.TotalSeconds / RecoverFadeSeconds));
            }
        }

        private void DrawRecoverFade(SpriteBatch spriteBatch)
        {
            if (recoverFade <= 0.0f)
            {
                return;
            }

            //--- Smoothstep, so the view opens gently rather than at a constant rate.
            float alpha = recoverFade * recoverFade * (3.0f - (2.0f * recoverFade));
            spriteBatch.Draw(CommonTextures.EmptyTexture4Line, viewport.Bounds, Color.Black * alpha);
        }

        /// <summary>One span with no ground, for --trace: its ends and the ground just outside each.</summary>
        private void TraceHole(int from, int to, int bottom)
        {
            float west, east;
            bool hasWest = TryGroundAt(from - (GroundColumn / 2), TopY, bottom, false, out west);
            bool hasEast = TryGroundAt(to + (GroundColumn / 2), TopY, bottom, false, out east);
            Game2x4.Trace.WriteLine("    hole " + from + "-" + to + ", ground west " + (hasWest ? ((int)west).ToString() : "none")
                + ", east " + (hasEast ? ((int)east).ToString() : "none") + (IsInPit(from + ((to - from) / 2)) ? ", pit" : string.Empty));
        }

        /// <summary>Names every span with no ground above the bottom of the view that is not a pit, and every pit with ground under all of it.</summary>
        //--- After the solids are built: colliders only exist once their textures load.
        private void CheckGroundCoverage()
        {
            groundGaps.Clear();
            groundProblems = string.Empty;

            if (everyGapIsAPit)
            {
                return;
            }

            int right = 0;
            for (int i = 0; i < StillObjects.Count; i++)
            {
                right = Math.Max(right, StillObjects[i].CollisionRectangle.Right);
            }

            int bottom = (int)WorldBottom;
            int gapStart = -1;
            int holeStart = -1;
            var coveredPits = new bool[pits.Count];
            var pitHasHole = new bool[pits.Count];

            for (int x = 0; x <= right; x += GroundColumn)
            {
                float groundY;
                bool covered = x < right && TryGroundAt(x + (GroundColumn / 2), TopY, bottom, false, out groundY);
                bool inPit = IsInPit(x + (GroundColumn / 2));

                for (int p = 0; p < pits.Count; p++)
                {
                    if (x + (GroundColumn / 2) >= pits[p].X && x + (GroundColumn / 2) < pits[p].X + pits[p].Width)
                    {
                        coveredPits[p] = true;
                        pitHasHole[p] |= !covered;
                    }
                }

                bool gap = !covered && !inPit;

                //--- Under --trace, every span with no ground at all, pit or not, and the ground each side: what a jump has to cross.
                if (Game2x4.Trace != null && !covered && holeStart < 0)
                {
                    holeStart = x;
                }
                else if (Game2x4.Trace != null && covered && holeStart >= 0)
                {
                    TraceHole(holeStart, x, bottom);
                    holeStart = -1;
                }

                if (gap && gapStart < 0)
                {
                    gapStart = x;
                }
                else if (!gap && gapStart >= 0)
                {
                    if (x - gapStart >= MinGroundGap)
                    {
                        groundGaps.Add(new Point(gapStart, x));
                    }

                    gapStart = -1;
                }
            }

            var problems = new List<string>();

            if (groundGaps.Count > 0)
            {
                var spans = new List<string>();
                for (int i = 0; i < groundGaps.Count; i++)
                {
                    spans.Add(groundGaps[i].X + "-" + groundGaps[i].Y);
                }

                problems.Add("Ground gaps outside a pit (" + groundGaps.Count + "): " + string.Join(", ", spans));
            }

            for (int p = 0; p < pits.Count; p++)
            {
                if (coveredPits[p] && !pitHasHole[p])
                {
                    problems.Add("Pit at x " + (int)pits[p].X + " has ground under all of it; nothing can fall there");
                }
            }

            if (problems.Count == 0)
            {
                return;
            }

            groundProblems = string.Join("; ", problems);

            if (Game2x4.Trace != null)
            {
                Game2x4.Trace.WriteLine("    " + groundProblems);
            }
        }

        /// <summary>Names every object wholly above TopY or below the bottom of the world, where the camera never goes.</summary>
        private void CheckOutOfView()
        {
            var offenders = new List<string>();

            for (int i = 0; i < StillObjects.Count; i++)
            {
                Rectangle box = StillObjects[i].CollisionRectangle;

                if (box.Bottom <= TopY || box.Top >= WorldBottom)
                {
                    offenders.Add((StillObjects[i].Id ?? StillObjects[i].Intent.ToString()) + " at " + box.X + "," + box.Y);
                }
            }

            if (offenders.Count == 0)
            {
                return;
            }

            string problem = "Out of the camera's reach (" + offenders.Count + "): " + string.Join(", ", offenders);
            groundProblems = groundProblems.Length == 0 ? problem : groundProblems + "; " + problem;

            if (Game2x4.Trace != null)
            {
                Game2x4.Trace.WriteLine("    " + problem);
            }
        }

        /// <summary>The highest ground at this x between two heights; stable ground is nothing that moves, gives way, breaks or hurts.</summary>
        private bool TryGroundAt(int x, float top, float bottom, bool stableOnly, out float groundY, bool pastLedges = false)
        {
            groundY = float.MaxValue;

            QuerySolids(new Rectangle(x, (int)top, 1, Math.Max(1, (int)(bottom - top))), groundCandidates);

            for (int i = 0; i < groundCandidates.Count; i++)
            {
                StillObject solid = groundCandidates[i];
                float y;

                if ((!pastLedges || !solid.OneWay) && GroundTopAt(solid, x, top, bottom, stableOnly, out y) && y < groundY)
                {
                    groundY = y;
                }
            }

            //--- Water is kept out of the solids, so its bed is asked for apart from them.
            if (!stableOnly)
            {
                for (int i = 0; i < waters.Count; i++)
                {
                    Rectangle pool = waters[i].CollisionRectangle;

                    if (waters[i].HasBed && x >= pool.Left && x < pool.Right && pool.Top < bottom && pool.Top < groundY)
                    {
                        groundY = Math.Max(top, pool.Top);
                    }
                }
            }

            return groundY < float.MaxValue;
        }

        private static bool GroundTopAt(StillObject solid, int x, float top, float bottom, bool stableOnly, out float groundY)
        {
            groundY = 0.0f;

            if (!IsGroundKind(solid) || (stableOnly && (solid.IsBreakable || solid.Hurts > 0 || solid.Gives)))
            {
                return false;
            }

            return TopAt(solid, x, top, bottom, out groundY);
        }

        /// <summary>The highest top of one solid at x between top and bottom: its lines, or its box.</summary>
        private static bool TopAt(StillObject solid, int x, float top, float bottom, out float groundY)
        {
            groundY = 0.0f;
            ISurfaced surfaced = solid as ISurfaced;

            if (surfaced != null)
            {
                bool found = false;
                float best = float.MaxValue;

                for (int s = 0; s < surfaced.Surfaces.Count; s++)
                {
                    float y;
                    float slope;

                    if (SurfaceSolver.TryGetSurfaceY(surfaced.Surfaces[s], x, out y, out slope, top) && y >= top && y < bottom && y < best)
                    {
                        best = y;
                        found = true;
                    }
                }

                groundY = best;
                return found;
            }

            Rectangle box = solid.CollisionRectangle;

            if (x < box.Left || x >= box.Right || box.Top >= bottom || box.Bottom <= top)
            {
                return false;
            }

            groundY = Math.Max(top, box.Top);
            return true;
        }

        /// <summary>Lasting, still ground. Anything that moves, swings, opens or drops away is not somewhere to stand for good.</summary>
        private static bool IsGroundKind(StillObject solid)
        {
            if (!solid.IsSolid)
            {
                return false;
            }

            switch (solid.Intent)
            {
                case Intent.Moving:
                case Intent.SlopedMoving:
                case Intent.Pushable:
                case Intent.Pendulum:
                case Intent.Rope:
                case Intent.Pulley:
                case Intent.Responsive:
                case Intent.Door:
                case Intent.Boards:
                case Intent.Water:
                case Intent.Trough:
                    return false;

                default:
                    return true;
            }
        }

        /// <summary>The top of a ledge at x between two heights. A wall that runs on above the band is not a ledge, it is a wall.</summary>
        public bool TryLedgeTop(int x, float above, float below, out float top, bool crates = false)
        {
            top = float.MaxValue;

            QuerySolids(new Rectangle(x, (int)above, 1, Math.Max(1, (int)(below - above))), groundCandidates);

            for (int i = 0; i < groundCandidates.Count; i++)
            {
                float y;

                //--- A fence's top rail is gone over by climbing its mesh, never caught as a ledge.
                if (groundCandidates[i] is FenceObject || !groundCandidates[i].HandsTake)
                {
                    continue;
                }

                if ((GroundTopAt(groundCandidates[i], x, above, below, false, out y) || (crates && CrateTopAt(groundCandidates[i], x, above, below, out y))
                    || CarTopAt(groundCandidates[i], x, above, below, out y)) && y < top)
                {
                    top = y;
                }
            }

            return top < float.MaxValue && top > above + 0.5f;
        }

        /// <summary>A crate standing still is an edge his hands take like any other, so two stacked are a climb and not a wall.</summary>
        private static bool CrateTopAt(StillObject solid, int x, float above, float below, out float topY)
        {
            topY = 0.0f;
            Rectangle box = solid.CollisionRectangle;

            if (!(solid is PushableObject crate) || !crate.IsSolid || crate.Hidden || crate.Broken || crate.Afloat || crate.HazardActive
                || x < box.Left || x >= box.Right || box.Top >= below || box.Bottom <= above)
            {
                return false;
            }

            topY = Math.Max(above, box.Top);
            return true;
        }

        /// <summary>A pulley's board or car at rest has an edge his hands take, so a board left up is never out of reach (Fabio, 2026-12-14, L2's chandelier).</summary>
        private static bool CarTopAt(StillObject solid, int x, float above, float below, out float topY)
        {
            topY = 0.0f;
            Rectangle box = solid.CollisionRectangle;

            if (!(solid is PulleyObject car) || !car.IsSolid || car.Hidden || car.Speed != Vector2.Zero
                || x < box.Left || x >= box.Right || box.Top >= below || box.Top <= above)
            {
                return false;
            }

            topY = box.Top;
            return true;
        }

        /// <summary>True when nothing solid stands in this box: room for a body to be put there.</summary>
        public bool IsClear(Rectangle body)
        {
            QuerySolids(body, groundCandidates);

            for (int i = 0; i < groundCandidates.Count; i++)
            {
                //--- A trough is only a floor to a body, never in its way.
                if (!(groundCandidates[i] is TroughObject) && groundCandidates[i].Blocks(body))
                {
                    return false;
                }
            }

            return true;
        }

        /// <summary>True when this box's top is inside ground under its line: in the earth beside a wall, which IsClear, reading only the line, calls clear.</summary>
        public bool IsUnderGround(Rectangle body)
        {
            QuerySolids(body, groundCandidates);

            for (int i = 0; i < groundCandidates.Count; i++)
            {
                StillObject solid = groundCandidates[i];

                if (!(solid is ISurfaced surfaced) || !IsGroundKind(solid) || solid.OneWay)
                {
                    continue;
                }

                foreach (int x in new[] { body.Left + 1, body.Center.X, body.Right - 1 })
                {
                    if (!solid.CollisionRectangle.Contains(x, body.Top))
                    {
                        continue;
                    }

                    for (int s = 0; s < surfaced.Surfaces.Count; s++)
                    {
                        if (SurfaceSolver.TryGetSurfaceY(surfaced.Surfaces[s], x, out float y, out _) && y < body.Top)
                        {
                            return true;
                        }
                    }
                }
            }

            return false;
        }

        /// <summary>Where a broken piece lands: the highest ground at x below y, or nowhere.</summary>
        public float GroundBelow(float x, float fromY)
        {
            float groundY;
            return TryGroundAt((int)x, fromY, fromY + Game2x4.ClientBounds.Height, false, out groundY) ? groundY : float.MaxValue;
        }

        /// <summary>The highest terrain line at x below fromY: what a pool with Shore lies in, never a ledge, a box or another pool's bed.</summary>
        public float TerrainBelow(float x, float fromY)
        {
            float best = float.MaxValue;
            QuerySolids(new Rectangle((int)x, (int)fromY, 1, Game2x4.ClientBounds.Height), groundCandidates);

            for (int i = 0; i < groundCandidates.Count; i++)
            {
                StillObject solid = groundCandidates[i];

                if (solid.OneWay || !IsGroundKind(solid) || !(solid is ISurfaced surfaced))
                {
                    continue;
                }

                for (int s = 0; s < surfaced.Surfaces.Count; s++)
                {
                    if (SurfaceSolver.TryGetSurfaceY(surfaced.Surfaces[s], x, out float y, out _, fromY) && y >= fromY && y < best)
                    {
                        best = y;
                    }
                }
            }

            return best;
        }

        /// <summary>The top of anything solid at x below fromY, moving or not: what his shadow falls on while he is in the air.</summary>
        public float ShadowFloor(float x, float fromY)
        {
            float best = float.MaxValue;
            float bottom = fromY + Game2x4.ClientBounds.Height;
            QuerySolids(new Rectangle((int)x, (int)fromY, 1, (int)(bottom - fromY)), groundCandidates);

            for (int i = 0; i < groundCandidates.Count; i++)
            {
                if (groundCandidates[i].IsSolid && TopAt(groundCandidates[i], (int)x, fromY, bottom, out float y) && y < best)
                {
                    best = y;
                }
            }

            return best;
        }

        /// <summary>As GroundBelow, past the one-way ledges: a beam or a branch a stone falls by.</summary>
        public float FloorBelow(float x, float fromY)
        {
            float groundY;
            return TryGroundAt((int)x, fromY, fromY + Game2x4.ClientBounds.Height, false, out groundY, true) ? groundY : float.MaxValue;
        }

        /// <summary>Slices of the screen the rain is cut into once the view sinks under the ground.</summary>
        private const int RainStrips = 12;

        private readonly int[] rainFloors = new int[RainStrips];

        /// <summary>For each slice of the screen, the screen y of the highest ground in it: rain falls to there and no further.</summary>
        private int[] RainFloors()
        {
            int width = viewport.Width / RainStrips;

            for (int i = 0; i < RainStrips; i++)
            {
                float floor = float.MaxValue;
                //--- Both edges and the middle, so a strip half over a hole keeps out of it.
                for (int k = 0; k < 3; k++)
                {
                    float y;
                    int at = zoom >= 1.0f ? (int)cameraPosition + (i * width) + (k * (width - 1) / 2) : (int)WorldX((i * width) + (k * (width - 1) / 2));

                    if (TryGroundAt(at, TopY, WorldBottom, false, out y))
                    {
                        floor = Math.Min(floor, y);
                    }
                }

                rainFloors[i] = floor == float.MaxValue ? viewport.Height : (int)ScreenY(floor);
            }

            return rainFloors;
        }

        /// <summary>Pits in red and unplanned gaps in orange, for the Q overlay.</summary>
        private void DrawGroundOverlay(SpriteBatch spriteBatch)
        {
            int top = (int)TopY;
            int height = (int)WorldBottom - top;

            for (int i = 0; i < pits.Count; i++)
            {
                DebugDraw.Outline(spriteBatch, new Rectangle((int)pits[i].X, top, (int)pits[i].Width, height), Color.Red, 2);
            }

            for (int i = 0; i < groundGaps.Count; i++)
            {
                DebugDraw.Outline(spriteBatch, new Rectangle(groundGaps[i].X, top, groundGaps[i].Y - groundGaps[i].X, height), Color.Orange, 2);
            }
        }
    }
}
