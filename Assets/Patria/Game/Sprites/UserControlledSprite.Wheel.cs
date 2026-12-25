using System;
using Microsoft.Xna.Framework;

namespace PMGuanabo2x4.Sprites
{
    /// <summary>Turning a hand wheel by its handle (the Wheel row): held with the reach key, pulled back to wind in, pushed to pay out.</summary>
    public partial class UserControlledSprite
    {
        /// <summary>The wheel he holds, or null. While it is set he stands at it and his steering turns it.</summary>
        public WheelObject Turning { get; private set; }

        //--- From tools/sprites/marti_poses.py: the wheel's hub in every Wheel frame (WHEEL_HUB), and the hip under which his body stands.
        private const int WheelHubX = 84;
        private const int WheelHubY = 62;
        private const int WheelHipX = 38;

        /// <summary>His feet under the hub in the Wheel row: the cell's ground (153, where his box ends) less the hub's row.</summary>
        public const int WheelFeetUnderHub = 153 - WheelHubY;

        /// <summary>Where his body's left stands at a wheel, by its hub.</summary>
        public float WheelStandX(Vector2 hub)
        {
            float half = (CollisionRight - CollisionLeft) * 0.5f;
            return hub.X - WheelHubX + WheelHipX - half;
        }

        public void TakeWheel(WheelObject wheel)
        {
            Turning = wheel;
            Velocity = Vector2.Zero;
            Face(1);
            Trace("takes hold of " + (wheel.Id ?? "the wheel"));
        }

        private void TurnWheel(float elapsed)
        {
            //--- Let go of the reach key and he lets go; the stand holds him where he is till then.
            if (!IsReachingOut)
            {
                Turning.Wind = 0;
                Trace("lets go of " + (Turning.Id ?? "the wheel"));
                Turning = null;
                return;
            }

            //--- Leaning back away from it winds the chain in; leaning into it pays it out.
            Turning.Wind = Controls.Held(Act.Left) ? 1 : Controls.Held(Act.Right) ? -1 : 0;
            float left = WheelStandX(Turning.Hub);
            position = new Vector2(left - (CollisionLeft - position.X), position.Y);
            Velocity = Vector2.Zero;
            OnGround = true;
            Face(1);
            highestBottom = CollisionRectangle.Bottom;
            wasJumping = isJumping;
        }

        /// <summary>The Wheel frame with the handle where the wheel's own handle is: frame 0 due east, the frames going round counterclockwise.</summary>
        private int WheelFrame
        {
            get
            {
                int length = sheetStatesInfo[RowFor(SpriteState.Wheel)].FrameLength;
                int f = (int)Math.Round(Turning.Angle / MathHelper.TwoPi * length) % length;
                return f < 0 ? f + length : f;
            }
        }
    }
}
