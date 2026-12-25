using System.Linq;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;

namespace PMGuanabo2x4
{
    public class Layer
    {
        public Texture2D[] Textures { get; private set; }
        public float ScrollRate { get; private set; }

        /// <summary>
        /// Multiplier applied when drawing, so layer art need not be authored at the design resolution.
        /// </summary>
        public float Scale { get; private set; }

        /// <summary>
        /// Height of one segment after scaling.
        /// </summary>
        protected int SegmentHeight
        {
            get { return (int)System.Math.Round(Textures[0].Height * Scale); }
        }

        public int Width { get { return Textures.Sum(t => t.Width); } }

        /// <summary>How far this layer is washed toward the chapter's haze colour, 0 to 1.</summary>
        public float Fade { get; set; }

        /// <summary>[from, to, fall] where the layer is there, and where it goes; null for always and never.</summary>
        public float[] Shown { get; set; }
        public float[] Hidden { get; set; }

        /// <summary>[from, to] in world x the layer is drawn over, and optionally [top, bottom] in world y, cut there on the screen; null for everywhere.</summary>
        public float[] Cut { get; set; }

        /// <summary>The part of the screen the layer is drawn on with the view's corner at cameraPosition, cameraY, drawn back by zoom about its middle; empty once its cut is off the screen.</summary>
        /// <summary>The threshold (Level.Thresholds.cs) it is outside or inside of, by Id; null for neither.</summary>
        public string Outside { get; set; }
        public string Inside { get; set; }

        /// <summary>Set each frame by the level from Outside/Inside: [from, to] in world x it is kept to past the swap, and whether it is gone.</summary>
        public float[] SideCut { get; set; }
        public bool SideGone { get; set; }

        /// <summary>A cut narrowed to a side's [from, to]; either may be null.</summary>
        public static float[] Clipped(float[] cut, float[] side)
        {
            if (side == null)
            {
                return cut;
            }

            if (cut == null || cut.Length < 2)
            {
                return side;
            }

            float[] both = (float[])cut.Clone();
            both[0] = System.Math.Max(cut[0], side[0]);
            both[1] = System.Math.Min(cut[1], side[1]);
            return both;
        }

        public Rectangle CutOn(float cameraPosition, float cameraY, Rectangle screen, float zoom = 1.0f)
        {
            float[] Cut = Clipped(this.Cut, SideCut);

            if (Cut == null || Cut.Length < 2)
            {
                return screen;
            }

            float ox = cameraPosition;
            float oy = cameraY;
            float k = 1.0f;

            //--- Drawn back, a world line is nearer the middle of the frame than its distance from the corner.
            if (zoom < 1.0f)
            {
                k = zoom;
                ox = cameraPosition + (screen.Width * 0.5f) - (screen.Width * 0.5f / zoom);
                oy = cameraY + (screen.Height * 0.5f) - (screen.Height * 0.5f / zoom);
            }

            int left = System.Math.Max(screen.Left, (int)System.Math.Round((Cut[0] - ox) * k));
            int right = System.Math.Min(screen.Right, (int)System.Math.Round((Cut[1] - ox) * k));
            int top = Cut.Length > 3 ? System.Math.Max(screen.Top, (int)System.Math.Round(System.Math.Max((Cut[2] - oy) * k, -1.0e6f))) : screen.Top;
            int bottom = Cut.Length > 3 ? System.Math.Min(screen.Bottom, (int)System.Math.Round(System.Math.Min((Cut[3] - oy) * k, 1.0e6f))) : screen.Bottom;
            return right > left && bottom > top ? new Rectangle(left, top, right - left, bottom - top) : Rectangle.Empty;
        }

        /// <summary>The layer is there only once this signal has fired, and gone once HiddenAfter has: the sky of the morning after.</summary>
        public string ShownAfter { get; set; }
        public string HiddenAfter { get; set; }

        /// <summary>True while ShownAfter and HiddenAfter let the layer be there.</summary>
        public bool ShownBy(PMGuanabo2x4.Services.Events.EventBus bus)
        {
            return (string.IsNullOrWhiteSpace(ShownAfter) || bus.HasFired(ShownAfter)) && (string.IsNullOrWhiteSpace(HiddenAfter) || !bus.HasFired(HiddenAfter));
        }

        /// <summary>How much of the layer is there with the view's middle at x, from Shown and Hidden.</summary>
        public float PresenceAt(float x)
        {
            return Presence(Shown, Hidden, x);
        }

        /// <summary>How much of something kept to a Shown and a Hidden stretch is there with the view's middle at x.</summary>
        public static float Presence(float[] shown, float[] hidden, float x)
        {
            float there = shown == null ? 1.0f : Within(shown, x);
            return hidden == null ? there : there * (1.0f - Within(hidden, x));
        }

        private static float Within(float[] span, float x)
        {
            if (span.Length < 2)
            {
                return 1.0f;
            }

            float fall = span.Length > 2 && span[2] > 0.0f ? span[2] : 1.0f;
            float t = MathHelper.Clamp(System.Math.Min(x - span[0], span[1] - x) / fall, 0.0f, 1.0f);
            return t * t * (3.0f - (2.0f * t));
        }

        public Layer(Texture2D[] textures, float scrollRate, float scale = 1.0f)
        {
            Textures = textures;
            ScrollRate = scrollRate;
            Scale = scale <= 0.0f ? 1.0f : scale;
        }

        /// <summary>
        /// Scales a layer so one segment spans the design width exactly. Use for art of any size.
        /// </summary>
        public static float ScaleToFitWidth(Texture2D texture)
        {
            return texture == null || texture.Width == 0
                ? 1.0f
                : (float)Game2x4.DesignWidth / texture.Width;
        }

        /// <summary>
        /// Draws one segment at the layer's scale.
        /// </summary>
        /// <summary>How much of the layer shows, 0 to 1; the near grass goes as the view sinks under the ground.</summary>
        public float Opacity { get; set; } = 1.0f;

        /// <summary>For a bottom layer, its strip under the frame while the view is on the ground, scaled.</summary>
        public float Below { get; set; }

        /// <summary>For a top layer, how many pixels higher on the screen it is drawn, scaled.</summary>
        public float Lift { get; set; }

        /// <summary>What the layer's pixels are multiplied by as drawn; white leaves them as authored.</summary>
        public Color Tint { get; set; } = Color.White;

        /// <summary>How far something near rises on screen as the view sinks below the ground: its parallax at first, easing into the room its foot has under the frame, never past it.</summary>
        public static float Rise(float sunk, float rate, float room)
        {
            //--- Risen, it only sinks with its parallax; its foot goes further out of the frame.
            if (sunk <= 0.0f)
            {
                return rate * sunk;
            }

            return room > 0.0f ? room * (1.0f - (float)System.Math.Exp(-rate * sunk / room)) : 0.0f;
        }

        /// <summary>How much of something near still shows as the view sinks: all until its parallax would take it past its room, none once it would also have taken the part seen out.</summary>
        public static float SunkShown(float sunk, float rate, float room, float seen)
        {
            float t = MathHelper.Clamp(((rate * sunk) - System.Math.Max(0.0f, room)) / System.Math.Max(1.0f, seen), 0.0f, 1.0f);
            return 1.0f - (t * t * (3.0f - (2.0f * t)));
        }

        /// <summary>How much of this bottom layer shows with the view sunk that far below the ground.</summary>
        public float SunkShown(float cameraY)
        {
            return SunkShown(cameraY, ScrollRate, Below, SegmentHeight - Below);
        }

        /// <summary>Lays the tiles side by side from the one under the screen's left edge until the screen is covered, each at its own width, repeating; top gives a tile's y.</summary>
        protected void DrawRow(SpriteBatch spriteBatch, float cameraPosition, System.Func<Texture2D, float> top)
        {
            //--- Floored, so neighbours overlap by under a pixel rather than open a hairline.
            float period = 0.0f;
            for (int t = 0; t < Textures.Length; t++)
            {
                period += Step(t);
            }

            float into = (cameraPosition * ScrollRate) % period;
            if (into < 0.0f)
            {
                into += period;
            }

            int i = 0;
            while (into >= Step(i))
            {
                into -= Step(i);
                i = (i + 1) % Textures.Length;
            }

            for (float x = -into; x < Game2x4.ClientBounds.Width; i = (i + 1) % Textures.Length)
            {
                Draw(spriteBatch, Textures[i], new Vector2(x, top(Textures[i])));
                x += Step(i);
            }
        }

        private float Step(int i)
        {
            return System.Math.Max(1.0f, (float)System.Math.Floor(Textures[i].Width * Scale));
        }

        protected void Draw(SpriteBatch spriteBatch, Texture2D texture, Vector2 position)
        {
            spriteBatch.Draw(texture, position, null, Tint * Opacity, 0f,
                Vector2.Zero, Scale, SpriteEffects.None, 0f);
        }

        /*
         This method first calculates which of the background segments to draw,
         and then draws them offset by the previously calculated amount.
         It is assumed that two segments are enough to cover any screen.
         */

        public virtual void Draw(SpriteBatch spriteBatch, float cameraPosition, float cameraY = 0.0f)
        {
            /*
            // Assume each segment is the same width. ########################## CheckItOut
            int segmentWidth = Textures[0].Width;

            // Calculate which segments to draw and how much to offset them.
            float x = cameraPosition * ScrollRate;
            int leftSegment = (int)Math.Floor(x / segmentWidth);
            int rightSegment = leftSegment + 1;
            x = (x / segmentWidth - leftSegment) * -segmentWidth;

            spriteBatch.Draw(Textures[leftSegment % Textures.Length], new Vector2(x, 0.0f), Color.White);
            spriteBatch.Draw(Textures[rightSegment % Textures.Length], new Vector2(x + segmentWidth, 0.0f), Color.White);

            //spriteBatch.Draw(Textures[leftSegment % Textures.Length], new Rectangle((int)x, 0, segmentWidth, Game2x4.ClientBounds.Height), Color.White);
            //spriteBatch.Draw(Textures[rightSegment % Textures.Length], new Rectangle((int)x + segmentWidth, 0, segmentWidth, Game2x4.ClientBounds.Height), Color.White);
            */
        }

    }
}
