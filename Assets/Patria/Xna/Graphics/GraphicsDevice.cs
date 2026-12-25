using System;
using Patria.Xna;

namespace Microsoft.Xna.Framework.Graphics
{
    /// <summary>Anything made on the device: named, tagged, disposable.</summary>
    public abstract class GraphicsResource : IDisposable
    {
        public GraphicsDevice GraphicsDevice { get; internal set; }
        public string Name { get; set; }
        public object Tag { get; set; }
        public bool IsDisposed { get; private set; }
        public event EventHandler<EventArgs> Disposing;

        public void Dispose()
        {
            if (IsDisposed)
            {
                return;
            }

            Disposing?.Invoke(this, EventArgs.Empty);
            Dispose(true);
            IsDisposed = true;
            GC.SuppressFinalize(this);
        }

        protected virtual void Dispose(bool disposing) { }

        public override string ToString()
        {
            return string.IsNullOrEmpty(Name) ? base.ToString() : Name;
        }
    }

    /// <summary>XNA's device: it holds the states and the targets, and hands every draw to the backend as it stands.</summary>
    public class GraphicsDevice : IDisposable
    {
        private RenderTargetBinding[] bound = Array.Empty<RenderTargetBinding>();
        private Viewport viewport;
        private Rectangle scissor;
        internal readonly GraphicsMetrics _graphicsMetrics = new GraphicsMetrics();

        public GraphicsDevice(int width, int height)
        {
            PresentationParameters = new PresentationParameters { BackBufferWidth = width, BackBufferHeight = height };
            viewport = new Viewport(0, 0, width, height);
            scissor = new Rectangle(0, 0, width, height);
            Textures = new TextureCollection();
            SamplerStates = new SamplerStateCollection();
            BlendState = BlendState.Opaque;
            DepthStencilState = DepthStencilState.Default;
            RasterizerState = RasterizerState.CullCounterClockwise;
        }

        public PresentationParameters PresentationParameters { get; private set; }
        public GraphicsAdapter Adapter { get { return GraphicsAdapter.DefaultAdapter; } }
        public TextureCollection Textures { get; private set; }
        public SamplerStateCollection SamplerStates { get; private set; }
        public BlendState BlendState { get; set; }
        public DepthStencilState DepthStencilState { get; set; }
        public RasterizerState RasterizerState { get; set; }
        public IndexBuffer Indices { get; set; }
        public GraphicsProfile GraphicsProfile { get { return GraphicsProfile.HiDef; } }
        public bool IsDisposed { get; private set; }

        /// <summary>The effect whose pass was applied last; the next draw is made with it.</summary>
        internal Effect CurrentEffect;

        /// <summary>The last effect applied that has a vertex stage: a pixel-only effect is drawn with its vertices, as SpriteBatch does.</summary>
        internal Effect VertexEffect;

        private VertexBuffer vertexBuffer;

        public Viewport Viewport
        {
            get { return viewport; }
            set { viewport = value; }
        }

        public Rectangle ScissorRectangle
        {
            get { return scissor; }
            set { scissor = value; }
        }

        /// <summary>The back buffer's size changed with the window.</summary>
        public void Resize(int width, int height)
        {
            PresentationParameters.BackBufferWidth = width;
            PresentationParameters.BackBufferHeight = height;

            if (bound.Length == 0)
            {
                viewport = new Viewport(0, 0, width, height);
                scissor = new Rectangle(0, 0, width, height);
            }
        }

        internal RenderTarget2D Target
        {
            get { return bound.Length > 0 ? bound[0].RenderTarget as RenderTarget2D : null; }
        }

        public void SetRenderTarget(RenderTarget2D renderTarget)
        {
            if (renderTarget == null)
            {
                SetRenderTargets(null);
            }
            else
            {
                SetRenderTargets(new RenderTargetBinding(renderTarget));
            }
        }

        public void SetRenderTargets(params RenderTargetBinding[] renderTargets)
        {
            bound = renderTargets == null ? Array.Empty<RenderTargetBinding>() : (RenderTargetBinding[])renderTargets.Clone();
            int width = PresentationParameters.BackBufferWidth;
            int height = PresentationParameters.BackBufferHeight;

            if (bound.Length > 0 && bound[0].RenderTarget is Texture2D first)
            {
                width = first.Width;
                height = first.Height;
            }

            viewport = new Viewport(0, 0, width, height);
            scissor = new Rectangle(0, 0, width, height);
        }

        public RenderTargetBinding[] GetRenderTargets()
        {
            return (RenderTargetBinding[])bound.Clone();
        }

        public void GetRenderTargets(RenderTargetBinding[] outTargets)
        {
            Array.Copy(bound, outTargets, Math.Min(bound.Length, outTargets.Length));
        }

        public int RenderTargetCount { get { return bound.Length; } }

        public void Clear(Color color)
        {
            Clear(ClearOptions.Target | ClearOptions.DepthBuffer | ClearOptions.Stencil, color.ToVector4(), viewport.MaxDepth, 0);
        }

        public void Clear(ClearOptions options, Color color, float depth, int stencil)
        {
            Clear(options, color.ToVector4(), depth, stencil);
        }

        public void Clear(ClearOptions options, Vector4 color, float depth, int stencil)
        {
            Backend.Graphics.Clear(Target, options, color, depth, stencil);
        }

        public void SetVertexBuffer(VertexBuffer buffer)
        {
            vertexBuffer = buffer;
        }

        public void DrawUserPrimitives<T>(PrimitiveType primitiveType, T[] vertexData, int vertexOffset, int primitiveCount) where T : struct, IVertexType
        {
            DrawUserPrimitives(primitiveType, vertexData, vertexOffset, primitiveCount, VertexDeclarationOf<T>());
        }

        public void DrawUserPrimitives<T>(PrimitiveType primitiveType, T[] vertexData, int vertexOffset, int primitiveCount, VertexDeclaration declaration) where T : struct
        {
            int count = VertexCount(primitiveType, primitiveCount);
            Submit(primitiveType, declaration, Copy(vertexData, vertexOffset, count), 0, count, null, 0, primitiveCount);
        }

        public void DrawUserIndexedPrimitives<T>(PrimitiveType primitiveType, T[] vertexData, int vertexOffset, int numVertices, short[] indexData, int indexOffset, int primitiveCount) where T : struct, IVertexType
        {
            DrawUserIndexedPrimitives(primitiveType, vertexData, vertexOffset, numVertices, indexData, indexOffset, primitiveCount, VertexDeclarationOf<T>());
        }

        public void DrawUserIndexedPrimitives<T>(PrimitiveType primitiveType, T[] vertexData, int vertexOffset, int numVertices, short[] indexData, int indexOffset, int primitiveCount, VertexDeclaration declaration) where T : struct
        {
            int indices = VertexCount(primitiveType, primitiveCount);
            Submit(primitiveType, declaration, Copy(vertexData, vertexOffset, numVertices), 0, numVertices, Copy(indexData, indexOffset, indices), 0, primitiveCount);
        }

        public void DrawUserIndexedPrimitives<T>(PrimitiveType primitiveType, T[] vertexData, int vertexOffset, int numVertices, int[] indexData, int indexOffset, int primitiveCount) where T : struct, IVertexType
        {
            int indices = VertexCount(primitiveType, primitiveCount);
            Submit(primitiveType, VertexDeclarationOf<T>(), Copy(vertexData, vertexOffset, numVertices), 0, numVertices, Copy(indexData, indexOffset, indices), 0, primitiveCount);
        }

        public void DrawIndexedPrimitives(PrimitiveType primitiveType, int baseVertex, int startIndex, int primitiveCount)
        {
            if (vertexBuffer == null || Indices == null)
            {
                return;
            }

            Submit(primitiveType, vertexBuffer.VertexDeclaration, vertexBuffer.Data, baseVertex, vertexBuffer.VertexCount - baseVertex, Indices.Data, startIndex, primitiveCount);
        }

        public void DrawIndexedPrimitives(PrimitiveType primitiveType, int baseVertex, int minVertexIndex, int numVertices, int startIndex, int primitiveCount)
        {
            DrawIndexedPrimitives(primitiveType, baseVertex, startIndex, primitiveCount);
        }

        public void DrawPrimitives(PrimitiveType primitiveType, int vertexStart, int primitiveCount)
        {
            if (vertexBuffer == null)
            {
                return;
            }

            Submit(primitiveType, vertexBuffer.VertexDeclaration, vertexBuffer.Data, vertexStart, VertexCount(primitiveType, primitiveCount), null, 0, primitiveCount);
        }

        private void Submit(PrimitiveType primitive, VertexDeclaration declaration, Array vertices, int vertexOffset, int vertexCount, Array indices, int indexOffset, int primitiveCount)
        {
            if (primitiveCount <= 0)
            {
                return;
            }

            var call = new DrawCall
            {
                Target = Target,
                Viewport = viewport,
                Scissor = scissor,
                Blend = BlendState,
                DepthStencil = DepthStencilState,
                Rasterizer = RasterizerState,
                Sampler = SamplerStates[0],
                Texture = Textures[0],
                Effect = CurrentEffect,
                Values = CurrentEffect?.Snapshot(),
                VertexEffect = VertexEffect != CurrentEffect ? VertexEffect : null,
                VertexValues = VertexEffect != CurrentEffect ? VertexEffect?.Snapshot() : null,
                Primitive = primitive,
                Declaration = declaration,
                Vertices = vertices,
                VertexOffset = vertexOffset,
                VertexCount = vertexCount,
                Indices = indices,
                IndexOffset = indexOffset,
                PrimitiveCount = primitiveCount,
            };
            Backend.Graphics.Draw(call);
        }

        public void Present()
        {
            Backend.Graphics.Present();
        }

        private static T[] Copy<T>(T[] source, int offset, int count)
        {
            count = Math.Max(0, Math.Min(count, source.Length - offset));
            var copy = new T[count];
            Array.Copy(source, offset, copy, 0, count);
            return copy;
        }

        private static int VertexCount(PrimitiveType primitive, int primitiveCount)
        {
            switch (primitive)
            {
                case PrimitiveType.LineList: return primitiveCount * 2;
                case PrimitiveType.LineStrip: return primitiveCount + 1;
                case PrimitiveType.TriangleList: return primitiveCount * 3;
                case PrimitiveType.TriangleStrip: return primitiveCount + 2;
                default: return primitiveCount;
            }
        }

        private static VertexDeclaration VertexDeclarationOf<T>() where T : struct, IVertexType
        {
            return default(T).VertexDeclaration;
        }

        public void Dispose()
        {
            IsDisposed = true;
        }
    }

    /// <summary>The device's own counters, kept only because SpriteBatcher counts sprites into them.</summary>
    public sealed class GraphicsMetrics
    {
        internal long _spriteCount;
        public long SpriteCount { get { return _spriteCount; } }
    }

    public sealed class PresentationParameters
    {
        public int BackBufferWidth { get; set; }
        public int BackBufferHeight { get; set; }
        public SurfaceFormat BackBufferFormat { get; set; } = SurfaceFormat.Color;
        public DepthFormat DepthStencilFormat { get; set; } = DepthFormat.Depth24Stencil8;
        public int MultiSampleCount { get; set; }
        public bool IsFullScreen { get; set; }
        public RenderTargetUsage RenderTargetUsage { get; set; } = RenderTargetUsage.DiscardContents;
        public Rectangle Bounds { get { return new Rectangle(0, 0, BackBufferWidth, BackBufferHeight); } }
    }

    public struct RenderTargetBinding
    {
        private readonly Texture renderTarget;

        public RenderTargetBinding(RenderTarget2D renderTarget)
        {
            this.renderTarget = renderTarget ?? throw new ArgumentNullException(nameof(renderTarget));
        }

        public Texture RenderTarget { get { return renderTarget; } }
        public int ArraySlice { get { return 0; } }

        public static implicit operator RenderTargetBinding(RenderTarget2D renderTarget)
        {
            return new RenderTargetBinding(renderTarget);
        }
    }

    public sealed class TextureCollection
    {
        private readonly Texture[] textures = new Texture[16];

        public Texture this[int index]
        {
            get { return textures[index]; }
            set { textures[index] = value; }
        }
    }

    public sealed class SamplerStateCollection
    {
        private readonly SamplerState[] states = new SamplerState[16];

        internal SamplerStateCollection()
        {
            for (int i = 0; i < states.Length; i++)
            {
                states[i] = SamplerState.LinearWrap;
            }
        }

        public SamplerState this[int index]
        {
            get { return states[index]; }
            set { states[index] = value ?? SamplerState.LinearWrap; }
        }
    }

    public struct DisplayMode
    {
        public DisplayMode(int width, int height)
        {
            Width = width;
            Height = height;
        }

        public int Width { get; }
        public int Height { get; }
        public SurfaceFormat Format { get { return SurfaceFormat.Color; } }
        public float AspectRatio { get { return Height == 0 ? 0 : (float)Width / Height; } }
        public Rectangle TitleSafeArea { get { return new Rectangle(0, 0, Width, Height); } }
    }

    public sealed class GraphicsAdapter
    {
        public static readonly GraphicsAdapter DefaultAdapter = new GraphicsAdapter();

        /// <summary>The desktop's size, set by the host.</summary>
        public static DisplayMode Desktop = new DisplayMode(1920, 1080);

        public string Description { get; set; } = "Patria";
        public DisplayMode CurrentDisplayMode { get { return Desktop; } }
        public bool IsDefaultAdapter { get { return true; } }
    }
}
