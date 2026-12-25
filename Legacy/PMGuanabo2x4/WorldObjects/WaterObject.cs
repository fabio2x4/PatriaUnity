using System;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Models;
using PMGuanabo2x4.Sprites;

namespace PMGuanabo2x4
{
    /// <summary>
    /// A body of water. Not a solid and not a hazard: a region that changes how anything inside it
    /// falls. Gravity is replaced by a push back toward the surface and everything is dragged, so a
    /// body sinks slowly, rises on its own, and settles floating with its head out.
    /// </summary>
    /// <remarks>
    /// It is drawn as flat shapes that move, never as shading that changes. A lighting pass would be
    /// the obvious way to make water look wet and is the wrong one here twice over: this style has no
    /// light source, and the silkscreen post pass snaps every pixel to one of five inks, so any
    /// highlight computed in a shader is quantised away on the very next line. Motion is the whole
    /// effect — a crest that travels, a band that travels at another rate, and marks that drift.
    /// </remarks>
    public partial class WaterObject : StillObject
    {
        private readonly Level level;

        private readonly int width;
        private int depth;

        /// <summary>How hard it pushes a submerged body back up, in pixels per second squared.</summary>
        private readonly float buoyancy;

        /// <summary>Fraction of speed kept per second while submerged.</summary>
        private readonly float drag;

        /// <summary>True when the volume's own lower edge stops what is in it.</summary>
        private readonly bool bed;

        /// <summary>How tall the swell is, crest to trough.</summary>
        private float swell;

        /// <summary>Pixels a second it drags what is in it. Signed, so a sea can be set against a crossing.</summary>
        private readonly float current;

        /// <summary>Seconds since the chapter began, which is all the animation is a function of.</summary>
        private float clock;

        /// <summary>Must beat gravity, or a body sinks instead of floating. It settles where the two balance.</summary>
        private const float DefaultBuoyancy = 8000.0f;

        /// <summary>Fraction kept per 1/60s, the same scale the ground and air use. Thicker than either.</summary>
        private const float DefaultDrag = 0.45f;

        private const float DefaultSwell = 7.0f;

        /// <summary>
        /// How wide each drawn column is. The surface is a run of flat steps rather than a curve,
        /// which is what a cut screen would give and what every other prop in the game is made of.
        /// </summary>
        private const int Step = 6;

        /// <summary>Drawn a little past the view either side, so a crest does not pop in at the edge.</summary>
        private const int Margin = 64;

        public WaterObject(Texture2D textureImage, WaterObjectModel model, UserControlledSprite player, Level level)
            : base(textureImage, new Vector2(model.Position.X, model.Position.Y), model.Scale > 0.0f ? model.Scale : 1.0f, player, Intent.Water)
        {
            this.level = level;
            this.width = Math.Max(1, model.Size.X);
            this.depth = Math.Max(1, model.Size.Y);
            this.buoyancy = model.Buoyancy > 0.0f ? model.Buoyancy : DefaultBuoyancy;
            this.drag = model.Drag > 0.0f ? model.Drag : DefaultDrag;
            this.bed = model.Bed;
            this.swell = model.Swell > 0.0f ? model.Swell : DefaultSwell;
            this.current = model.Current;
            this.Passable = true;
            this.Mire = model.Mire;
            this.Wade = model.Wade || model.Mire;
            this.DriftTo = model.DriftTo;
            this.DriftSpeed = model.DriftSpeed > 0.0f ? model.DriftSpeed : DefaultDriftSpeed;
            this.WadeKeep = model.Slows > 0.0f ? model.Slows : model.Mire ? DefaultMireKeep : DefaultWadeKeep;

            if (string.Equals(model.Look, "Clear", StringComparison.OrdinalIgnoreCase))
            {
                BuildClear(model);
            }
            else if (string.Equals(model.Look, "Plane", StringComparison.OrdinalIgnoreCase))
            {
                BuildPlane(model);
            }

            BuildRise(model);
            BuildDrain(model);
        }

        /// <summary>Authored, not measured from art: water is a region and its art is one small tile.</summary>
        public override Rectangle CollisionRectangle
        {
            get { return new Rectangle((int)position.X, (int)position.Y, width, depth); }
        }

        /// <summary>Where the still-water line is. Everything about floating is measured from this.</summary>
        public float SurfaceY { get { return position.Y; } }

        /// <summary>The drawn surface at this x, swell included: what a boat in a scene rides on.</summary>
        public float SurfaceAt(float x) { return position.Y + (Clear ? ClearCrest(x) : Crest(x)); }

        public float Buoyancy { get { return buoyancy; } }

        public bool HasBed { get { return bed; } }

        public float Drag { get { return drag; } }

        /// <summary>
        /// What the sea does to anything floating in it, whether or not it is being steered. It is the
        /// difference between a crossing and a swim: with a current set against him the shore has to
        /// be worked for, and the diary of the only crossing that matters here records exactly that —
        /// they lost the rudder and had trouble holding their direction.
        /// </summary>
        public float Current { get { return current; } }

        /// <summary>Never solid, and never a hazard. Water is a medium, not an obstacle.</summary>
        public override bool IsSolid { get { return false; } }

        public override bool HazardActive { get { return false; } }

        public override void Update(GameTime gameTime)
        {
            float elapsed = (float)gameTime.ElapsedGameTime.TotalSeconds;
            clock += elapsed;

            if (Clear)
            {
                UpdateClear(elapsed);
            }

            Rise(elapsed);
            Drain(elapsed);
        }

        /// <summary>
        /// How far under the surface a body's middle is, as a fraction of its own height: 0 at the
        /// surface and 1 when it is entirely under. What buoyancy is scaled by, so a body floats with
        /// part of itself out of the water rather than being shot into the air.
        /// </summary>
        public float Submersion(Rectangle body)
        {
            if (body.Height <= 0)
            {
                return 0.0f;
            }

            float under = body.Bottom - (Clear ? SurfaceAt(body.Center.X) : SurfaceY);

            return MathHelper.Clamp(under / body.Height, 0.0f, 1.0f);
        }

        /// <summary>
        /// Where a body in this water may not sink past, or null when the volume is open underneath.
        /// A pool authored with a bed needs no terrain under it at all; one without lets a heavy
        /// thing sink out of the bottom and fall on, which is the difference between a pool and a
        /// channel over a drop.
        /// </summary>
        public float? Floor
        {
            get { return bed ? (float?)(position.Y + depth) : null; }
        }

        /// <summary>True when any part of that body is in the water at all.</summary>
        public bool Holds(Rectangle body)
        {
            //--- Not there yet: the river risen in the night is a dry bed until its signal.
            return !Hidden && CollisionRectangle.Intersects(body);
        }

        /// <summary>
        /// The swell at this x, as whole pixels off the still line. Two waves of different lengths
        /// running at different speeds, so the surface never repeats on any span you can see, and
        /// rounded to whole pixels because a crest in this style is a step and not a slope.
        /// </summary>
        private float Crest(float x)
        {
            float a = (float)Math.Sin((x * 0.013f) - (clock * 1.5f));
            float b = (float)Math.Sin((x * 0.031f) + (clock * 2.3f));

            return (float)Math.Round((a * 0.65f + b * 0.35f) * swell);
        }

        public override void Draw(GameTime gameTime, SpriteBatch spriteBatch)
        {
            Texture2D flat = CommonTextures.EmptyTexture4Line;

            if (Plane)
            {
                DrawPlaneBehind(spriteBatch);
                return;
            }

            //--- Clear water is drawn by its own pass after the world, over what is behind it.
            if (flat == null || (Clear && Game2x4.Water != null))
            {
                return;
            }

            Rectangle box = CollisionRectangle;
            float rain = level != null ? level.RainNow : 0.0f;

            //--- Only what is on screen. A chapter that is one long sea would otherwise draw several
            //--- thousand columns a frame, nearly all of them off either side of the view.
            int from = box.Left;
            int to = box.Right;

            if (level != null)
            {
                Rectangle view = level.ViewWorld;
                from = Math.Max(from, view.Left - Margin);
                to = Math.Min(to, view.Right + Margin);
            }

            //--- Snapped to the step grid, or the columns would crawl sideways as the camera moves.
            from -= ((from % Step) + Step) % Step;

            for (int x = from; x < to; x += Step)
            {
                int w = Math.Min(Step, to - x);
                int crest = (int)Crest(x);
                int top = box.Top + crest;

                //--- The body, from this column's own crest down. Drawn per column rather than as one
                //--- rectangle, which is what lets the top edge undulate at all.
                spriteBatch.Draw(flat, new Rectangle(x, top, w, box.Bottom - top), null, Body,
                    0.0f, Vector2.Zero, SpriteEffects.None, DrawDepth + 0.003f);

                //--- The crest itself, at full strength. It is the one edge the player judges.
                spriteBatch.Draw(flat, new Rectangle(x, top, w, 3), null, Line,
                    0.0f, Vector2.Zero, SpriteEffects.None, DrawDepth + 0.001f);

                //--- Bands running at their own rates and their own depths. Depth in a flat print is
                //--- more flat shapes further down, never a gradient into the dark — and without the
                //--- lower ones the sea below the first band is one empty field of ink.
                Band(spriteBatch, flat, x, w, top, box.Bottom, 26, 5, 0.60f, 400.0f);
                Band(spriteBatch, flat, x, w, top, box.Bottom, 92, 4, 0.35f, 1300.0f);
                Band(spriteBatch, flat, x, w, top, box.Bottom, 176, 3, 0.22f, 2600.0f);

                //--- Flat marks drifting through the body, in the paper ink. Not caustics in any real
                //--- sense — there is no light here — but the same job: something for the eye to
                //--- measure the water moving against. Three lattices at odd spacings and odd speeds,
                //--- because two at round numbers line up into a grid and read as a pattern, not a sea.
                Glint(spriteBatch, flat, x, w, top, box.Bottom, 47.0f, 19.0f, 317.0f);
                Glint(spriteBatch, flat, x, w, top, box.Bottom, 96.0f, -13.0f, 223.0f);
                Glint(spriteBatch, flat, x, w, top, box.Bottom, 158.0f, 7.0f, 419.0f);

                //--- Rain landing, when the chapter has any.
                Splash(spriteBatch, flat, x, top, rain);
            }
        }

        /// <summary>One band of deeper ink, following the swell but slacker the further down it is.</summary>
        private void Band(SpriteBatch spriteBatch, Texture2D flat, int x, int w, int top, int bottom, int at, int thick, float follow, float offset)
        {
            int y = top + at + (int)(Crest((x * follow) + offset) * follow * 2.0f);

            if (y + thick >= bottom)
            {
                return;
            }

            spriteBatch.Draw(flat, new Rectangle(x, y, w, thick), null, Deep,
                0.0f, Vector2.Zero, SpriteEffects.None, DrawDepth + 0.002f);
        }

        /// <summary>One drifting mark, if this column happens to be where it currently is.</summary>
        private void Glint(SpriteBatch spriteBatch, Texture2D flat, int x, int w, int top, int bottom, float at, float speed, float spacing)
        {
            //--- A repeating lattice moved by the clock, so marks drift without any of them being stored.
            float travelled = x + (clock * speed);
            float phase = travelled - ((float)Math.Floor(travelled / spacing) * spacing);

            if (phase >= 18.0f)
            {
                return;
            }

            int y = top + (int)at + (int)Crest(x + at);

            if (y + 3 >= bottom)
            {
                return;
            }

            spriteBatch.Draw(flat, new Rectangle(x, y, w, 2), null, Glare,
                0.0f, Vector2.Zero, SpriteEffects.None, DrawDepth + 0.0015f);
        }

        /// <summary>A drop landing on this column, if one is: hashed from the column and a slot of time, so nothing is stored.</summary>
        private void Splash(SpriteBatch spriteBatch, Texture2D flat, int x, int top, float rain)
        {
            if (rain <= 0.0f)
            {
                return;
            }

            int column = (int)Math.Floor(x / (float)Step);
            float time = (clock / SplashSeconds) + (Hash(column, 7) * 3.0f);
            int slot = (int)Math.Floor(time);

            if (Hash(column, slot) >= rain * SplashChance)
            {
                return;
            }

            float age = time - slot;

            //--- Over in the first half of its slot, or every struck column would always be splashing.
            if (age >= 0.5f)
            {
                return;
            }

            age *= 2.0f;

            int rise = (int)Math.Round(Math.Sin(age * Math.PI) * 7.0);
            int spread = 1 + (int)(age * 5.0f);
            float depth = DrawDepth + 0.0005f;

            spriteBatch.Draw(flat, new Rectangle(x + 3 - spread - 1, top - rise - 2, 2, 2), null, Line, 0.0f, Vector2.Zero, SpriteEffects.None, depth);
            spriteBatch.Draw(flat, new Rectangle(x + 3 + spread - 1, top - rise - 3, 2, 3), null, Line, 0.0f, Vector2.Zero, SpriteEffects.None, depth);
            spriteBatch.Draw(flat, new Rectangle(x + 3 - spread * 2, top + 4, spread * 4, 2), null, Line, 0.0f, Vector2.Zero, SpriteEffects.None, depth);
        }

        /// <summary>A number in 0..1 that is always the same for the same two integers.</summary>
        private static float Hash(int a, int b)
        {
            unchecked
            {
                uint h = (uint)(a * 374761393 + b * 668265263);
                h = (h ^ (h >> 13)) * 1274126177;
                h ^= h >> 16;

                return (h & 0xFFFFFF) / 16777216.0f;
            }
        }

        /// <summary>How long one column waits between chances of being struck.</summary>
        private const float SplashSeconds = 0.32f;

        /// <summary>Fraction of columns struck per slot at full rain.</summary>
        private const float SplashChance = 0.22f;

        //--- The sea is a mass, not a tint. Laid thin it read as a green filter over whatever the
        //--- backdrop happened to be — trees showing through open water — which is exactly what a
        //--- printed ink does not do. Nearly opaque, and the backdrop behind it stops mattering.
        private static readonly Color Body = new Color(22, 112, 106, 255);

        /// <summary>The crest, in papel. A pale line on dark water is the whole read; turquesa on turquesa is nothing.</summary>
        private static readonly Color Line = new Color(239, 231, 214, 255);

        /// <summary>The band below it, darker, so the two are layers rather than a fade into black.</summary>
        private static readonly Color Deep = new Color(13, 74, 70, 255);

        /// <summary>papel again, thin: the light off a chop, without pretending there is a light.</summary>
        private static readonly Color Glare = new Color(239, 231, 214, 110);
    }
}
