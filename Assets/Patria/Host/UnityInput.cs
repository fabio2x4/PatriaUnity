using System;
using System.Collections.Generic;
using Microsoft.Xna.Framework.Input;
using XK = Microsoft.Xna.Framework.Input.Keys;
using XV = Microsoft.Xna.Framework.Vector2;

namespace Patria.Host
{
    /// <summary>The keyboard and pads read once a frame and handed to XNA's Keyboard and GamePad, so the game's Controls read them as before.</summary>
    public static class UnityInput
    {
        private static KeyboardState keyboard;
        private static readonly GamePadState[] pads = new GamePadState[4];
        private static readonly bool[] connected = new bool[4];

        public static void Install()
        {
            Keyboard.Source = () => keyboard;
            GamePad.Source = index => pads[(int)index];
            GamePad.Connected = index => connected[(int)index];
        }

        /// <summary>Before the frame's updates.</summary>
        public static void Read()
        {
#if ENABLE_INPUT_SYSTEM
            ReadInputSystem();
#else
            ReadLegacy();
#endif
        }

#if ENABLE_INPUT_SYSTEM
        private static Dictionary<UnityEngine.InputSystem.Key, XK> keys;

        private static void ReadInputSystem()
        {
            keys ??= KeyTable();
            var down = new List<XK>();
            UnityEngine.InputSystem.Keyboard board = UnityEngine.InputSystem.Keyboard.current;

            if (board != null)
            {
                foreach (UnityEngine.InputSystem.Controls.KeyControl key in board.allKeys)
                {
                    if (key != null && key.isPressed && keys.TryGetValue(key.keyCode, out XK x))
                    {
                        down.Add(x);
                    }
                }
            }

            keyboard = new KeyboardState(down.ToArray());
            var all = UnityEngine.InputSystem.Gamepad.all;

            for (int i = 0; i < pads.Length; i++)
            {
                connected[i] = i < all.Count;
                pads[i] = connected[i] ? Pad(all[i]) : GamePadState.Default;
            }
        }

        private static GamePadState Pad(UnityEngine.InputSystem.Gamepad pad)
        {
            Buttons b = 0;
            b |= pad.buttonSouth.isPressed ? Buttons.A : 0;
            b |= pad.buttonEast.isPressed ? Buttons.B : 0;
            b |= pad.buttonWest.isPressed ? Buttons.X : 0;
            b |= pad.buttonNorth.isPressed ? Buttons.Y : 0;
            b |= pad.selectButton.isPressed ? Buttons.Back : 0;
            b |= pad.startButton.isPressed ? Buttons.Start : 0;
            b |= pad.leftShoulder.isPressed ? Buttons.LeftShoulder : 0;
            b |= pad.rightShoulder.isPressed ? Buttons.RightShoulder : 0;
            b |= pad.leftStickButton.isPressed ? Buttons.LeftStick : 0;
            b |= pad.rightStickButton.isPressed ? Buttons.RightStick : 0;
            b |= pad.dpad.up.isPressed ? Buttons.DPadUp : 0;
            b |= pad.dpad.down.isPressed ? Buttons.DPadDown : 0;
            b |= pad.dpad.left.isPressed ? Buttons.DPadLeft : 0;
            b |= pad.dpad.right.isPressed ? Buttons.DPadRight : 0;
            UnityEngine.Vector2 left = pad.leftStick.ReadValue();
            UnityEngine.Vector2 right = pad.rightStick.ReadValue();
            float lt = pad.leftTrigger.ReadValue();
            float rt = pad.rightTrigger.ReadValue();
            b |= lt > 0.5f ? Buttons.LeftTrigger : 0;
            b |= rt > 0.5f ? Buttons.RightTrigger : 0;
            return GamePad.Compose(new XV(left.x, left.y), new XV(right.x, right.y), lt, rt, b);
        }

        /// <summary>XNA's key names to the Input System's: most are the same word, the rest are listed.</summary>
        private static Dictionary<UnityEngine.InputSystem.Key, XK> KeyTable()
        {
            var renamed = new Dictionary<string, string>
            {
                { "Left", "LeftArrow" }, { "Right", "RightArrow" }, { "Up", "UpArrow" }, { "Down", "DownArrow" },
                { "Back", "Backspace" }, { "LeftControl", "LeftCtrl" }, { "RightControl", "RightCtrl" },
                { "LeftWindows", "LeftMeta" }, { "RightWindows", "RightMeta" }, { "Apps", "ContextMenu" }, { "Scroll", "ScrollLock" },
                { "Add", "NumpadPlus" }, { "Subtract", "NumpadMinus" }, { "Multiply", "NumpadMultiply" }, { "Divide", "NumpadDivide" },
                { "Decimal", "NumpadPeriod" }, { "OemPlus", "Equals" }, { "OemMinus", "Minus" }, { "OemComma", "Comma" },
                { "OemPeriod", "Period" }, { "OemQuestion", "Slash" }, { "OemSemicolon", "Semicolon" }, { "OemQuotes", "Quote" },
                { "OemOpenBrackets", "LeftBracket" }, { "OemCloseBrackets", "RightBracket" }, { "OemPipe", "Backslash" },
                { "OemTilde", "Backquote" }, { "OemBackslash", "OEM1" },
            };
            var table = new Dictionary<UnityEngine.InputSystem.Key, XK>();

            foreach (XK x in Enum.GetValues(typeof(XK)))
            {
                string name = x.ToString();

                if (name.Length == 2 && name[0] == 'D' && char.IsDigit(name[1]))
                {
                    name = "Digit" + name[1];
                }
                else if (name.StartsWith("NumPad", StringComparison.Ordinal))
                {
                    name = "Numpad" + name.Substring(6);
                }
                else if (renamed.TryGetValue(name, out string other))
                {
                    name = other;
                }

                if (Enum.TryParse(name, out UnityEngine.InputSystem.Key key) && key != UnityEngine.InputSystem.Key.None && !table.ContainsKey(key))
                {
                    table[key] = x;
                }
            }

            return table;
        }
#else
        private static List<(UnityEngine.KeyCode, XK)> codes;

        //--- Without the Input System (the compile check outside Unity): the old Input Manager, keyboard only.
        private static void ReadLegacy()
        {
            if (codes == null)
            {
                codes = new List<(UnityEngine.KeyCode, XK)>();

                foreach (XK x in Enum.GetValues(typeof(XK)))
                {
                    string name = x.ToString();
                    name = name == "Left" ? "LeftArrow" : name == "Right" ? "RightArrow" : name == "Up" ? "UpArrow" : name == "Down" ? "DownArrow" : name;
                    name = name.Length == 2 && name[0] == 'D' && char.IsDigit(name[1]) ? "Alpha" + name[1] : name;
                    name = name == "Enter" ? "Return" : name == "Back" ? "Backspace" : name;

                    if (Enum.TryParse(name, out UnityEngine.KeyCode code))
                    {
                        codes.Add((code, x));
                    }
                }
            }

            var down = new List<XK>();

            foreach ((UnityEngine.KeyCode code, XK x) in codes)
            {
                if (UnityEngine.Input.GetKey(code))
                {
                    down.Add(x);
                }
            }

            keyboard = new KeyboardState(down.ToArray());
        }
#endif
    }
}
