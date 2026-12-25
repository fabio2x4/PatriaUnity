using System;
using Microsoft.Xna.Framework;
using PMGuanabo2x4.Models;
using PMGuanabo2x4.Sprites;

namespace PMGuanabo2x4.Services.Physics
{
    /// <summary>
    /// Resolves an AABB against a polyline surface, replacing the old circle-vs-segment path.
    /// </summary>
    public static class SurfaceSolver
    {
        /// <summary>
        /// How far below the feet a surface is still grabbed, so running downhill does not launch the body.
        /// </summary>
        public const float SnapDownDistance = 12.0f;

        /// <summary>
        /// Inset from the box edges for the foot samples, keeping corners from catching on a rise.
        /// </summary>
        private const int FootInset = 4;

        /// <summary>
        /// Downward speed above which a body counts as falling onto a surface rather than walking into it.
        /// </summary>
        private const float FallingSpeed = 100.0f;

        /// <summary>Height of the surface under <paramref name="x"/> and how steep it is, looking no higher than <paramref name="notAbove"/>.</summary>
        public static bool TryGetSurfaceY(Surface surface, float x, out float y, out float slopeDegrees, float notAbove = float.MinValue)
        {
            y = 0.0f;
            slopeDegrees = 0.0f;

            Line best = null;
            float bestY = float.MaxValue;

            for (int i = 0; i < surface.Lines.Count; i++)
            {
                Line line = surface.Lines[i];
                float minX = Math.Min(line.PointA.X, line.PointB.X);
                float maxX = Math.Max(line.PointA.X, line.PointB.X);

                if (x < minX || x > maxX)
                {
                    continue;
                }

                //--- A line whose own span sits entirely above the asking body is walked under, not stood on.
                if (Math.Max(line.PointA.Y, line.PointB.Y) < notAbove)
                {
                    continue;
                }

                float run = line.PointB.X - line.PointA.X;
                float lineY = Math.Abs(run) < 0.0001f
                    ? Math.Min(line.PointA.Y, line.PointB.Y)
                    : line.PointA.Y + ((line.PointB.Y - line.PointA.Y) * ((x - line.PointA.X) / run));

                // Smallest Y wins: on a screen with Y down, that is the topmost surface.
                if (lineY < bestY)
                {
                    bestY = lineY;
                    best = line;
                }
            }

            if (best == null)
            {
                return false;
            }

            y = bestY;
            slopeDegrees = SlopeDegrees(best);
            return true;
        }

        /// <summary>
        /// Angle of a segment from horizontal, always positive.
        /// </summary>
        public static float SlopeDegrees(Line line)
        {
            Vector2 delta = line.PointB - line.PointA;
            return MathHelper.ToDegrees((float)Math.Atan2(Math.Abs(delta.Y), Math.Abs(delta.X)));
        }

        /// <summary>Height of one segment at an x, and how steep it is there. False when x is off its ends.</summary>
        private static bool HeightAt(Line line, float x, out float y, out float slopeDegrees)
        {
            y = 0.0f;
            slopeDegrees = 0.0f;

            float minX = Math.Min(line.PointA.X, line.PointB.X);
            float maxX = Math.Max(line.PointA.X, line.PointB.X);

            if (x < minX || x > maxX)
            {
                return false;
            }

            float run = line.PointB.X - line.PointA.X;

            y = Math.Abs(run) < 0.0001f
                ? Math.Min(line.PointA.Y, line.PointB.Y)
                : line.PointA.Y + ((line.PointB.Y - line.PointA.Y) * ((x - line.PointA.X) / run));

            slopeDegrees = SlopeDegrees(line);
            return true;
        }

        /// <summary>
        /// True when a body resting on this line at this x would be standing inside the shape rather
        /// than on top of it. A traced outline runs up one side of a piece and back down the other, so
        /// one x carries the crest, the underside of the arch and the ground below it, and all three
        /// look identical to a test that only asks how high a line is. Counting the lines above tells
        /// them apart: open air is crossed an even number of times and the inside of the shape an odd
        /// one, which is the ordinary crossing rule. Without it the underside is standable, and the
        /// body walks along a line with terrain drawn above and below it.
        /// </summary>
        private static bool StandingInside(Surface surface, float x, float y)
        {
            int above = 0;

            for (int i = 0; i < surface.Lines.Count; i++)
            {
                Line line = surface.Lines[i];

                //--- Half open at the right end, so an x under a vertex two segments share is counted
                //--- once. Counted twice it flips the parity, and the ground either side of every
                //--- vertex in the chapter would disagree about which side of the shape it is on.
                if (x >= Math.Max(line.PointA.X, line.PointB.X))
                {
                    continue;
                }

                float height;
                float slope;

                //--- Strictly above, so the candidate line never counts itself.
                if (HeightAt(line, x, out height, out slope) && height < y)
                {
                    above++;
                }
            }

            return (above & 1) == 1;
        }

        /// <summary>
        /// The part of a segment that lies inside a box, as parameters along it. False when it misses.
        /// What a body collides with is the piece of a line actually inside it, which is what this finds.
        /// </summary>
        private static bool Clip(Line line, Rectangle box, out float t0, out float t1)
        {
            t0 = 0.0f;
            t1 = 1.0f;

            float dx = line.PointB.X - line.PointA.X;
            float dy = line.PointB.Y - line.PointA.Y;

            float[] p = { -dx, dx, -dy, dy };
            float[] q =
            {
                line.PointA.X - box.Left,
                box.Right - line.PointA.X,
                line.PointA.Y - box.Top,
                box.Bottom - line.PointA.Y,
            };

            for (int i = 0; i < 4; i++)
            {
                //--- Parallel to this edge: either inside it for its whole length or nowhere near it.
                if (Math.Abs(p[i]) < 0.0001f)
                {
                    if (q[i] < 0.0f)
                    {
                        return false;
                    }

                    continue;
                }

                float r = q[i] / p[i];

                if (p[i] < 0.0f)
                {
                    if (r > t1)
                    {
                        return false;
                    }

                    if (r > t0)
                    {
                        t0 = r;
                    }
                }
                else
                {
                    if (r < t0)
                    {
                        return false;
                    }

                    if (r < t1)
                    {
                        t1 = r;
                    }
                }
            }

            return true;
        }

        /// <summary>Where a segment is at a parameter along it.</summary>
        private static Vector2 At(Line line, float t)
        {
            return new Vector2(
                line.PointA.X + ((line.PointB.X - line.PointA.X) * t),
                line.PointA.Y + ((line.PointB.Y - line.PointA.Y) * t));
        }

        /// <summary>
        /// Places the body on top of the surface, sampling across its foot span rather than a circle.
        /// </summary>
        public static bool ResolveVertical(Sprite sprite, Surface surface)
        {
            Rectangle box = sprite.CollisionRectangle;
            int inset = Math.Min(FootInset, box.Width / 4);

            float highest = float.MaxValue;
            bool found = false;

            // A body dropping onto a surface may be lifted a long way, but one walking
            // into a face may only step up: that is what stops a cliff being climbed on foot.
            //--- Half its height, not all of it: a line above its middle is a lid, and lifting a falling body onto one teleported him 143px onto L8's second peak.
            bool falling = sprite.Direction.Y > FallingSpeed;
            float maxLift = falling ? Math.Max(sprite.StepHeight, box.Height * 0.5f) : sprite.StepHeight;

            // Highest walkable ground under the feet is what the body stands on.
            float[] samples = { box.Left + inset, box.Center.X, box.Right - inset };

            for (int i = 0; i < samples.Length; i++)
            {
                for (int s = 0; s < surface.Lines.Count; s++)
                {
                    float y;
                    float slope;

                    if (!HeightAt(surface.Lines[s], samples[i], out y, out slope))
                    {
                        continue;
                    }

                    // A face too steep to stand on offers no support, but it must not veto a
                    // walkable sample beside it: that dropped the body at the edge of a mound,
                    // where the steep side segment is the topmost one under the foot span.
                    if (slope > sprite.MaxWalkableSlopeDegrees)
                    {
                        continue;
                    }

                    //--- Ground is what it could be standing on: nothing higher than it could be lifted
                    //--- onto anyway. A line above that is a lid or a wall, and both are somebody else's
                    //--- business — the ceiling pass below and the horizontal one.
                    if (y < sprite.CollisionBottom - maxLift)
                    {
                        continue;
                    }

                    //--- And it has to be a line the shape can be stood on from outside. The underside
                    //--- of an arch is ground by every other test here, and standing on it puts the
                    //--- body inside the terrain with the piece drawn above and below it.
                    if (StandingInside(surface, samples[i], y))
                    {
                        continue;
                    }

                    if (y < highest)
                    {
                        highest = y;
                        found = true;
                    }
                }
            }

            if (!found)
            {
                return ResolveCeiling(sprite, surface, box);
            }

            // Float bottom, not box.Bottom: the rectangle is int-truncated, so resolving against
            // a float surface never settles and the body oscillates by a pixel every frame.
            float penetration = sprite.CollisionBottom - highest;

            // Whole pixels, as the circle solver used to do explicitly "to avoid trembling":
            // everything downstream reads an int collider, so a fractional rest height never settles.
            penetration = (float)Math.Round(penetration);

            // Below the surface: lift onto it. Ignore a body entirely under it, which has fallen through.
            if (penetration > 0.0f && penetration <= maxLift)
            {
                sprite.Position = new Vector2(sprite.Position.X, sprite.Position.Y - penetration);
                sprite.ReportVerticalContact(-penetration);
                sprite.UpdateGroundState(CollisionType.LineCircle, surface: surface);
                return true;
            }

            // Just above it and already grounded: stick, so running downhill does not launch the body.
            if (penetration <= 0.0f && -penetration <= SnapDownDistance && sprite.OnGround && sprite.Direction.Y >= 0.0f)
            {
                sprite.Position = new Vector2(sprite.Position.X, sprite.Position.Y - penetration);
                sprite.ReportVerticalContact(penetration);
                sprite.UpdateGroundState(CollisionType.LineCircle, surface: surface);
                return true;
            }

            return ResolveCeiling(sprite, surface, box);
        }

        /// <summary>
        /// Stops a body that has put its head through a surface. A traced outline runs over a shape as
        /// well as under it, so a line above the body's middle is a lid and not a floor it failed to
        /// reach; without this the underside of an arch is the one part of it you can walk through.
        /// </summary>
        private static bool ResolveCeiling(Sprite sprite, Surface surface, Rectangle box)
        {
            //--- Only ever against a body going up. One on its way down is passing a floor it has not
            //--- been caught by yet, and pushing it further down is how a near miss becomes a fall.
            if (sprite.Direction.Y > 0.0f)
            {
                return false;
            }

            int inset = Math.Min(FootInset, box.Width / 4);
            float[] samples = { box.Left + inset, box.Center.X, box.Right - inset };

            float lowest = float.MinValue;
            bool found = false;

            for (int i = 0; i < samples.Length; i++)
            {
                for (int s = 0; s < surface.Lines.Count; s++)
                {
                    float y;
                    float slope;

                    if (!HeightAt(surface.Lines[s], samples[i], out y, out slope))
                    {
                        continue;
                    }

                    //--- Only what is over him and already inside him: under the crown, above the middle.
                    //--- A steep face is a wall, and belongs to the horizontal pass rather than here.
                    if (slope > sprite.MaxWalkableSlopeDegrees || y >= box.Center.Y || y <= box.Top)
                    {
                        continue;
                    }

                    if (y > lowest)
                    {
                        lowest = y;
                        found = true;
                    }
                }
            }

            if (!found)
            {
                return false;
            }

            float push = (float)Math.Round(lowest - box.Top);

            if (push <= 0.0f)
            {
                return false;
            }

            sprite.Position = new Vector2(sprite.Position.X, sprite.Position.Y + push);
            sprite.ReportVerticalContact(push);

            if (Game2x4.Trace != null)
            {
                Game2x4.Trace.WriteLine("    head hit a surface at " + box.Center.X + "," + (int)lowest
                    + ", pushed down " + (int)push);
            }

            return true;
        }

        /// <summary>
        /// The face a body moving this way runs into: how far back its leading edge has to go, and the
        /// tallest rise it could climb instead. One segment at a time against the box it would enter,
        /// so an outline that runs up and over is solid everywhere it is drawn rather than only on top.
        /// </summary>
        /// <remarks>
        /// Takes a box and a direction rather than a sprite, because a crate asks exactly this question
        /// and asking it differently is how the two came to disagree about what a wall is.
        /// </remarks>
        public static bool TryWall(Surface surface, Rectangle box, float bottom, float stepHeight, float directionX, out float push, out float climb)
        {
            push = 0.0f;
            climb = 0.0f;

            bool blocked = false;
            bool rightward = directionX >= 0.0f;
            float edgeX = rightward ? box.Right : box.Left;

            for (int i = 0; i < surface.Lines.Count; i++)
            {
                Line line = surface.Lines[i];

                //--- What a line is comes from how it lies. Flatter than forty-five degrees it is
                //--- something to stand on or to duck under, and the vertical pass owns it; steeper
                //--- than that it is a face. Pushing a body sideways off a shallow line is how a rock
                //--- falling past a hillside got thrown half its own width across the map: the chord a
                //--- diagonal cuts through a wide box is long, and clearing it is an enormous shove.
                if (Math.Abs(line.PointB.Y - line.PointA.Y) <= Math.Abs(line.PointB.X - line.PointA.X))
                {
                    continue;
                }

                float t0;
                float t1;

                if (!Clip(line, box, out t0, out t1))
                {
                    continue;
                }

                Vector2 a = At(line, t0);
                Vector2 b = At(line, t1);

                //--- A piece of line lying entirely in the top half is a lid, and the ceiling pass has
                //--- it. Blocking here instead would squeeze a body out sideways from under an overhang.
                if (Math.Max(a.Y, b.Y) <= box.Center.Y)
                {
                    continue;
                }

                //--- And it has to be ahead. A face at the back of the box is one the body is leaving,
                //--- and reading that as a block is a body pinned against the wall it just touched.
                if (rightward ? Math.Min(a.X, b.X) < box.Center.X : Math.Max(a.X, b.X) > box.Center.X)
                {
                    continue;
                }

                // Block on height, not on angle. A rise the body can step over is left to the
                // vertical pass; only one too tall to climb on foot pushes back.
                float height;
                float slope;

                //--- Measured where the body is walking into it, which for a ramp is barely above its
                //--- feet and for a face it has reached is the whole of it. A segment that stops short
                //--- of the leading edge is answered by the highest of it that is inside the box.
                float rise = HeightAt(line, edgeX, out height, out slope)
                    ? bottom - height
                    : bottom - Math.Min(a.Y, b.Y);

                if (rise <= stepHeight)
                {
                    if (rise > climb)
                    {
                        climb = rise;
                    }

                    continue;
                }

                //--- Out the way it came in: the leading edge goes back to where the face enters the box.
                float candidate = rightward
                    ? Math.Min(a.X, b.X) - box.Right
                    : Math.Max(a.X, b.X) - box.Left;

                if (rightward ? candidate >= 0.0f : candidate <= 0.0f)
                {
                    continue;
                }

                //--- The deepest face wins, so one segment cannot undo what another already asked for.
                if (!blocked || Math.Abs(candidate) > Math.Abs(push))
                {
                    push = candidate;
                }

                blocked = true;
            }

            return blocked;
        }

        /// <summary>
        /// The lowest line lying over a body, for anything asking how much room it has above it. A
        /// traced outline has an underside, so a sloped piece is a lid as well as a floor.
        /// </summary>
        public static bool TryCeilingY(Surface surface, Rectangle box, out float y)
        {
            y = float.MinValue;
            bool found = false;

            float[] samples = { box.Left, box.Center.X, box.Right };

            for (int i = 0; i < samples.Length; i++)
            {
                for (int s = 0; s < surface.Lines.Count; s++)
                {
                    float height;
                    float slope;

                    if (!HeightAt(surface.Lines[s], samples[i], out height, out slope))
                    {
                        continue;
                    }

                    //--- Over its head, and the lowest such: what it would meet first on the way up.
                    if (height > box.Top || height <= y)
                    {
                        continue;
                    }

                    y = height;
                    found = true;
                }
            }

            return found;
        }

        /// <summary>
        /// Blocks the body against a face it is walking into. The same question a crate asks, asked
        /// through the same code, so the two cannot come to disagree about what a wall is.
        /// </summary>
        public static bool ResolveHorizontal(Sprite sprite, Surface surface)
        {
            float push;
            float climb;

            if (!TryWall(surface, sprite.CollisionRectangle, sprite.CollisionBottom, sprite.StepHeight, sprite.Direction.X, out push, out climb))
            {
                return false;
            }

            push = (float)Math.Round(push);

            if (push == 0.0f)
            {
                return false;
            }

            sprite.Position = new Vector2(sprite.Position.X + push, sprite.Position.Y);
            sprite.ReportHorizontalContact(push);
            sprite.UpdateHorizontalState();
            return true;
        }
    }
}
