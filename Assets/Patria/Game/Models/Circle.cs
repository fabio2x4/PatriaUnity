using Microsoft.Xna.Framework;

namespace PMGuanabo2x4.Models
{
    public class Circle
    {
        /// <summary>
        /// Center position of the circle.
        /// </summary>
        public Vector2 Center;

        /// <summary>
        /// Radius of the circle.
        /// </summary>
        public float Radius;

        /// <summary>
        /// Constructs a new circle.
        /// </summary>
        public Circle(Vector2 position, float radius)
        {
            this.Center = position;
            this.Radius = radius;
        }
    }
}
