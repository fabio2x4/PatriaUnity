using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Models;
using PMGuanabo2x4.Sprites;

namespace PMGuanabo2x4
{
    /// <summary>A chain-link fence across his way, drawn at a slant (tools/ballpen/fence.py): solid in its Box, climbed by its mesh with Up, gone over at its top.</summary>
    public class FenceObject : StillObject
    {
        public FenceObject(Texture2D textureImage, FenceObjectModel model, UserControlledSprite player)
            : base(textureImage, new Vector2(model.Position.X, model.Position.Y), model.Scale > 0.0f ? model.Scale : 1.0f, player, Intent.Fence)
        {
            FitBox(model.Box);
        }

        /// <summary>Where it crosses his line.</summary>
        public float LineX { get { return CollisionRectangle.Center.X; } }

        /// <summary>Its top rail, which he goes over.</summary>
        public float Top { get { return CollisionRectangle.Top; } }

        /// <summary>The ground at its foot.</summary>
        public float Foot { get { return CollisionRectangle.Bottom; } }
    }
}
