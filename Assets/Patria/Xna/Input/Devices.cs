using System;

namespace Microsoft.Xna.Framework.Input
{
    /// <summary>The keyboard as the host last read it (Unity's Input System, or a headless run's nothing).</summary>
    public static class Keyboard
    {
        public static Func<KeyboardState> Source = () => new KeyboardState();

        public static KeyboardState GetState()
        {
            return Source();
        }
    }

    /// <summary>The pads as the host last read them.</summary>
    public static class GamePad
    {
        public static Func<PlayerIndex, GamePadState> Source = index => GamePadState.Default;
        public static Func<PlayerIndex, bool> Connected = index => false;

        public static GamePadState GetState(PlayerIndex playerIndex)
        {
            return Source(playerIndex);
        }

        public static GamePadState GetState(PlayerIndex playerIndex, GamePadDeadZone deadZoneMode)
        {
            return Source(playerIndex);
        }

        public static GamePadState GetState(int index)
        {
            return Source((PlayerIndex)index);
        }

        public static GamePadCapabilities GetCapabilities(PlayerIndex playerIndex)
        {
            return new GamePadCapabilities { IsConnected = Connected(playerIndex), GamePadType = GamePadType.GamePad, DisplayName = "Pad" };
        }

        public static GamePadCapabilities GetCapabilities(int index)
        {
            return GetCapabilities((PlayerIndex)index);
        }

        /// <summary>A connected pad's state as MonoGame's GetState makes it: IndependentAxes dead zone on both sticks, the d-pad from its buttons.</summary>
        public static GamePadState Compose(Vector2 left, Vector2 right, float leftTrigger, float rightTrigger, Buttons buttons)
        {
            var dpad = new GamePadDPad(
                (buttons & Buttons.DPadUp) != 0 ? ButtonState.Pressed : ButtonState.Released,
                (buttons & Buttons.DPadDown) != 0 ? ButtonState.Pressed : ButtonState.Released,
                (buttons & Buttons.DPadLeft) != 0 ? ButtonState.Pressed : ButtonState.Released,
                (buttons & Buttons.DPadRight) != 0 ? ButtonState.Pressed : ButtonState.Released);
            var sticks = new GamePadThumbSticks(left, right, GamePadDeadZone.IndependentAxes, GamePadDeadZone.IndependentAxes);
            return new GamePadState(sticks, new GamePadTriggers(leftTrigger, rightTrigger), new GamePadButtons(buttons), dpad);
        }

        public static bool SetVibration(PlayerIndex playerIndex, float leftMotor, float rightMotor)
        {
            return false;
        }
    }
}
