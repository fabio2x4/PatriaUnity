using System;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;

namespace PMGuanabo2x4.Services.Presentation
{
    /// <summary>Lays the game out at a fixed design resolution and renders it at the window's own size, so his pen keeps every pixel it can.</summary>
    public sealed class VirtualScreen
    {
        private readonly GraphicsDeviceManager graphics;
        private RenderTarget2D target;

        /// <summary>Design units to frame pixels: every batch drawing into the frame (or a frame-sized target) multiplies its transform by it.</summary>
        public static Matrix Frame { get; private set; } = Matrix.Identity;

        /// <summary>Frame pixels per design unit, 1 or more.</summary>
        public static float Density { get; private set; } = 1.0f;

        /// <summary>A rectangle in design units as frame pixels, for scissor cuts.</summary>
        public static Rectangle ToFrame(Rectangle r)
        {
            int x0 = (int)Math.Floor(r.Left * Density), y0 = (int)Math.Floor(r.Top * Density);
            return new Rectangle(x0, y0, (int)Math.Ceiling(r.Right * Density) - x0, (int)Math.Ceiling(r.Bottom * Density) - y0);
        }

        /// <summary>Headless shots at the frame's own size (--shot-native), to judge sharpness; otherwise design size.</summary>
        public bool NativeShots { get; set; }

        /// <summary>The frame's pixel size.</summary>
        public Point FrameSize { get { return target == null ? new Point(DesignWidth, DesignHeight) : new Point(target.Width, target.Height); } }

        /// <summary>
        /// Resolution the game is authored against; all world and UI coordinates are in these units.
        /// </summary>
        public int DesignWidth { get; private set; }

        /// <summary>
        /// Resolution the game is authored against; all world and UI coordinates are in these units.
        /// </summary>
        public int DesignHeight { get; private set; }

        /// <summary>
        /// Logical screen rectangle every game system measures against, independent of the window.
        /// </summary>
        public Rectangle Bounds
        {
            get { return new Rectangle(0, 0, DesignWidth, DesignHeight); }
        }

        /// <summary>
        /// Where the scaled image lands inside the window, centred and aspect-preserving.
        /// </summary>
        public Rectangle Destination { get; private set; }

        /// <summary>
        /// Factor the design resolution is multiplied by to fill the window.
        /// </summary>
        public float Scale { get; private set; }

        /// <summary>
        /// Filtering used when scaling. Linear suits the rendered backgrounds; Point keeps pixel art crisp.
        /// </summary>
        public SamplerState Sampler { get; set; }

        public bool IsFullScreen
        {
            get { return graphics.IsFullScreen; }
        }

        public VirtualScreen(GraphicsDeviceManager graphics, int designWidth, int designHeight)
        {
            this.graphics = graphics;
            this.DesignWidth = designWidth;
            this.DesignHeight = designHeight;
            this.Sampler = SamplerState.LinearClamp;
            this.Scale = 1.0f;
        }

        /// <summary>
        /// Allocates the offscreen target. Call once content is loadable and after any design change.
        /// </summary>
        public void CreateTarget(GraphicsDevice device)
        {
            if (target != null)
            {
                target.Dispose();
            }

            Recalculate(device);
            Allocate(device);
        }

        /// <summary>The frame at the window's fitted size (never under the design size); remade when that size changes.</summary>
        private void Allocate(GraphicsDevice device)
        {
            int width = Math.Max(DesignWidth, Destination.Width);
            int height = Math.Max(DesignHeight, Destination.Height);
            if (target != null && !target.IsDisposed && target.Width == width && target.Height == height)
            {
                return;
            }

            target?.Dispose();

            //--- Preserved: the night is drawn in a target of its own mid-frame, and coming back must not wipe the chapter.
            target = new RenderTarget2D(device, width, height, false, device.PresentationParameters.BackBufferFormat, DepthFormat.None, 0, RenderTargetUsage.PreserveContents);
            Density = (float)width / DesignWidth;
            Frame = Matrix.CreateScale(Density, (float)height / DesignHeight, 1.0f);
        }

        /// <summary>
        /// Recomputes the letterboxed destination. Call whenever the window or design size changes.
        /// </summary>
        public void Recalculate(GraphicsDevice device)
        {
            int windowWidth = device.PresentationParameters.BackBufferWidth;
            int windowHeight = device.PresentationParameters.BackBufferHeight;

            if (windowWidth <= 0 || windowHeight <= 0)
            {
                return;
            }

            // The smaller of the two ratios is what fits without distorting.
            Scale = Math.Min((float)windowWidth / DesignWidth, (float)windowHeight / DesignHeight);

            int scaledWidth = (int)Math.Round(DesignWidth * Scale);
            int scaledHeight = (int)Math.Round(DesignHeight * Scale);

            Destination = new Rectangle(
                (windowWidth - scaledWidth) / 2,
                (windowHeight - scaledHeight) / 2,
                scaledWidth,
                scaledHeight);
        }

        /// <summary>
        /// Changes the resolution the game is authored against, reallocating the target.
        /// </summary>
        public void SetDesignResolution(GraphicsDevice device, int width, int height)
        {
            if (width <= 0 || height <= 0)
            {
                return;
            }

            DesignWidth = width;
            DesignHeight = height;
            CreateTarget(device);
        }

        /// <summary>
        /// Resizes the window, leaving the design resolution alone.
        /// </summary>
        public void SetWindowSize(GraphicsDevice device, int width, int height)
        {
            graphics.IsFullScreen = false;
            graphics.PreferredBackBufferWidth = width;
            graphics.PreferredBackBufferHeight = height;
            graphics.ApplyChanges();
            Recalculate(device);
        }

        /// <summary>
        /// Sizes the window to a whole multiple of the design resolution, clamped to the desktop.
        /// </summary>
        public void SetWindowScale(GraphicsDevice device, float multiplier)
        {
            DisplayMode desktop = device.Adapter.CurrentDisplayMode;
            int width = (int)Math.Round(DesignWidth * multiplier);
            int height = (int)Math.Round(DesignHeight * multiplier);

            if (width > desktop.Width || height > desktop.Height)
            {
                float fit = Math.Min((float)desktop.Width / DesignWidth, (float)desktop.Height / DesignHeight);
                width = (int)Math.Round(DesignWidth * fit);
                height = (int)Math.Round(DesignHeight * fit);
            }

            SetWindowSize(device, width, height);
        }

        /// <summary>
        /// Switches between borderless fullscreen at desktop resolution and the previous window size.
        /// </summary>
        public void ToggleFullScreen(GraphicsDevice device)
        {
            if (graphics.IsFullScreen)
            {
                graphics.IsFullScreen = false;
                graphics.PreferredBackBufferWidth = windowedWidth;
                graphics.PreferredBackBufferHeight = windowedHeight;
            }
            else
            {
                windowedWidth = graphics.PreferredBackBufferWidth;
                windowedHeight = graphics.PreferredBackBufferHeight;

                DisplayMode desktop = device.Adapter.CurrentDisplayMode;
                graphics.PreferredBackBufferWidth = desktop.Width;
                graphics.PreferredBackBufferHeight = desktop.Height;

                // Borderless rather than a hardware mode switch: faster to alt-tab out of.
                graphics.HardwareModeSwitch = false;
                graphics.IsFullScreen = true;
            }

            graphics.ApplyChanges();
            Recalculate(device);
        }

        private int windowedWidth = 1366;
        private int windowedHeight = 768;

        /// <summary>Full-screen pass applied when presenting. Null presents the frame untouched.</summary>
        public Effect PostEffect { get; set; }

        /// <summary>
        /// Directs subsequent drawing into the offscreen target at design resolution.
        /// </summary>
        public void BeginDraw(GraphicsDevice device)
        {
            //--- Here, between frames, so a resized window never swaps the frame out from under a draw.
            Allocate(device);
            device.SetRenderTarget(target);
        }

        /// <summary>
        /// Saves the finished frame — the post pass and all — so a change to how something looks can
        /// be seen rather than argued about. The image is the design resolution, not the window, so a
        /// shot means the same thing whatever size the window happens to be.
        /// </summary>
        public void Capture(GraphicsDevice device, SpriteBatch spriteBatch, string path)
        {
            if (target == null)
            {
                return;
            }

            int width = NativeShots ? target.Width : DesignWidth;
            int height = NativeShots ? target.Height : DesignHeight;
            using (RenderTarget2D shot = new RenderTarget2D(device, width, height, false,
                device.PresentationParameters.BackBufferFormat, DepthFormat.None, 0, RenderTargetUsage.DiscardContents))
            {
                device.SetRenderTarget(shot);
                device.Clear(Color.Black);

                //--- Through the same effect EndDraw uses, or the shot would be of a game nobody plays.
                spriteBatch.Begin(SpriteSortMode.Immediate, BlendState.Opaque, Sampler, DepthStencilState.None, RasterizerState.CullCounterClockwise, PostEffect);
                spriteBatch.Draw(target, new Rectangle(0, 0, width, height), Color.White);
                spriteBatch.End();

                device.SetRenderTarget(null);

                //--- A tool's strip of shots (.raw): the bare RGBA rows, for the PNG takes longer to pack than the game to play it.
                if (path.EndsWith(".raw", StringComparison.OrdinalIgnoreCase))
                {
                    byte[] rows = new byte[width * height * 4];
                    shot.GetData(rows);
                    System.IO.File.WriteAllBytes(path, rows);
                    return;
                }

                using (System.IO.FileStream file = System.IO.File.Create(path))
                {
                    shot.SaveAsPng(file, width, height);
                }
            }
        }

        public void EndDraw(GraphicsDevice device, SpriteBatch spriteBatch)
        {
            device.SetRenderTarget(null);
            device.Clear(Color.Black);

            //--- The whole frame goes through the post effect here, so every layer is treated alike.
            spriteBatch.Begin(SpriteSortMode.Immediate, BlendState.Opaque, Sampler, DepthStencilState.None, RasterizerState.CullCounterClockwise, PostEffect);
            spriteBatch.Draw(target, Destination, Color.White);
            spriteBatch.End();
        }

        /// <summary>
        /// Maps a point in window space to design space, for any future mouse or touch input.
        /// </summary>
        public Vector2 WindowToVirtual(Vector2 windowPoint)
        {
            if (Scale <= 0.0f)
            {
                return Vector2.Zero;
            }

            return new Vector2(
                (windowPoint.X - Destination.X) / Scale,
                (windowPoint.Y - Destination.Y) / Scale);
        }
    }
}
