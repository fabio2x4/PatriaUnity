using System;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Models;

namespace PMGuanabo2x4
{
    /// <summary>Scenery off the line he walks: behind it, sliding slower and paler; in front, sliding faster and going to the key ink. Never collides.</summary>
    public class DepthProp
    {
        private readonly Texture2D texture;
        private readonly Texture2D silhouette;
        private readonly Vector2 position;
        private readonly float scale;
        private readonly SpriteEffects flip;
        private readonly bool fadesOverPlayer;
        private readonly Color? hazeInk;
        private readonly float sway;
        private readonly BendModel bend;
        private readonly float spin;
        //--- How far up to its speed a wheel that waits for a signal is, 0 to 1, and whether the signal has come.
        private float spinShare = 1.0f;
        private readonly bool byWind = true;

        /// <summary>A wheel waiting for its signal (SpinsAfter): set when it has fired, and it comes up to speed.</summary>
        public bool SpinStarted { get; set; } = true;
        private float turned;
        private readonly Vector2 pivot;
        private readonly float swayPhase;
        private readonly float glow;
        private readonly float glowStrength;
        private readonly float[] blink;
        private readonly Vector2 glowAt;
        private float alpha = 1.0f;
        private float shown = 1.0f;
        private readonly Color tint;

        /// <summary>[from, to] in world x: drawn only over that stretch of the screen, as a layer's cut (L8's barn, cut at its east gable).</summary>
        public float[] Cut { get; private set; }

        /// <summary>A threshold's Id, as a still's: kept to its side of the sweeping line, and an inside one gone until he is in.</summary>
        public string Outside { get; private set; }
        public string Inside { get; private set; }

        /// <summary>Set each frame by the level from Outside/Inside, as a still's.</summary>
        public float[] SideCut { get; set; }
        public bool SideGone { get; set; }

        /// <summary>A column past both edges of the view; with a foot, rising from it.</summary>
        public bool Tall { get; private set; }

        /// <summary>The picture a tall column stands on, and its cut-out for the haze. Usually null.</summary>
        public Texture2D Foot { get; set; }
        public Texture2D FootSilhouette { get; set; }

        /// <summary>1 is the world; under 1 behind it, over 1 in front.</summary>
        public float Depth { get; private set; }

        /// <summary>How far toward the haze, for one behind.</summary>
        public float Fade { get; private set; }

        /// <summary>How far toward the key ink, for one in front.</summary>
        public float Darkness { get; private set; }

        public string Id { get; private set; }

        public bool InFront { get { return Depth > 1.0f; } }

        /// <summary>A lamp: it gives a light.</summary>
        public bool Lit { get { return glow > 0.0f; } }

        /// <summary>In front and standing on its foot with the foot under the frame: as the view sinks it rises only as far as that room lets it.</summary>
        private bool Grounded { get { return InFront && !Tall && pivot.Y >= texture.Height * 0.5f && Room >= 0.0f; } }

        /// <summary>How far its foot is under the frame while the view is on the ground.</summary>
        private float Room { get { return position.Y + (texture.Height * scale) - ViewHeight; } }

        /// <summary>The ground a tread is laid over, by Id, when that art reaches above the line; null otherwise.</summary>
        public string Over { get; private set; }

        /// <summary>Just in front of that ground, set once the level has given its solids their depths; -1 until then.</summary>
        public float OverDepth = -1.0f;

        /// <summary>The picture, where it is authored and its scale: for the level's seams (Level.Seams.cs).</summary>
        public Texture2D Picture { get { return texture; } }
        public Vector2 Position { get { return position; } }
        public float Scale { get { return scale; } }
        public bool Flipped { get { return flip == SpriteEffects.FlipHorizontally; } }
        public float Shown { get { return shown; } }

        /// <summary>Drawn exactly where it is authored, unturned, unflipped and uncut: a piece of ground a seam can be laid over.</summary>
        public bool Fixed { get { return Depth == 1.0f && !Tall && sway == 0.0f && spin == 0.0f && flip == SpriteEffects.None && Cut == null; } }

        /// <summary>Its own depth in the world batch, given once by the level's DepthLedger; unused in front.</summary>
        public float DrawAt = BehindFarthest;

        private const float BehindFarthest = 0.195f;

        /// <summary>Width of the view, set by the level; the camera X that centres a prop depends on it.</summary>
        public static float ViewWidth = 1366.0f;
        public static float ViewHeight = 768.0f;

        /// <summary>The world the frame shows top to bottom, set by the level each frame.</summary>
        public static float ViewTop, ViewBottom = 768.0f;

        //--- How far past the frame's edge the cut end of one in front is kept: a stem's foot turns a little in the wind.
        private const float Margin = 14.0f;

        //--- Where its ink starts and ends in its picture, at its scale; for one in front only.
        private readonly float inkTop, inkFoot;
        private static readonly System.Collections.Generic.Dictionary<Texture2D, Point> inks = new System.Collections.Generic.Dictionary<Texture2D, Point>();

        /// <summary>The wind's strength as a share of a lull's, and the time, both set by the level each frame: every frond moves to the same gusts.</summary>
        public static float Wind = 1.0f;
        public static float Clock;

        private static readonly Color Negro = new Color(20, 17, 14);

        /// <summary>The least an occluder lets through of what is behind it while he is there.</summary>
        private const float SeenThrough = 0.35f;

        public DepthProp(Texture2D texture, Texture2D silhouette, StillObjectModel model, Color? hazeInk = null, Color? tint = null)
        {
            this.hazeInk = hazeInk;
            this.tint = tint ?? Color.White;
            this.Cut = model.Cut;
            this.Outside = model.Outside;
            this.Inside = model.Inside;
            this.Tall = model.Tall;
            this.sway = MathHelper.ToRadians(model.Sway);
            this.spin = MathHelper.ToRadians(model.Spin);
            //--- A plant bends in the wind; a column, a tread or one already turning does not.
            this.bend = model.Tall || model.Tread || model.Sway != 0.0f || model.Spin != 0.0f ? null : Breeze.Of(model);
            this.byWind = string.IsNullOrWhiteSpace(model.SpinsAfter);
            if (!byWind)
            {
                SpinStarted = false;
                spinShare = 0.0f;
            }
            Vector2 middle = new Vector2(texture.Width * 0.5f, spin != 0.0f ? texture.Height * 0.5f : texture.Height);
            this.pivot = model.SwayPivot.HasValue ? new Vector2(model.SwayPivot.Value.X, model.SwayPivot.Value.Y) : middle;
            this.turned = model.Position.X * 0.37f;
            this.swayPhase = model.Position.X * 0.013f;
            this.glow = model.Glow;
            this.glowStrength = model.GlowStrength;
            this.blink = model.Blink != null && model.Blink.Length >= 2 ? model.Blink : null;
            this.glowAt = model.GlowAt.HasValue ? new Vector2(model.GlowAt.Value.X, model.GlowAt.Value.Y) : new Vector2(texture.Width * 0.5f, texture.Height * 0.5f);
            this.texture = texture;
            this.silhouette = silhouette;
            this.position = new Vector2(model.Position.X, model.Position.Y);
            this.scale = model.Scale > 0.0f ? model.Scale : 1.0f;
            this.flip = model.FlipX ? SpriteEffects.FlipHorizontally : SpriteEffects.None;
            this.fadesOverPlayer = model.FadesOverPlayer;
            this.Depth = model.Tread || model.Depth <= 0.0f ? 1.0f : model.Depth;
            this.Over = model.Tread ? model.Over : null;
            this.Id = model.Id;

            if (InFront && !Tall)
            {
                Point ink = InkOf(texture);
                inkTop = ink.X * scale;
                inkFoot = ink.Y * scale;
            }

            //--- The further back the paler, the further forward the darker, unless the file says how much.
            this.Fade = MathHelper.Clamp(model.Fade ?? (1.0f - Depth) * 1.2f, 0.0f, 0.85f);
            this.Darkness = MathHelper.Clamp(model.Darkness ?? (Depth - 1.0f) * 2.5f, 0.0f, 1.0f);
        }

        /// <summary>For one standing on a ground in 3D (Level.Square.cs), how far it is drawn from its place this frame instead of by its Depth; or null.</summary>
        public float? Slide { get; set; }

        /// <summary>Where it is drawn, in world pixels: exactly where it was authored while the view is centred on it, sliding by the difference in depth as the view moves off.</summary>
        public Rectangle Apparent(Vector2 camera)
        {
            Vector2 centred = new Vector2(position.X + (texture.Width * scale * 0.5f) - (ViewWidth * 0.5f), 0.0f);
            Vector2 at = position + ((camera - centred) * (1.0f - Depth));

            if (Slide.HasValue)
            {
                at.X = position.X + Slide.Value;
            }

            if (Grounded)
            {
                at.Y = position.Y + camera.Y - Layer.Rise(camera.Y, Depth, Room);
            }

            if (InFront && !Tall)
            {
                at.Y += Pull(at.Y);
            }

            return new Rectangle((int)Math.Round(at.X), (int)Math.Round(at.Y), (int)(texture.Width * scale), (int)(texture.Height * scale));
        }

        /// <summary>How far one in front is moved to stay cut by the frame's edge, whatever the view's height or zoom: its foot under it, or a hung one's top over it.</summary>
        private float Pull(float y)
        {
            return Hung ? Math.Min(0.0f, ViewTop - Margin - inkTop - y) : Math.Max(0.0f, ViewBottom + Margin - inkFoot - y);
        }

        /// <summary>Hangs from over the view rather than standing under it.</summary>
        public bool Hung { get { return pivot.Y < texture.Height * 0.5f; } }

        /// <summary>How much of it shows after being pulled: all until its whole height, then none, so a far drop never drags it along.</summary>
        private float PulledShown(Vector2 camera)
        {
            float free = position.Y + (camera.Y * (1.0f - Depth));
            float t = MathHelper.Clamp(((Math.Abs(Pull(free)) / Math.Max(1.0f, inkFoot - inkTop)) - 1.0f) / 0.25f, 0.0f, 1.0f);
            return 1.0f - (t * t * (3.0f - (2.0f * t)));
        }

        /// <summary>The first and last rows of a picture with ink in them, read once a picture.</summary>
        private static Point InkOf(Texture2D picture)
        {
            if (inks.TryGetValue(picture, out Point span))
            {
                return span;
            }

            Color[] pixels = new Color[picture.Width * picture.Height];
            picture.GetData(pixels);
            int first = Array.FindIndex(pixels, p => p.A > 60);
            int last = Array.FindLastIndex(pixels, p => p.A > 60);
            span = first < 0 ? new Point(0, picture.Height) : new Point(first / picture.Width, (last / picture.Width) + 1);
            inks[picture] = span;
            return span;
        }

        /// <summary>Where a tall one's column starts and ends: past what is seen, however far the view draws back.</summary>
        private static float ColumnTop(Vector2 camera) { return Math.Min(camera.Y, ViewTop) - 64.0f; }

        private static float ColumnBottom(Vector2 camera) { return Math.Max(camera.Y + ViewHeight, ViewBottom) + 64.0f; }

        /// <summary>What it covers on screen: the picture, or for a tall one its whole column down to its foot.</summary>
        public Rectangle Bounds(Vector2 camera)
        {
            Rectangle at = Apparent(camera);

            if (!Tall)
            {
                return at;
            }

            int top = (int)ColumnTop(camera);
            int bottom = Foot != null ? at.Y + (int)(Foot.Height * scale) : (int)ColumnBottom(camera);
            return new Rectangle(at.X, top, Math.Max(at.Width, Foot != null ? (int)(Foot.Width * scale) : 0), Math.Max(0, bottom - top));
        }

        /// <summary>A lamp's light this frame, where it is drawn: false for a prop that gives none. An oil flame, so it wavers a little.</summary>
        public bool Light(Vector2 camera, out Vector2 at, out float radius, out float strength)
        {
            Rectangle where = Apparent(camera);
            float x = flip == SpriteEffects.FlipHorizontally ? texture.Width - glowAt.X : glowAt.X;
            at = new Vector2(where.X + (x * scale), where.Y + (glowAt.Y * scale));
            radius = glow * scale;
            strength = glowStrength * (0.92f + (0.05f * (float)Math.Sin((Clock * 7.0f) + swayPhase)) + (0.03f * (float)Math.Sin((Clock * 17.0f) + (swayPhase * 3.0f))));
            strength *= Shutter();
            return glow > 0.0f;
        }

        /// <summary>How open a signalling lamp's shutter is now, 0 to 1, through its Blink pattern; 1 for a lamp that burns steadily.</summary>
        private float Shutter()
        {
            if (blink == null)
            {
                return 1.0f;
            }

            float period = 0.0f;
            foreach (float b in blink)
            {
                period += Math.Max(0.05f, b);
            }

            float t = (Clock + swayPhase) % period;
            for (int i = 0; i < blink.Length; i++)
            {
                float b = Math.Max(0.05f, blink[i]);
                if (t < b)
                {
                    //--- The shutter takes a moment to open and to close.
                    return i % 2 == 0 ? MathHelper.Clamp(Math.Min(t, b - t) / 0.06f, 0.0f, 1.0f) : 0.0f;
                }

                t -= b;
            }

            return 0.0f;
        }

        /// <summary>The near lip drawn over his feet at the same place and scale, for a tread. Usually null.</summary>
        public Texture2D Front { get; set; }

        public void DrawFront(SpriteBatch spriteBatch, Vector2 camera)
        {
            Rectangle at = Apparent(camera);
            spriteBatch.Draw(Front, new Vector2(at.X, at.Y), null, Color.White, 0.0f, Vector2.Zero, scale, flip, 0.0f);
        }

        /// <summary>Thins an occluder authored to, while it covers him.</summary>
        public void Update(float elapsed, Vector2 camera, Rectangle player)
        {
            float target = InFront && fadesOverPlayer && Bounds(camera).Intersects(player) ? SeenThrough : 1.0f;
            alpha = MathHelper.Lerp(alpha, target, Math.Min(1.0f, elapsed * 6.0f));
            spinShare = MathHelper.Clamp(spinShare + ((SpinStarted ? 1.0f : -1.0f) * elapsed / 3.0f), 0.0f, 1.0f);
            float push = byWind ? MathHelper.Clamp(Wind, 0.3f, 1.8f) : spinShare * spinShare * (3.0f - (2.0f * spinShare));
            turned = (turned + (spin * push * elapsed)) % MathHelper.TwoPi;
            shown = Grounded ? Layer.SunkShown(camera.Y, Depth, Room, ViewHeight - position.Y) : InFront && !Tall ? PulledShown(camera) : 1.0f;
        }

        public void Draw(SpriteBatch spriteBatch, Vector2 camera, float drawDepth, Color haze, float hazeStrength)
        {
            if (SideGone)
            {
                return;
            }

            Rectangle at = Apparent(camera);
            Color ink = InFront ? Color.Lerp(Color.White, Negro, Darkness) : Color.White;
            ink = new Color(ink.ToVector4() * tint.ToVector4());
            float[] cut = Layer.Clipped(Cut, SideCut);

            //--- Wholly off its cut, nothing; a turned one is drawn whole while any of it is over the cut.
            if (cut != null && cut.Length >= 2 && (at.Right <= cut[0] || at.Left >= cut[1]))
            {
                return;
            }
            //--- One in front is washed only when the file gives it a Fade: the near layer drawn pale (L13), by the haze's colour.
            float wash = InFront ? (silhouette != null ? Fade : 0.0f) : Fade * hazeStrength;
            Color washInk = (hazeInk ?? haze) * (wash * alpha);

            if (!Tall)
            {
                if (sway != 0.0f || spin != 0.0f)
                {
                    DrawSwaying(spriteBatch, new Vector2(at.X, at.Y), ink, washInk, drawDepth);
                    return;
                }

                if (bend != null && cut == null)
                {
                    Breeze.Draw(spriteBatch, texture, new Vector2(at.X, at.Y), scale, ink * (alpha * shown), flip, drawDepth, bend, Breeze.Seed(position), silhouette, washInk);
                    return;
                }

                DrawOne(spriteBatch, texture, silhouette, new Vector2(at.X, at.Y), ink, washInk, drawDepth, cut);
                return;
            }

            //--- Repeated from the foot up, or with its phase on the authored place, past both edges of the view.
            int step = Math.Max(1, (int)Math.Round(texture.Height * scale));
            float top = ColumnTop(camera);
            float y = at.Y - ((float)Math.Ceiling((at.Y - top) / step) * step);
            float bottom = Foot != null ? at.Y - step : ColumnBottom(camera);

            for (; y <= bottom; y += step)
            {
                DrawOne(spriteBatch, texture, silhouette, new Vector2(at.X, y), ink, washInk, drawDepth, cut);
            }

            if (Foot != null)
            {
                DrawOne(spriteBatch, Foot, FootSilhouette, new Vector2(at.X, at.Y), ink, washInk, drawDepth, cut);
            }
        }

        /// <summary>Turned about its pivot by two slow swings and the gust, so neighbours never move in step.</summary>
        private void DrawSwaying(SpriteBatch spriteBatch, Vector2 where, Color ink, Color washInk, float drawDepth)
        {
            float swing = (0.65f * (float)Math.Sin((Clock * 1.3f) + swayPhase)) + (0.35f * (float)Math.Sin((Clock * 2.9f) + (swayPhase * 2.0f)));
            float turn = (sway * swing * MathHelper.Clamp(Wind, 0.3f, 1.8f)) + (spin != 0.0f ? turned : 0.0f);
            Vector2 origin = flip == SpriteEffects.FlipHorizontally ? new Vector2(texture.Width - pivot.X, pivot.Y) : pivot;
            Vector2 at = where + (origin * scale);

            spriteBatch.Draw(texture, at, null, ink * (alpha * shown), turn, origin, scale, flip, drawDepth);

            if (washInk.A > 0 && silhouette != null)
            {
                spriteBatch.Draw(silhouette, at, null, washInk, turn, origin, scale, flip, Math.Max(0.0f, drawDepth - Depths.Part));
            }
        }

        private void DrawOne(SpriteBatch spriteBatch, Texture2D picture, Texture2D cut, Vector2 where, Color ink, Color washInk, float drawDepth, float[] span = null)
        {
            Rectangle? source = null;

            //--- Only the columns over the cut, in world x, mirrored back into the picture when it is flipped.
            if (span != null && span.Length >= 2)
            {
                int left = (int)MathHelper.Clamp((float)Math.Round((span[0] - where.X) / scale), 0.0f, picture.Width);
                int right = (int)MathHelper.Clamp((float)Math.Round((span[1] - where.X) / scale), 0.0f, picture.Width);
                if (right <= left)
                {
                    return;
                }

                int from = flip == SpriteEffects.FlipHorizontally ? picture.Width - right : left;
                source = new Rectangle(from, 0, right - left, picture.Height);
                where.X += left * scale;
            }

            spriteBatch.Draw(picture, where, source, ink * (alpha * shown), 0.0f, Vector2.Zero, scale, flip, drawDepth);

            //--- Paleness is laid on as the haze in its own shape: a tint only ever darkens.
            if (washInk.A > 0 && cut != null)
            {
                spriteBatch.Draw(cut, where, source, washInk, 0.0f, Vector2.Zero, scale, flip, Math.Max(0.0f, drawDepth - Depths.Part));
            }
        }
    }
}
