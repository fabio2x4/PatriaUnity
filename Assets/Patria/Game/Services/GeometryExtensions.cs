using System;
using Microsoft.Xna.Framework;
using PMGuanabo2x4.Models;

namespace PMGuanabo2x4.Services
{
    public static class GeometryExtensions
    {
        /// <summary>
        /// Calculates the signed depth of intersection between two rectangles.
        /// </summary>
        /// <returns>
        /// The amount of overlap between two intersecting rectangles. These
        /// depth values can be negative depending on which wides the rectangles
        /// intersect. This allows callers to determine the correct direction
        /// to push objects in order to resolve collisions.
        /// If the rectangles are not intersecting, Vector2.Zero is returned.
        /// </returns>
        public static Vector2 GetIntersectionDepth(this Rectangle rectA, Rectangle rectB)
        {
            // Calculate half sizes.
            float halfWidthA = rectA.Width / 2.0f;
            float halfHeightA = rectA.Height / 2.0f;
            float halfWidthB = rectB.Width / 2.0f;
            float halfHeightB = rectB.Height / 2.0f;

            // Calculate centers.
            Vector2 centerA = new Vector2(rectA.Left + halfWidthA, rectA.Top + halfHeightA);
            Vector2 centerB = new Vector2(rectB.Left + halfWidthB, rectB.Top + halfHeightB);

            // Calculate current and minimum-non-intersecting distances between centers.
            float distanceX = centerA.X - centerB.X;
            float distanceY = centerA.Y - centerB.Y;
            float minDistanceX = halfWidthA + halfWidthB;
            float minDistanceY = halfHeightA + halfHeightB;

            // If we are not intersecting at all, return (0, 0).
            if (Math.Abs(distanceX) >= minDistanceX || Math.Abs(distanceY) >= minDistanceY)
                return Vector2.Zero;

            // Calculate and return intersection depths.
            float depthX = distanceX > 0 ? minDistanceX - distanceX : -minDistanceX - distanceX;
            float depthY = distanceY > 0 ? minDistanceY - distanceY : -minDistanceY - distanceY;
            return new Vector2(depthX, depthY);
        }

        /// <summary>
        /// Gets the position of the center of the bottom edge of the rectangle.
        /// </summary>
        public static Vector2 GetBottomCenter(this Rectangle rect)
        {
            return new Vector2(rect.X + rect.Width / 2.0f, rect.Bottom);
        }

        public static bool IntersectPixels(Rectangle rectangleA, Color[] dataA, Rectangle rectangleB, Color[] dataB)
        {
            // The bounds of the rectangle intersection
            int top = Math.Max(rectangleA.Top, rectangleB.Top);
            int bottom = Math.Min(rectangleA.Bottom, rectangleB.Bottom);
            int left = Math.Max(rectangleA.Left, rectangleB.Left);
            int right = Math.Min(rectangleA.Right, rectangleB.Right);

            // Check every point within the intersection bounds
            for (int y = top; y < bottom; y++)
            {
                for (int x = left; x < right; x++)
                {
                    // Get the color of both pixels at this point
                    Color colorA = dataA[(x - rectangleA.Left) + (y - rectangleA.Top) * rectangleA.Width];
                    Color colorB = dataB[(x - rectangleB.Left) + (y - rectangleB.Top) * rectangleB.Width];

                    // If both pixels are not completely transparent,
                    if (colorA.A != 0 && colorB.A != 0)
                    {
                        // then an intersection has been found
                        return true;
                    }
                }
            }

            // No intersection found
            return false;
        }

        public static Vector2 GetPixelCollisionIntersectionDepth(Rectangle rectangleA, Rectangle rectangleB)
        {
            float distanceX = rectangleA.Center.X - rectangleB.Center.X;
            float distanceY = rectangleA.Center.Y - rectangleB.Center.Y;

            return new Vector2(distanceX != 0 ? distanceX : rectangleA.Center.X, distanceY != 0 ? distanceY : rectangleA.Center.Y);
        }

        // Returns true if the lines intersect, otherwise false. If the lines
        // intersect, intersectionPoint holds the intersection point.
        public static bool Intersects2D(Point Point1, Point Point2, Point Point3, Point Point4, out Vector2 intersectionPoint)
        {
            float firstLineSlopeX, firstLineSlopeY, secondLineSlopeX, secondLineSlopeY;

            firstLineSlopeX = Point2.X - Point1.X;
            firstLineSlopeY = Point2.Y - Point1.Y;

            secondLineSlopeX = Point4.X - Point3.X;
            secondLineSlopeY = Point4.Y - Point3.Y;

            float s, t;
            s = (-firstLineSlopeY * (Point1.X - Point3.X) + firstLineSlopeX * (Point1.Y - Point3.Y)) / (-secondLineSlopeX * firstLineSlopeY + firstLineSlopeX * secondLineSlopeY);
            t = (secondLineSlopeX * (Point1.Y - Point3.Y) - secondLineSlopeY * (Point1.X - Point3.X)) / (-secondLineSlopeX * firstLineSlopeY + firstLineSlopeX * secondLineSlopeY);

            if (s >= 0 && s <= 1 && t >= 0 && t <= 1)
            {
                float intersectionPointX = Point1.X + (t * firstLineSlopeX);
                float intersectionPointY = Point1.Y + (t * firstLineSlopeY);

                // Collision detected
                intersectionPoint = new Vector2(intersectionPointX, intersectionPointY);

                return true;
            }

            intersectionPoint = Vector2.Zero;
            return false; // No collision
        }

        public static bool LinesIntersect(Line line1, Line line2)
        {
            float denom = ((line2.PointB.Y - line2.PointA.Y) * (line1.PointB.X - line1.PointA.X)) - ((line2.PointB.X - line2.PointA.X) * (line1.PointB.Y - line1.PointA.Y));
            return denom != 0;
        }

        public static bool LinesIntersect(Point LineA1, Point LineA2, Point LineB1, Point LineB2)
        {
            float denom = ((LineB2.Y - LineB1.Y) * (LineA2.X - LineA1.X)) - ((LineB2.X - LineB1.X) * (LineA2.Y - LineA1.Y));
            return denom != 0;
        }

        // SolveCircleSegmentCollision and ClosestPointFromCircle lived here until slopes moved to
        // SurfaceSolver's AABB foot-span test. Both are gone with the circle path, and with them
        // the "closest.Y < circle.Center.Y" clause that silently made every segment one-way.
    }
}
