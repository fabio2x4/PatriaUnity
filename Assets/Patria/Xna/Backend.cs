using System;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;

namespace Patria.Xna
{
    /// <summary>What draws: Unity's in the player, none in a headless run. The XNA layer above it never knows which.</summary>
    public interface IGraphicsBackend
    {
        void TextureCreated(Texture2D texture);

        /// <summary>A picture came from the content with its final pixels: the time to put it on the GPU, not in the middle of play.</summary>
        void TextureLoaded(Texture2D texture);

        /// <summary>The CPU pixels of level 0 changed in this rectangle; upload them.</summary>
        void TextureChanged(Texture2D texture, Rectangle rect);

        void TextureDisposed(Texture2D texture);

        /// <summary>Fills the CPU copy of a render target from what was drawn into it.</summary>
        void ReadBack(RenderTarget2D target, Rectangle rect, Color[] into);

        void Clear(RenderTarget2D target, ClearOptions options, Vector4 color, float depth, int stencil);

        void Draw(DrawCall call);

        /// <summary>The frame is finished: the back buffer goes to the screen.</summary>
        void Present();
    }

    /// <summary>One draw as the device stood when it was asked for: states, target, texture, effect, geometry.</summary>
    public sealed class DrawCall
    {
        public RenderTarget2D Target;
        public Viewport Viewport;
        public Rectangle Scissor;
        public BlendState Blend;
        public DepthStencilState DepthStencil;
        public RasterizerState Rasterizer;
        public SamplerState Sampler;
        public Texture Texture;
        public Effect Effect;
        public EffectValues Values;

        /// <summary>When Effect is pixel-only: the effect whose vertex stage draws it, and its values.</summary>
        public Effect VertexEffect;
        public EffectValues VertexValues;
        public PrimitiveType Primitive;
        public VertexDeclaration Declaration;
        public Array Vertices;
        public int VertexOffset;
        public int VertexCount;
        public Array Indices;
        public int IndexOffset;
        public int PrimitiveCount;
    }

    /// <summary>An effect's parameters copied at the draw, so a later change does not reach a draw already made.</summary>
    public sealed class EffectValues
    {
        public readonly System.Collections.Generic.Dictionary<string, object> Values = new System.Collections.Generic.Dictionary<string, object>();
    }

    /// <summary>The backend in use, set by the host before the game starts.</summary>
    public static class Backend
    {
        public static IGraphicsBackend Graphics = new NullBackend();

        /// <summary>The Content folder the game reads: StreamingAssets/Content in Unity, the repo's copy headless.</summary>
        public static string ContentRoot = "Content";

        /// <summary>Where the game writes (saves, settings, crash log, shots).</summary>
        public static string DataRoot = ".";

        /// <summary>Where decoded pictures are kept (PictureCache); null reads the PNGs every time.</summary>
        public static string PictureCache;

        /// <summary>True in the editor, which writes what the cache lacks and checks the PNG's time; a player's cache came whole with its build.</summary>
        public static bool PictureCacheGrows;
    }

    /// <summary>Draws nothing; textures keep only their CPU pixels.</summary>
    public sealed class NullBackend : IGraphicsBackend
    {
        public void TextureCreated(Texture2D texture) { }
        public void TextureLoaded(Texture2D texture) { }
        public void TextureChanged(Texture2D texture, Rectangle rect) { }
        public void TextureDisposed(Texture2D texture) { }
        public void ReadBack(RenderTarget2D target, Rectangle rect, Color[] into) { }
        public void Clear(RenderTarget2D target, ClearOptions options, Vector4 color, float depth, int stencil) { }
        public void Draw(DrawCall call) { }
        public void Present() { }
    }
}
