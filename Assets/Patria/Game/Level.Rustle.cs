using System.Collections.Generic;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;

namespace PMGuanabo2x4
{
    /// <summary>Grass and vine leaves that answer him (Rustle.cs): worked each frame in view, the far ones drawn in the world, the near ones over him.</summary>
    public partial class Level
    {
        private readonly List<Rustle> rustles = new List<Rustle>();
        private float rustleClock;

        /// <summary>Behind his line, between the creatures (to 0.1474) and the plates (0.1485): each blade a depth of its own, far first.</summary>
        private const float RustleFar = 0.14845f, RustleNear = 0.14760f, RustleStep = 0.00000015f;

        private void UpdateRustles(float elapsed)
        {
            rustleClock += elapsed;

            if (rustles.Count == 0)
            {
                return;
            }

            Rectangle view = ViewWorld;
            Rectangle body = Player.CollisionRectangle;

            for (int i = 0; i < rustles.Count; i++)
            {
                rustles[i].Update(elapsed, rustleClock, body, Player.OnGround, view);
            }
        }

        /// <summary>Inside the world batch.</summary>
        private void DrawRustlesBehind(SpriteBatch spriteBatch)
        {
            Rectangle view = ViewWorld;
            float depth = RustleFar;

            for (int i = 0; i < rustles.Count; i++)
            {
                if (rustles[i].InView(view))
                {
                    depth = rustles[i].DrawBehind(spriteBatch, view, rustleClock, depth, RustleNear, RustleStep);
                }
            }
        }

        /// <summary>With the near lip of the ground, over his feet.</summary>
        private void DrawRustlesFront(SpriteBatch spriteBatch)
        {
            Rectangle view = ViewWorld;

            for (int i = 0; i < rustles.Count; i++)
            {
                if (rustles[i].InView(view))
                {
                    rustles[i].DrawFront(spriteBatch, view, rustleClock);
                }
            }
        }
    }
}
