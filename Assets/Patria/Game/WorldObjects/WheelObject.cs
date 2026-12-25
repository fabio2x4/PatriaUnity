using System;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Models;
using PMGuanabo2x4.Sprites;

namespace PMGuanabo2x4
{
    /// <summary>A hand wheel on its stand (tools/ballpen/winch.py) that winds a carriage's drive chain: he holds it with the reach key and pulls to wind.</summary>
    public class WheelObject : StillObject
    {
        private readonly Texture2D wheel;
        private readonly Texture2D chain;
        private readonly Rectangle link;
        private readonly Vector2? sheave;
        private readonly float drum;

        private const float DefaultDrum = 12.0f;

        /// <summary>How far from where he would stand at it he may be and still take it, and how far off its level his feet may be.</summary>
        private const float TakeReach = 40.0f;
        private const float TakeRise = 16.0f;

        /// <summary>The wheel's middle in the world.</summary>
        public Vector2 Hub { get; private set; }

        /// <summary>Where the drive chain goes over the gantry, or null.</summary>
        public Vector2? Sheave { get { return sheave; } }

        /// <summary>The carriage it winds, tied after every object is built.</summary>
        public CarriageObject Drives { get; set; }

        /// <summary>This update's pull: 1 winding in, -1 paying out, 0 holding.</summary>
        public int Wind { get; set; }

        /// <summary>How far round it has turned, counterclockwise on screen: the chain wound on its drum.</summary>
        public float Angle { get { return Drives != null ? Drives.Travel / drum : 0.0f; } }

        /// <summary>True while he holds it.</summary>
        public bool Held { get { return Player != null && ReferenceEquals(Player.Turning, this); } }

        public WheelObject(Texture2D stand, Texture2D wheel, Texture2D chain, int[] link, WheelObjectModel model, UserControlledSprite player)
            : base(stand, new Vector2(model.Hub.X - (model.StandHub?[0] ?? stand.Width / 2), model.Hub.Y - (model.StandHub?[1] ?? 0)), 1.0f, player, Intent.Wheel)
        {
            this.wheel = wheel;
            this.chain = chain;
            this.link = link != null && link.Length == 4 ? new Rectangle(link[0], link[1], link[2], link[3]) : Rectangle.Empty;
            this.sheave = model.Sheave != null && model.Sheave.Length == 2 ? new Vector2(model.Sheave[0], model.Sheave[1]) : (Vector2?)null;
            this.drum = model.Drum > 0.0f ? model.Drum : DefaultDrum;
            this.Hub = new Vector2(model.Hub.X, model.Hub.Y);
            this.Passable = true;
        }

        public override void Update(GameTime gameTime)
        {
            if (Player == null || Held)
            {
                return;
            }

            Wind = 0;

            //--- Standing where his hands meet the handle, on its level, reaching: he takes it.
            Rectangle body = Player.CollisionRectangle;
            float feet = Hub.Y + UserControlledSprite.WheelFeetUnderHub;
            float stand = Player.WheelStandX(Hub);
            bool there = Math.Abs(body.X - stand) <= TakeReach && Math.Abs(body.Bottom - feet) <= TakeRise;

            if (there && Player.IsReachingOut && Player.OnGround && Player.FreeToPry)
            {
                Player.TakeWheel(this);
            }
        }

        public override void Draw(GameTime gameTime, SpriteBatch spriteBatch)
        {
            //--- The drive chain off the drum, up to the sheave on the gantry: behind the stand.
            if (sheave.HasValue && chain != null)
            {
                CarriageObject.DrawChain(spriteBatch, chain, link, Hub + new Vector2(6.0f, -4.0f), sheave.Value, DrawDepth + 0.0003f);
            }

            base.Draw(gameTime, spriteBatch);

            if (wheel != null && !Hidden)
            {
                spriteBatch.Draw(wheel, Hub, null, Tint, -Angle, new Vector2(wheel.Width * 0.5f, wheel.Height * 0.5f), 1.0f, SpriteEffects.None, DrawDepth - 0.0003f);
            }
        }
    }
}
