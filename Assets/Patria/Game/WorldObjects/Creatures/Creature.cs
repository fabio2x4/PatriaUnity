using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Models;
using PMGuanabo2x4.Sprites;

namespace PMGuanabo2x4.Creatures
{
    /// <summary>What a kick did to a creature.</summary>
    public enum KickResult { Missed, Glanced, Hurt }

    /// <summary>Something alive in the chapter that reads the player and answers him: a body to draw, a mind to run, and a way to be hurt.</summary>
    public abstract class Creature
    {
        protected readonly Level level;
        protected readonly CreatureModel model;

        protected Creature(Level level, CreatureModel model)
        {
            this.level = level;
            this.model = model;
            Root = new Vector2(model.Position.X, model.Position.Y);
            Serial = level.CreatureCount;
        }

        /// <summary>Its place among the chapter's creatures, for a depth of its own.</summary>
        protected readonly int Serial;

        /// <summary>What it stands forward of others of its kind drawn at the same layer: a Tie for each before it, less than its own parts are apart.</summary>
        protected float Own { get { return Serial % 64 * Depths.Tie; } }

        public string Id { get { return model.Id ?? model.Species; } }

        /// <summary>The ground under its middle.</summary>
        public Vector2 Root;

        /// <summary>False once it has left the chapter; it is then neither drawn nor hit.</summary>
        public abstract bool Present { get; }

        /// <summary>Where a kick lands on it.</summary>
        public abstract Rectangle Body { get; }

        /// <summary>The span it draws over, for culling.</summary>
        public abstract Rectangle Bounds { get; }

        /// <summary>True if a kick's reach touches anything of it that can be kicked.</summary>
        public virtual bool Reached(Rectangle reach) { return Body.Intersects(reach); }

        public abstract void Update(float elapsed, UserControlledSprite player);

        public abstract void Draw(SpriteBatch batch);

        /// <summary>On a square in 3D: each of its figures drawn alone (Level.BeginCaster), for the shadow the light throws of it. Most cast none.</summary>
        public virtual void DrawCasts(SpriteBatch batch) { }

        /// <summary>What of it stands on the near side of his line, drawn after the ground's near lip and over him.</summary>
        public virtual void DrawFront(SpriteBatch batch) { }

        /// <summary>The side of a threshold's sweeping line it keeps to while the line sweeps, else null.</summary>
        public virtual float[] Across() { return null; }

        /// <summary>What of it straddles that line, behind his line or in front, drawn by the level clipped to its side.</summary>
        public virtual void DrawAcross(SpriteBatch batch, bool front) { }

        /// <summary>Asks the frame's ledgers for a depth band for each thing it draws that moves in depth: behind his line, and in front.</summary>
        public virtual void Seat(FrameLedger world, FrameLedger front) { }

        /// <summary>A kick from the given side reached its body.</summary>
        public abstract KickResult Kicked(int fromSide);

        /// <summary>True when a blow of the machete over that reach would land on it; most things never ask for one.</summary>
        public virtual bool WantsMachete(Rectangle reach) { return false; }

        /// <summary>True while it stands to be cut, wherever he is: a button prompt marks it from a few steps off.</summary>
        public virtual bool OffersMachete { get { return false; } }

        /// <summary>A blow of the machete from the given side landed on it.</summary>
        public virtual void Chopped(int fromSide) { }

        /// <summary>A punch from the given side reached its body; to most things the same as a kick.</summary>
        public virtual KickResult Punched(int fromSide) { return Kicked(fromSide); }

        protected void Publish(string signal)
        {
            if (!string.IsNullOrWhiteSpace(signal))
            {
                level.Events.Publish(signal);
            }
        }

        /// <summary>Another creature near it has taken fright at him, from that x.</summary>
        public virtual void Alarm(float fromX) { }

        /// <summary>How far off it hears a stone's knock, past the noise's own carry; zero for the carry alone.</summary>
        public virtual float Hearing { get { return 0.0f; } }

        /// <summary>A stone knocked down at that point, near enough to be heard.</summary>
        public virtual void Hear(Vector2 at) { }

        /// <summary>A thrown stone met its body; true if it stops the stone, false to let it fly on.</summary>
        public virtual bool Struck(Vector2 at) { return false; }

        /// <summary>True if wasps loosed near it would go for it, and it would run from them.</summary>
        public virtual bool Stingable { get { return false; } }

        /// <summary>Wasps from a fallen nest at that x found it: it runs.</summary>
        public virtual void Stung(float fromX) { }

        /// <summary>Its model's Tint as a colour, white when it has none.</summary>
        protected Color Ink
        {
            get
            {
                string hex = model.Tint;
                if (string.IsNullOrWhiteSpace(hex) || hex.TrimStart('#').Length != 6)
                {
                    return Color.White;
                }

                int v = System.Convert.ToInt32(hex.TrimStart('#'), 16);
                return new Color((v >> 16) & 255, (v >> 8) & 255, v & 255);
            }
        }

        protected void Trace(string text)
        {
            if (Game2x4.Trace != null)
            {
                Game2x4.Trace.WriteLine("    " + Id + " " + text);
            }
        }

        protected Texture2D Load(string name)
        {
            return level.Content.Load<Texture2D>(@"Images\" + name);
        }

        protected float Scale { get { return model.Scale > 0.0f ? model.Scale : 1.0f; } }

        //--- Rig helpers. A creature is seen from the front: its right side is drawn, its left is the right mirrored.

        protected static Vector2 Turn(Vector2 v, float radians)
        {
            float c = (float)System.Math.Cos(radians), s = (float)System.Math.Sin(radians);
            return new Vector2((v.X * c) - (v.Y * s), (v.X * s) + (v.Y * c));
        }

        /// <summary>An offset worked out for the right side, mirrored for the left.</summary>
        protected static Vector2 Mirror(Vector2 v, int side)
        {
            return side > 0 ? v : new Vector2(-v.X, v.Y);
        }

        /// <summary>A right-side angle as the world angle of its mirror on the left.</summary>
        protected static float Outward(float radians, int side)
        {
            return side > 0 ? radians : MathHelper.Pi - radians;
        }

        /// <summary>Draws a part pointing along a world angle. A left part is the picture flipped, so it reads as the right one's mirror.</summary>
        protected void Part(SpriteBatch batch, Texture2D texture, Vector2 at, Vector2 origin, float worldAngle, int side, float depth, Color ink, float scale = 0.0f)
        {
            float s = scale > 0.0f ? scale : Scale;

            if (side > 0)
            {
                batch.Draw(texture, at, null, ink, worldAngle, origin, s, SpriteEffects.None, depth);
            }
            else
            {
                batch.Draw(texture, at, null, ink, worldAngle - MathHelper.Pi, new Vector2(texture.Width - origin.X, origin.Y), s, SpriteEffects.FlipHorizontally, depth);
            }
        }

        protected static float Angle(Vector2 from, Vector2 to)
        {
            return (float)System.Math.Atan2(to.Y - from.Y, to.X - from.X);
        }

        protected static float Ease(float from, float to, float rate, float elapsed)
        {
            return from + ((to - from) * System.Math.Min(1.0f, rate * elapsed));
        }

        protected static float Smooth(float t)
        {
            return t * t * (3.0f - (2.0f * t));
        }
    }
}
