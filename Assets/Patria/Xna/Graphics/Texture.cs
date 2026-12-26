using System;
using System.IO;
using System.Runtime.InteropServices;
using Patria.Xna;

namespace Microsoft.Xna.Framework.Graphics
{
    public abstract class Texture : GraphicsResource
    {
        public SurfaceFormat Format { get; protected set; } = SurfaceFormat.Color;
        public int LevelCount { get; protected set; } = 1;

        /// <summary>The backend's own object for this texture (a Unity texture), kept here so the backend needs no table.</summary>
        public object Native;

        private static int lastKey;

        //--- MonoGame's: SpriteBatch sorts by it in Texture mode.
        internal readonly int SortingKey = System.Threading.Interlocked.Increment(ref lastKey);
    }

    /// <summary>
    /// A picture: the backend holds the GPU copy. The CPU keeps level 0's pixels only of what the game made; one from the content is read
    /// again from the disk each time it is asked for, and nothing is held for one never written.
    /// </summary>
    public class Texture2D : Texture
    {
        private Color[] pixels;
        private PictureCache.Stored stored;

        public Texture2D(GraphicsDevice graphicsDevice, int width, int height)
            : this(graphicsDevice, width, height, false, SurfaceFormat.Color)
        {
        }

        public Texture2D(GraphicsDevice graphicsDevice, int width, int height, bool mipmap, SurfaceFormat format)
        {
            if (width <= 0 || height <= 0)
            {
                throw new ArgumentOutOfRangeException(nameof(width), "A texture must be at least 1x1.");
            }

            GraphicsDevice = graphicsDevice;
            Width = width;
            Height = height;
            Format = format;
            LevelCount = mipmap ? Levels(width, height) : 1;
            Backend.Graphics.TextureCreated(this);
        }

        /// <summary>A picture loaded with its pixels already processed (the content pipeline's colour key and premultiply).</summary>
        internal Texture2D(GraphicsDevice graphicsDevice, int width, int height, bool mipmap, Color[] processed)
        {
            GraphicsDevice = graphicsDevice;
            Width = width;
            Height = height;
            LevelCount = mipmap ? Levels(width, height) : 1;
            pixels = processed;
            Backend.Graphics.TextureCreated(this);
        }

        /// <summary>A picture of the content whose processed pixels stay on the disk.</summary>
        internal Texture2D(GraphicsDevice graphicsDevice, bool mipmap, PictureCache.Stored stored)
        {
            GraphicsDevice = graphicsDevice;
            Width = stored.Width;
            Height = stored.Height;
            LevelCount = mipmap ? Levels(Width, Height) : 1;
            this.stored = stored;
            Backend.Graphics.TextureCreated(this);
        }

        public int Width { get; }
        public int Height { get; }
        internal float TexelWidth { get { return 1f / Width; } }
        internal float TexelHeight { get { return 1f / Height; } }
        public Rectangle Bounds { get { return new Rectangle(0, 0, Width, Height); } }

        /// <summary>Level 0's pixels, row by row from the top, held on the CPU from now on.</summary>
        protected Color[] Pixels
        {
            get
            {
                if (pixels == null)
                {
                    var held = new Color[Width * Height];
                    stored?.Read(Bounds, held);
                    pixels = held;
                    stored = null;
                }

                return pixels;
            }
        }

        /// <summary>Copies level 0's pixels, or a rectangle of them, row by row from the top; the backend uploads with it.</summary>
        public void CopyPixels(Rectangle r, Span<Color> into)
        {
            if (r.X < 0 || r.Y < 0 || r.Right > Width || r.Bottom > Height)
            {
                throw new ArgumentOutOfRangeException(nameof(r), "Outside the picture.");
            }

            if (pixels != null)
            {
                for (int y = 0; y < r.Height; y++)
                {
                    new ReadOnlySpan<Color>(pixels, ((r.Y + y) * Width) + r.X, r.Width).CopyTo(into.Slice(y * r.Width, r.Width));
                }
            }
            else if (stored != null)
            {
                stored.Read(r, into);
            }
            else
            {
                into.Slice(0, r.Width * r.Height).Clear();
            }
        }

        private static int Levels(int width, int height)
        {
            int levels = 1;
            int size = Math.Max(width, height);

            while (size > 1)
            {
                size /= 2;
                levels++;
            }

            return levels;
        }

        public void SetData<T>(T[] data) where T : struct
        {
            SetData(0, null, data, 0, data.Length);
        }

        public void SetData<T>(T[] data, int startIndex, int elementCount) where T : struct
        {
            SetData(0, null, data, startIndex, elementCount);
        }

        public void SetData<T>(int level, Rectangle? rect, T[] data, int startIndex, int elementCount) where T : struct
        {
            if (level != 0)
            {
                return;
            }

            Rectangle r = rect ?? Bounds;
            ReadOnlySpan<Color> source = MemoryMarshal.Cast<T, Color>(new ReadOnlySpan<T>(data, startIndex, elementCount));
            Color[] held = Pixels;

            for (int y = 0; y < r.Height; y++)
            {
                int count = Math.Min(r.Width, source.Length - (y * r.Width));

                if (count <= 0)
                {
                    break;
                }

                source.Slice(y * r.Width, count).CopyTo(new Span<Color>(held, ((r.Y + y) * Width) + r.X, count));
            }

            Backend.Graphics.TextureChanged(this, r);
        }

        public void GetData<T>(T[] data) where T : struct
        {
            GetData(0, null, data, 0, data.Length);
        }

        public void GetData<T>(T[] data, int startIndex, int elementCount) where T : struct
        {
            GetData(0, null, data, startIndex, elementCount);
        }

        public void GetData<T>(int level, Rectangle? rect, T[] data, int startIndex, int elementCount) where T : struct
        {
            Rectangle r = rect ?? Bounds;
            Refresh(r);
            Span<Color> target = MemoryMarshal.Cast<T, Color>(new Span<T>(data, startIndex, elementCount));

            if (target.Length >= r.Width * r.Height)
            {
                CopyPixels(r, target);
                return;
            }

            //--- Asked for fewer than the rectangle holds: its first ones.
            var all = new Color[r.Width * r.Height];
            CopyPixels(r, all);
            new ReadOnlySpan<Color>(all, 0, target.Length).CopyTo(target);
        }

        /// <summary>A render target's pixels are on the GPU: they are read back before the CPU copy is read.</summary>
        protected virtual void Refresh(Rectangle rect) { }

        public void SaveAsPng(Stream stream, int width, int height)
        {
            Refresh(Bounds);
            Png.Write(stream, Pixels, Width, Height, width, height);
        }

        public static Texture2D FromStream(GraphicsDevice graphicsDevice, Stream stream)
        {
            Png.Image image = Png.Read(stream);
            return new Texture2D(graphicsDevice, image.Width, image.Height, false, image.Pixels);
        }

        public static Texture2D FromFile(GraphicsDevice graphicsDevice, string path)
        {
            using (FileStream stream = File.OpenRead(path))
            {
                return FromStream(graphicsDevice, stream);
            }
        }

        protected override void Dispose(bool disposing)
        {
            Backend.Graphics.TextureDisposed(this);
            base.Dispose(disposing);
        }
    }

    public class RenderTarget2D : Texture2D, IRenderTarget
    {
        public RenderTarget2D(GraphicsDevice graphicsDevice, int width, int height)
            : this(graphicsDevice, width, height, false, SurfaceFormat.Color, DepthFormat.None, 0, RenderTargetUsage.DiscardContents)
        {
        }

        public RenderTarget2D(GraphicsDevice graphicsDevice, int width, int height, bool mipMap, SurfaceFormat preferredFormat, DepthFormat preferredDepthFormat)
            : this(graphicsDevice, width, height, mipMap, preferredFormat, preferredDepthFormat, 0, RenderTargetUsage.DiscardContents)
        {
        }

        public RenderTarget2D(GraphicsDevice graphicsDevice, int width, int height, bool mipMap, SurfaceFormat preferredFormat, DepthFormat preferredDepthFormat, int preferredMultiSampleCount, RenderTargetUsage usage)
            : base(graphicsDevice, width, height, mipMap, preferredFormat)
        {
            DepthStencilFormat = preferredDepthFormat;
            MultiSampleCount = preferredMultiSampleCount;
            RenderTargetUsage = usage;
        }

        public DepthFormat DepthStencilFormat { get; }
        public int MultiSampleCount { get; }
        public RenderTargetUsage RenderTargetUsage { get; }
        public bool IsContentLost { get { return false; } }

        protected override void Refresh(Rectangle rect)
        {
            Backend.Graphics.ReadBack(this, rect, Pixels);
        }
    }
}
