using System;
using System.Collections.Generic;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Models;
using PMGuanabo2x4.Services.Events;
using PMGuanabo2x4.Sprites;

namespace PMGuanabo2x4
{
    /// <summary>A bar that sinks into the floor to open and rises back to close, solid only as far as it stands.</summary>
    public class DoorObject : StillObject
    {
        private const float SecondsToTravel = 0.45f;

        private readonly Level level;

        //--- Reused so the doorway check does not allocate every frame a door is closing.
        private readonly List<StillObject> neighbours = new List<StillObject>();

        private bool wantsOpen;

        /// <summary>0 fully standing, 1 fully sunk.</summary>
        private float openness;

        /// <summary>Rolled up into its lintel rather than sunk into the floor, and how long that takes.</summary>
        private readonly bool rises;
        private readonly float seconds;

        public DoorObject(Texture2D textureImage, Vector2 position, float scale, UserControlledSprite player, DoorObjectModel model, EventBus bus, Level level)
            : base(textureImage, position, scale, player, Intent.Door)
        {
            this.level = level;

            //--- Already open if a remembered signal says so, without replaying the sound and the travel.
            bool open = model.StartsOpen || bus.HasFired(model.StartsOpenIf);

            this.wantsOpen = open;
            this.openness = open ? 1.0f : 0.0f;
            this.rises = model.Rises;
            this.seconds = model.Seconds > 0.0f ? model.Seconds : SecondsToTravel;

            bus.Subscribe(model.OpensOn, () => this.wantsOpen = true);
            bus.Subscribe(model.ClosesOn, () => this.wantsOpen = false);
            bus.Subscribe(model.TogglesOn, () => this.wantsOpen = !this.wantsOpen);
        }

        public bool IsOpen
        {
            get { return openness >= 1.0f; }
        }

        /// <summary>Stops blocking only once it has sunk out of the way, not the moment the signal lands.</summary>
        public override bool IsSolid
        {
            get { return base.IsSolid && openness < 1.0f; }
        }

        /// <summary>Full height standing; the sunk part is below the floor and no longer collides.</summary>
        public override Rectangle CollisionRectangle
        {
            get
            {
                Rectangle full = base.CollisionRectangle;
                int hidden = (int)Math.Round(full.Height * openness);

                return new Rectangle(full.X, rises ? full.Y : full.Y + hidden, full.Width, Math.Max(0, full.Height - hidden));
            }
        }

        public override void Update(GameTime gameTime)
        {
            //--- A door rises from the floor, so closing on a body would lift it. It waits instead.
            if (!wantsOpen && openness > 0.0f && DoorwayOccupied())
            {
                return;
            }

            float elapsed = (float)gameTime.ElapsedGameTime.TotalSeconds;
            float direction = wantsOpen ? 1.0f : -1.0f;

            float was = openness;
            openness = MathHelper.Clamp(openness + direction * elapsed / seconds, 0.0f, 1.0f);

            //--- Under --trace, so a door can be shown to have moved rather than merely signalled.
            if (PMGuanabo2x4.Game2x4.Trace != null && was != openness && (openness == 0.0f || openness == 1.0f))
            {
                PMGuanabo2x4.Game2x4.Trace.WriteLine("    door " + (openness == 1.0f ? "open" : "shut") + " at " + Position.X.ToString("F0"));
            }
        }

        /// <summary>True while the player or a crate stands where the door would rise.</summary>
        private bool DoorwayOccupied()
        {
            Rectangle standing = base.CollisionRectangle;

            if (Player != null && standing.Intersects(Player.CollisionRectangle))
            {
                return true;
            }

            if (level == null)
            {
                return false;
            }

            level.QuerySolids(standing, neighbours);

            for (int i = 0; i < neighbours.Count; i++)
            {
                if (neighbours[i] is PushableObject && neighbours[i].CollisionRectangle.Intersects(standing))
                {
                    return true;
                }
            }

            return false;
        }

        public override void HandleCollisions(Sprite sprite, float elapsed = 0, CollisionAxis axis = CollisionAxis.Both)
        {
            if (!IsSolid)
            {
                return;
            }

            base.HandleCollisions(sprite, elapsed, axis);
        }

        public override void Draw(GameTime gameTime, SpriteBatch spriteBatch)
        {
            if (openness >= 1.0f)
            {
                return;
            }

            //--- Only the part still above the floor is drawn, taken from the top of the texture; a shutter keeps its foot, wound up from the top.
            int standing = (int)Math.Round(textureImage.Height * (1.0f - openness));
            if (standing <= 0)
            {
                return;
            }

            Rectangle source = rises ? new Rectangle(0, textureImage.Height - standing, textureImage.Width, standing) : new Rectangle(0, 0, textureImage.Width, standing);
            Vector2 where = rises ? position : new Vector2(position.X, position.Y + (textureImage.Height - standing) * scale);

            spriteBatch.Draw(textureImage, where, source, Color.White, rotation, Vector2.Zero, scale, SpriteEffects.None, DrawDepth);
        }
    }
}
