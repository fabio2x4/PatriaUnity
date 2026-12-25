using Microsoft.Xna.Framework;

namespace PMGuanabo2x4.Models
{
    public class Line
    {
        public Vector2 PointA { get; set; }
        public Vector2 PointB { get; set; }

        public Line(Vector2 a, Vector2 b)
        {
            PointA = a;
            PointB = b;
        }

        ///<summary>
        /// Slope of the line. Pendiente de la recta. Devuelve cero si (X2 - X1) == 0.
        ///</summary>
        public float M
        {
            get
            {
                // Was written without parentheses, so it bound as
                // PointB.Y - (PointA.Y / PointB.X) - PointA.X and returned nonsense.
                float run = PointB.X - PointA.X;
                return run != 0 ? (PointB.Y - PointA.Y) / run : 0;
            }
        }
    }
}
