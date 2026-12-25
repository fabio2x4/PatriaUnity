using Microsoft.Xna.Framework.Graphics;

namespace PMGuanabo2x4
{
    /// <summary>A creature that draws a picture of its own before the sprite batch begins (a lamp's small 3D model); true when it drew.</summary>
    public interface IPrerendered
    {
        bool Prerender(GraphicsDevice device);
    }

    public partial class Level
    {
        /// <summary>Lays each round body's skin on its mesh or its picture lit in relief, each falling trunk's lit picture, and each lamp's model, for this frame, before the
        /// sprite batch begins, since that switches targets.</summary>
        private void RollSkins()
        {
            RenderTargetBinding[] previous = null;
            bool drew = false;

            foreach (StillObject still in StillObjects)
            {
                if (still.LitLive && still.ActiveInScreen)
                {
                    previous ??= GraphicsDevice.GetRenderTargets();
                    drew |= still.PrerenderLight(GraphicsDevice);
                }

                if (still is not PushableObject body || !body.HasSkin || !still.ActiveInScreen)
                {
                    continue;
                }

                previous ??= GraphicsDevice.GetRenderTargets();
                body.RenderSkin(GraphicsDevice);
                drew = true;
            }

            foreach (Creatures.Creature creature in creatures)
            {
                if (creature is IPrerendered model)
                {
                    previous ??= GraphicsDevice.GetRenderTargets();
                    drew |= model.Prerender(GraphicsDevice);
                }
            }

            if (!drew)
            {
                return;
            }

            if (previous.Length > 0)
            {
                GraphicsDevice.SetRenderTargets(previous);
            }
            else
            {
                GraphicsDevice.SetRenderTarget(null);
            }
        }
    }
}
