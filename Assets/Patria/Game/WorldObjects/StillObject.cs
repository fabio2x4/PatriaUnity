using System;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Models;
using PMGuanabo2x4.Services;
using PMGuanabo2x4.Services.Events;
using PMGuanabo2x4.Services.Physics;
using PMGuanabo2x4.WorldObjects;
using PMGuanabo2x4.Sprites;

namespace PMGuanabo2x4
{
    //--- SOLID OBJECT
    public partial class StillObject : IDisposable
    {
        protected Texture2D textureImage;
        private int collisionOffset;
        protected float scale;
        protected Vector2 position;
        public bool ActiveInScreen;
        protected UserControlledSprite Player;
        protected bool SpriteIsAbove;
        public bool Broken;
        public Intent Intent;
        protected float rotation = 0;

        public StillObject(Texture2D textureImage, Vector2 position, float scale, UserControlledSprite player, Intent intent = Intent.Still)
        {
            this.Player = player;
            this.textureImage = textureImage;
            this.position = position;
            this.collisionOffset = 2;//--- 1
            this.scale = scale;
            this.Broken = false;
            this.Intent = intent;
        }

        public Vector2 Position
        {
            get { return position; }
            set { position = value; }
        }

        /// <summary>The scale its picture is drawn at.</summary>
        public float DrawScale { get { return scale; } }

        public Texture2D Texture
        {
            get { return textureImage; }
        }

        /// <summary>Where its whole picture lies in the world, whatever part of it is solid.</summary>
        public Rectangle PictureRectangle
        {
            get { return textureImage == null ? CollisionRectangle : new Rectangle((int)position.X, (int)position.Y, (int)(textureImage.Width * scale), (int)(textureImage.Height * scale)); }
        }

        /// <summary>The solid part of the picture in its own pixels, when it is not the whole picture less the offset.</summary>
        protected Rectangle? box;

        /// <summary>Its sides are its drawing's: the file's Box [x, y, w, h] in picture pixels, else measured from the alpha, 2px in as the whole picture always was.</summary>
        public void FitBox(int[] authored)
        {
            if (authored != null && authored.Length == 4)
            {
                box = new Rectangle(authored[0], authored[1], authored[2], authored[3]);
                return;
            }

            Rectangle drawn = Services.OpaqueBox.Of(textureImage);
            drawn.Inflate(-collisionOffset, -collisionOffset);
            box = drawn;
        }

        public int Width { get { return textureImage.Width; } }
        public int Height { get { return textureImage.Height; } }

        public virtual Rectangle CollisionRectangle
        {
            get
            {
                if (toppleWay != null && !Toppling)
                {
                    return toppledBox;
                }

                if (box.HasValue)
                {
                    Rectangle b = box.Value;
                    return new Rectangle((int)(position.X + (b.X * scale)), (int)(position.Y + (b.Y * scale)) + squashPixels,
                        (int)(b.Width * scale), (int)(b.Height * scale) - squashPixels);
                }

                return new Rectangle((int)(position.X + (collisionOffset * scale)),
                    (int)(position.Y + (collisionOffset * scale)) + squashPixels,
                    (int)((textureImage.Width - (collisionOffset * 2)) * scale),
                    (int)((textureImage.Height - (collisionOffset * 2)) * scale) - squashPixels);
            }
        }

        public void SetPosition(Vector2 playerDirection)
        {
            position.X += (int)playerDirection.X;
        }

        /// <summary>False while the object should be passed through, so callers need not know why.</summary>
        public virtual bool IsSolid { get { return !Passable && !Broken && !Hidden && !Toppling && !Rolling && !Arriving; } }

        /// <summary>False for a top his hands never take as a ledge, a plant full of thorns.</summary>
        public virtual bool HandsTake { get { return true; } }

        /// <summary>True for something drawn in the world that bodies walk straight through, like an arc of current.</summary>
        public bool Passable { get; set; }

        /// <summary>Whole pixels this solid moved last frame, so whatever rests on it can follow. Zero for anything that does not move.</summary>
        public Vector2 Displacement { get; protected set; }

        /// <summary>True when a body placed here would be embedded in this solid.</summary>
        public bool Blocks(Rectangle body)
        {
            if (!IsSolid || OneWay || !CollisionRectangle.Intersects(body))
            {
                return false;
            }

            //--- On a surfaced object the rectangle is only a broadphase gate; what is solid is the line under the feet.
            ISurfaced surfaced = this as ISurfaced;

            if (surfaced == null)
            {
                return true;
            }

            for (int i = 0; i < surfaced.Surfaces.Count; i++)
            {
                if (CutsThrough(surfaced.Surfaces[i], body, body.Left)
                    || CutsThrough(surfaced.Surfaces[i], body, body.Center.X)
                    || CutsThrough(surfaced.Surfaces[i], body, body.Right))
                {
                    return true;
                }
            }

            return false;
        }

        /// <summary>True when the surface passes through the body at this x rather than under or over it.</summary>
        private static bool CutsThrough(Surface surface, Rectangle body, int x)
        {
            return SurfaceSolver.TryGetSurfaceY(surface, x, out float y, out _, body.Top)
                && y > body.Top
                && y < body.Bottom;
        }

        /// <summary>Sort depth for the back-to-front batch, assigned per object by the level. Smaller is nearer.</summary>
        public float DrawDepth { get; set; } = 0.1f;

        /// <summary>Name from the level file, so something else in it can refer to this object. Usually null.</summary>
        public string Id { get; set; }

        /// <summary>Where this solid sits in the level file order, so a checkpoint can name it without an authored Id.</summary>
        public int ModelIndex { get; set; } = -1;

        /// <summary>Damage this does to the player on contact. Zero, the default, is harmless.</summary>
        public int Hurts { get; set; }

        /// <summary>
        /// False while a hazard is inert. Something that never moves is dangerous wherever it is — a bed
        /// of spikes does not need to be doing anything — but a thing that moves is only dangerous while
        /// it does: a block is lethal falling and a box once it lands, and a rock you can push is not a
        /// trap. Anything that moves says so by overriding this.
        /// </summary>
        public virtual bool HazardActive { get { return true; } }

        //--- The switch and the rhythm behind Hurts. A trap that can be turned off for good and one
        //--- that turns itself off and on again are the same capability at two speeds, so they are
        //--- one piece of state: armed says whether it works at all, the pulse says whether it is
        //--- working this instant. Disarming stops the pulse rather than pausing it.
        private bool armed = true;
        private bool pulses;
        private float onSeconds;
        private float offSeconds;
        private float cycleClock;

        /// <summary>True while the badness is switched on: what a hazard hurts with and a trap closes with.</summary>
        public bool IsArmed { get { return armed; } }

        /// <summary>Set when the level authors a trap on this object. Null for everything else.</summary>
        public BearTrap Trap { get; set; }

        /// <summary>Swaps which art is drawn, for an object with more than one state to show.</summary>
        public void ShowTexture(Texture2D art)
        {
            if (art != null)
            {
                this.textureImage = art;
            }
        }

        /// <summary>False only between the pulses of something that pulses, which is what makes an arc read as one.</summary>
        public bool Live { get { return !pulses || (armed && cycleClock < onSeconds); } }

        /// <summary>
        /// True when this can hurt the player right now: authored to hurt, armed, live in its pulse,
        /// and doing whatever its own kind requires — a platform must be moving, a crate must be falling.
        /// </summary>
        public bool CanHurt { get { return Hurts > 0 && armed && Live && HazardActive && !Hidden; } }

        /// <summary>
        /// False while a pulsed hazard is between pulses. An arc that is off has to look off, or the
        /// player has no way to read the timing; a trap that has merely been disarmed is still lying
        /// there, so disarming hides a pulsed hazard and leaves a plain one exactly where it was.
        /// </summary>
        public bool Visible { get { return (!pulses || Live) && !Hidden; } }

        /// <summary>Damage it absorbs before it is destroyed. Zero, the default, cannot be broken at all.</summary>
        public int Toughness { get; set; }

        /// <summary>Signal published where it breaks. The level decides what that sounds and looks like.</summary>
        public string BreakSignal { get; set; }

        /// <summary>What it goes to when it breaks.</summary>
        public BreakStyle BreaksInto { get; set; }

        private int damageTaken;

        /// <summary>Its own cracked picture, shown from the first blow it survives; without one the crack plates are laid over it.</summary>
        public Texture2D Cracked { get; set; }

        /// <summary>How far its picture is turned, in radians.</summary>
        public float Rotation { get { return rotation; } }

        /// <summary>The middle of its picture in the world, where a round body turns about.</summary>
        public Vector2 PictureMiddle { get { return position + (new Vector2(textureImage.Width, textureImage.Height) * scale * 0.5f); } }

        /// <summary>True for something a shot can destroy.</summary>
        public bool IsBreakable { get { return Toughness > 0; } }

        /// <summary>Whole again, as if never hit: a machine's ball made anew.</summary>
        public void Mend()
        {
            Broken = false;
            damageTaken = 0;
        }

        /// <summary>Takes a hit. True only for the one that finished it, so the break is announced once.</summary>
        public bool TakeDamage(int amount)
        {
            if (!IsBreakable || Broken || amount <= 0)
            {
                return false;
            }

            damageTaken += amount;

            if (damageTaken < Toughness)
            {
                Jolt();
                return false;
            }

            Broken = true;
            return true;
        }

        /// <summary>
        /// Wires the hazard switch this object was authored with. Not done in the constructor because
        /// every kind of world object has its own, and they all pass through Level.AddWorldObject.
        /// </summary>
        public void ConfigureHazard(SpriteModelBase model, EventBus bus)
        {
            this.armed = !model.StartsDisarmed;
            this.onSeconds = model.OnSeconds;
            this.offSeconds = model.OffSeconds;
            this.pulses = model.OnSeconds > 0.0f && model.OffSeconds > 0.0f;
            this.cycleClock = pulses ? model.PhaseSeconds % (onSeconds + offSeconds) : 0.0f;

            if (bus != null)
            {
                //--- Made safe before the last checkpoint, it stays safe on a rebuild, unless it was armed again.
                if (bus.HasFired(model.DisarmsOn) && !bus.HasFired(model.ArmsOn))
                {
                    this.armed = false;
                }

                bus.Subscribe(model.ArmsOn, () => SetArmed(true));
                bus.Subscribe(model.DisarmsOn, () => SetArmed(false));
            }
        }

        /// <summary>Arms or disarms it, saying so once under --trace rather than once a frame.</summary>
        private void SetArmed(bool value)
        {
            if (armed == value)
            {
                return;
            }

            armed = value;

            if (Game2x4.Trace != null)
            {
                Game2x4.Trace.WriteLine("    hazard " + (Id ?? Intent.ToString()) + (value ? " armed" : " disarmed"));
            }
        }

        /// <summary>
        /// Advances whatever a capability needs advancing: the hazard pulse, and a trap watching for a
        /// foot. Outside Update because every kind of world object overrides that and none of them
        /// calls base, so the level ticks this alongside it instead. It runs whether or not the thing
        /// is on screen, or a row of arcs would fall out of step the moment you looked away.
        /// </summary>
        public void UpdateCapabilities(float elapsed)
        {
            UpdateLever(elapsed);
            if (Trap != null)
            {
                Trap.Update(Player);
            }

            UpdateGive(elapsed);
            UpdateJolt(elapsed);
            UpdateTopple(elapsed);
            UpdateRoll(elapsed);
            UpdateArrive(elapsed);

            if (!pulses || !armed || elapsed <= 0.0f)
            {
                return;
            }

            bool was = cycleClock < onSeconds;
            cycleClock = (cycleClock + elapsed) % (onSeconds + offSeconds);
            bool now = cycleClock < onSeconds;

            if (was != now && Game2x4.Trace != null)
            {
                Game2x4.Trace.WriteLine("    hazard " + (Id ?? Intent.ToString()) + (now ? " live" : " dead"));
            }
        }

        public virtual void Update(GameTime gameTime) { }


        public virtual void Draw(GameTime gameTime, SpriteBatch spriteBatch)
        {
            if (DrawToppled(spriteBatch) || DrawRolled(spriteBatch) || DrawArriving(spriteBatch))
            {
                return;
            }

            if (squashPixels != 0)
            {
                DrawSquashed(spriteBatch);
                return;
            }

            if (Presence <= 0.0f || SideGone)
            {
                return;
            }

            Texture2D picture = Warped ?? textureImage;
            Vector2 corner = position + new Vector2(Slide - (Warped != null ? WarpMargin * scale : 0.0f), 0.0f);
            Rectangle? source = CutSource(picture, corner);

            if (source.HasValue && source.Value.Width <= 0)
            {
                return;
            }

            Vector2 at = corner + JoltOffset + (source.HasValue ? new Vector2(source.Value.X * scale, 0.0f) : Vector2.Zero);

            if (Bend != null && Warped == null && !source.HasValue && rotation == 0.0f)
            {
                Breeze.Draw(spriteBatch, picture, at, scale, Tint * Presence, SpriteEffects.None, DrawDepth, Bend, Breeze.Seed(position));
                return;
            }

            spriteBatch.Draw(picture, at, source, Tint * Presence, rotation, Vector2.Zero, scale, SpriteEffects.None, DrawDepth);
            DrawLever(spriteBatch);
        }

        /// <summary>A passable plant's give in the wind (Services/Presentation/Breeze.cs), or null.</summary>
        public BendModel Bend { get; set; }

        /// <summary>How far it is drawn from its place this frame, to stay on its flag of a ground in 3D (Level.Square.cs). Drawing only.</summary>
        public float Slide { get; set; }

        /// <summary>A turn's Id (Level.Turns.cs), or null; and its picture as seen this frame, wider by WarpMargin each side, or null.</summary>
        public string TurnId { get; set; }
        public Texture2D Warped { get; set; }
        public int WarpMargin { get; set; }

        /// <summary>The picture it draws now, before any turn (cracked once hit, whole again when mended), and the scale it is drawn at.</summary>
        public Texture2D Picture => Cracked != null && damageTaken > 0 ? Cracked : textureImage;
        public float PictureScale => scale;

        /// <summary>What its picture is multiplied by; white for its own colours.</summary>
        public Color Tint { get; set; } = Color.White;

        /// <summary>[from, to] in world x the picture is drawn over; null for all of it.</summary>
        public float[] Cut { get; set; }

        /// <summary>[from, to, fall] by the view's middle where it is there, and where it goes; null for always and never.</summary>
        public float[] ShownSpan { get; set; }
        public float[] HiddenSpan { get; set; }

        /// <summary>How much of it is drawn, 0 to 1, set by the level from ShownSpan and HiddenSpan each frame.</summary>
        public float Presence { get; set; } = 1.0f;

        /// <summary>The threshold (Level.Thresholds.cs) it is outside or inside of, by Id; null for neither. Drawing only.</summary>
        public string Outside { get; set; }
        public string Inside { get; set; }

        /// <summary>Set each frame by the level from Outside/Inside: [from, to] in world x it is kept to past the swap, and whether it is gone.</summary>
        public float[] SideCut { get; set; }
        public bool SideGone { get; set; }

        /// <summary>The part of the picture over Cut, or null when uncut or turned.</summary>
        private Rectangle? CutSource(Texture2D picture, Vector2 corner)
        {
            float[] Cut = Layer.Clipped(this.Cut, SideCut);

            if (Cut == null || Cut.Length < 2 || rotation != 0.0f)
            {
                return null;
            }

            int left = (int)MathHelper.Clamp((float)System.Math.Round((Cut[0] - corner.X) / scale), 0.0f, picture.Width);
            int right = (int)MathHelper.Clamp((float)System.Math.Round((Cut[1] - corner.X) / scale), 0.0f, picture.Width);
            return new Rectangle(left, 0, System.Math.Max(0, right - left), picture.Height);
        }

        /// <summary>The near lip of a piece of ground, drawn in front of the player at the same place and scale. Usually null.</summary>
        public Texture2D FrontPlate { get; set; }

        public void DrawFront(SpriteBatch spriteBatch)
        {
            //--- Kept to its span and its side of a threshold as the picture under it is: a building's near jamb over him only while the street shows.
            if (Presence <= 0.0f || SideGone)
            {
                return;
            }

            Rectangle? source = CutSource(FrontPlate, position);

            if (source.HasValue && source.Value.Width <= 0)
            {
                return;
            }

            Vector2 at = position + JoltOffset + (source.HasValue ? new Vector2(source.Value.X * scale, 0.0f) : Vector2.Zero);
            spriteBatch.Draw(FrontPlate, at, source, Color.White * Presence, rotation, Vector2.Zero, scale, SpriteEffects.None, 0.0f);
        }

        public virtual void HandleCollisions(Sprite sprite, float elapsed = 0, CollisionAxis axis = CollisionAxis.Both)
        {
            //--- Something that is not solid does not push bodies about. This was left to each class to
            //--- remember, and the one that forgot — a rope, which is a line to look at and not a wall —
            //--- still ejected the player with the whole square of its own sheet.
            if (!this.ActiveInScreen || !this.IsSolid)
            {
                return;
            }

            Rectangle his = HisBox(sprite);
            met = MeetBox(sprite, his);

            if (!met.Intersects(his))
            {
                return;
            }

            //--- A ledge you jump up through: only a floor, and only to a body coming down onto its top.
            if (OneWay && (axis == CollisionAxis.Horizontal || !LandsOnOneWay(sprite)))
            {
                return;
            }

            Vector2 depth = GeometryExtensions.GetIntersectionDepth(his, met);
            if (depth == Vector2.Zero)
            {
                return;
            }

            if (OneWay)
            {
                axis = CollisionAxis.Vertical;
                (sprite as UserControlledSprite)?.NoteOneWayFooting();
            }

            switch (axis)
            {
                case CollisionAxis.Horizontal:
                    // A shallow vertical overlap is a step or a floor, not a wall. Blocking here
                    // would eject the body sideways before the vertical pass could lift it on top.
                    if (Math.Abs(depth.Y) > sprite.StepHeight)
                    {
                        ResolveHorizontal(sprite, depth);
                    }
                    break;

                case CollisionAxis.Vertical:
                    ResolveVertical(sprite, depth);
                    break;

                default:
                    // Least-penetration fallback for callers not yet split by axis.
                    if (Math.Abs(depth.Y) < Math.Abs(depth.X))
                    {
                        ResolveVertical(sprite, depth);
                    }
                    else
                    {
                        ResolveHorizontal(sprite, depth);
                    }
                    break;
            }
        }

        /// <summary>The box this met the sprite by in the pass under way; its own box outside one.</summary>
        protected Rectangle met;

        /// <summary>The sprite's box as this meets it: a pushable meets the player by his drawing (Sprite.ContactRectangle).</summary>
        protected virtual Rectangle HisBox(Sprite sprite)
        {
            return sprite.CollisionRectangle;
        }

        /// <summary>The box this meets a sprite by, given his: a pushable gives the player its outline's face and top (PushableObject.Contact.cs).</summary>
        protected virtual Rectangle MeetBox(Sprite sprite, Rectangle his)
        {
            return CollisionRectangle;
        }

        protected virtual void ResolveVertical(Sprite sprite, Vector2 depth)
        {
            Rectangle top = met.IsEmpty ? CollisionRectangle : met;

            if (sprite.previousBottom <= top.Top)
            {
                sprite.UpdateGroundState(CollisionType.RectangleRectangle, collisionRectangle: top);
                this.SpriteIsAbove = true;
            }

            NoteGiveRider(sprite, depth);
            NoteHeavyLanding(sprite, depth);

            // depth is whole-pixel: the halves cancel out of GetIntersectionDepth when both
            // rectangles are integers, so applying it keeps the body on the pixel grid.
            sprite.Position = new Vector2(sprite.Position.X, sprite.Position.Y + depth.Y);
            sprite.ReportVerticalContact(depth.Y);
        }

        protected virtual void ResolveHorizontal(Sprite sprite, Vector2 depth)
        {
            sprite.Position = new Vector2(sprite.Position.X + depth.X, sprite.Position.Y);
            sprite.ReportHorizontalContact(depth.X);
            this.SpriteIsAbove = false;
            sprite.UpdateHorizontalState();
        }
    }
}
