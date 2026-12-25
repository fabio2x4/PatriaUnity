using System.Collections.Generic;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Input;

namespace PMGuanabo2x4
{
    /// <summary>Everything the player can ask for, whichever device asks.</summary>
    public enum Act
    {
        Left,
        Right,
        Up,
        Down,
        Run,
        /// <summary>Space, the Up key or the pad's A.</summary>
        Jump,
        /// <summary>The jump button alone, never Up: what leaps off a climb.</summary>
        Leap,
        /// <summary>The hands key: grip, pull, the use spots, a stone at his feet (Fabio, 2026-11-19, E folded in, D only throws).</summary>
        Grab,
        Kick,
        Punch,
        Stone,
        PitchFire,
        /// <summary>X: draws the machete and cuts with it, where he has one.</summary>
        Machete,
        Pause,
        Confirm,
        Back,
        /// <summary>Leaves the game from the title; never Start or B, which a hand presses there meaning something else.</summary>
        Quit,
        MenuNext,
        MenuPrevious,
        /// <summary>His life and what he carries on call, and in a dev build the player and game panels under it: Q, the pad's View, Create or minus.</summary>
        Status,
        /// <summary>The pause book's next tab: E, Tab or Page Down, the pad's right shoulder.</summary>
        TabNext,
        /// <summary>The pause book's tab before: Q or Page Up, the pad's left shoulder.</summary>
        TabPrevious,
    }

    /// <summary>The actions held in one frame. Kept by value, so anything can hold on to the frame before.</summary>
    public readonly struct InputState
    {
        private readonly uint held;

        public InputState(uint held)
        {
            this.held = held;
        }

        public bool Held(Act act)
        {
            return (held & (1u << (int)act)) != 0;
        }

        /// <summary>Held now and not in the frame given.</summary>
        public bool Pressed(Act act, InputState before)
        {
            return Held(act) && !before.Held(act);
        }
    }

    /// <summary>Whose pad is in hand, for what its face buttons are called: the same button is X on an Xbox pad or a Deck, the square on a PlayStation one.</summary>
    public enum PadMake
    {
        Xbox,
        PlayStation,
        Nintendo,
    }

    /// <summary>What a prompt shows for an action: a keycap with a key's name, or a round button with its letter or, on a PlayStation pad, its mark.</summary>
    public readonly struct Glyph
    {
        public Glyph(bool pad, string label, string mark)
        {
            Pad = pad;
            Label = label;
            Mark = mark;
        }

        /// <summary>A round pad button; false, a key.</summary>
        public bool Pad { get; }

        /// <summary>What is printed on it, when it has no Mark.</summary>
        public string Label { get; }

        /// <summary>A PlayStation shape on it instead of a letter, by name: "square", "cross", "circle", "triangle".</summary>
        public string Mark { get; }
    }

    /// <summary>Reads the keyboard and the first pad into actions, once a frame.</summary>
    public static class Controls
    {
        /// <summary>This frame, and the one before it.</summary>
        public static InputState Now;
        public static InputState Before;

        /// <summary>True while the last thing touched was the pad, for what the prompts say.</summary>
        public static bool UsingPad { get; private set; }

        /// <summary>True on the frame a pad that was plugged in is gone.</summary>
        public static bool PadLost { get; private set; }

        private static bool padWasConnected;

        /// <summary>The make of the pad last plugged in, read from its name.</summary>
        public static PadMake Make { get; private set; }

        /// <summary>How far the stick leans before it counts as a direction, and before a walk becomes a run.</summary>
        private const float Lean = 0.35f;
        private const float LeanUpDown = 0.5f;
        private const float FullTilt = 0.9f;
        private const float TriggerPull = 0.5f;

        private static readonly List<KeyValuePair<Act, Keys>> KeyBindings = new List<KeyValuePair<Act, Keys>>();
        private static readonly List<KeyValuePair<Act, Buttons>> PadBindings = new List<KeyValuePair<Act, Buttons>>();

        /// <summary>True from Alt+Enter until Enter comes up, so the full screen toggle never also chooses.</summary>
        private static bool enterSpent;

        static Controls()
        {
            Bind(Act.Left, Keys.Left);
            Bind(Act.Right, Keys.Right);
            Bind(Act.Up, Keys.Up);
            Bind(Act.Down, Keys.Down);
            Bind(Act.Run, Keys.LeftShift, Keys.RightShift);
            Bind(Act.Jump, Keys.Space, Keys.Up);
            Bind(Act.Leap, Keys.Space);
            Bind(Act.Grab, Keys.A);
            Bind(Act.Kick, Keys.S);
            Bind(Act.Punch, Keys.F);
            Bind(Act.Stone, Keys.D);
            Bind(Act.PitchFire, Keys.Z);
            Bind(Act.Machete, Keys.X);
            Bind(Act.Pause, Keys.Escape);
            Bind(Act.Confirm, Keys.Space);
            Bind(Act.Back, Keys.Escape);
            Bind(Act.Quit, Keys.Escape);
            Bind(Act.MenuNext, Keys.Down, Keys.Right, Keys.S, Keys.D);
            Bind(Act.MenuPrevious, Keys.Up, Keys.Left, Keys.W, Keys.A);
            Bind(Act.Status, Keys.Q);
            Bind(Act.TabNext, Keys.E, Keys.Tab, Keys.PageDown);
            Bind(Act.TabPrevious, Keys.Q, Keys.PageUp);

            Bind(Act.Left, Buttons.DPadLeft);
            Bind(Act.Right, Buttons.DPadRight);
            Bind(Act.Up, Buttons.DPadUp);
            Bind(Act.Down, Buttons.DPadDown);
            Bind(Act.Jump, Buttons.A);
            Bind(Act.Leap, Buttons.A);
            Bind(Act.Grab, Buttons.X, Buttons.RightShoulder);
            Bind(Act.Kick, Buttons.B);
            Bind(Act.Punch, Buttons.Y);
            Bind(Act.Stone, Buttons.LeftShoulder);
            Bind(Act.Pause, Buttons.Start);
            Bind(Act.Status, Buttons.Back);
            Bind(Act.Confirm, Buttons.A, Buttons.Start);
            Bind(Act.Back, Buttons.B, Buttons.Back);
            Bind(Act.Quit, Buttons.Back);
            Bind(Act.MenuNext, Buttons.DPadDown, Buttons.DPadRight);
            Bind(Act.MenuPrevious, Buttons.DPadUp, Buttons.DPadLeft);
            Bind(Act.TabNext, Buttons.RightShoulder);
            Bind(Act.TabPrevious, Buttons.LeftShoulder);
        }

        private static void Bind(Act act, params Keys[] keys)
        {
            foreach (Keys key in keys)
            {
                KeyBindings.Add(new KeyValuePair<Act, Keys>(act, key));
            }
        }

        private static void Bind(Act act, params Buttons[] buttons)
        {
            foreach (Buttons button in buttons)
            {
                PadBindings.Add(new KeyValuePair<Act, Buttons>(act, button));
            }
        }

        /// <summary>Takes the frame's keys, scripted ones included, and whatever pad is plugged in.</summary>
        public static void Read(KeyboardState keys)
        {
            Before = Now;

            uint fromKeys = 0;

            foreach (KeyValuePair<Act, Keys> binding in KeyBindings)
            {
                if (keys.IsKeyDown(binding.Value))
                {
                    fromKeys |= Bit(binding.Key);
                }
            }

            bool enter = keys.IsKeyDown(Keys.Enter);
            enterSpent = enter && (enterSpent || keys.IsKeyDown(Keys.LeftAlt) || keys.IsKeyDown(Keys.RightAlt));

            if (enter && !enterSpent)
            {
                fromKeys |= Bit(Act.Confirm);
            }

            uint fromPad = ReadPad();

            if (fromPad != 0 || pretend)
            {
                UsingPad = true;
            }
            else if (keys.GetPressedKeyCount() > 0)
            {
                UsingPad = false;
            }

            Now = new InputState(fromKeys | fromPad);
        }

        private static uint ReadPad()
        {
            GamePadState pad = default(GamePadState);

            PlayerIndex found = PlayerIndex.One;
            for (PlayerIndex index = PlayerIndex.One; index <= PlayerIndex.Four && !pad.IsConnected; index++)
            {
                pad = GamePad.GetState(index, GamePadDeadZone.Circular);
                found = index;
            }

            if (pad.IsConnected && !padWasConnected && !pretend)
            {
                Make = MakeOf(GamePad.GetCapabilities(found).DisplayName);
            }

            PadLost = padWasConnected && !pad.IsConnected;
            padWasConnected = pad.IsConnected;

            if (!pad.IsConnected)
            {
                return 0;
            }

            uint held = 0;

            foreach (KeyValuePair<Act, Buttons> binding in PadBindings)
            {
                if (pad.IsButtonDown(binding.Value))
                {
                    held |= Bit(binding.Key);
                }
            }

            Vector2 stick = pad.ThumbSticks.Left;

            if (stick.X <= -Lean) held |= Bit(Act.Left) | Bit(Act.MenuPrevious);
            if (stick.X >= Lean) held |= Bit(Act.Right) | Bit(Act.MenuNext);
            if (stick.Y >= LeanUpDown) held |= Bit(Act.Up) | Bit(Act.MenuPrevious);
            if (stick.Y <= -LeanUpDown) held |= Bit(Act.Down) | Bit(Act.MenuNext);

            //--- A full lean runs; with the D-pad, the right trigger does.
            if (System.Math.Abs(stick.X) >= FullTilt || pad.Triggers.Right >= TriggerPull)
            {
                held |= Bit(Act.Run);
            }

            return held;
        }

        /// <summary>For --pad: the prompts read as if that make of pad were in hand, whatever is plugged in.</summary>
        public static void PretendPad(string make)
        {
            pretend = true;
            Make = MakeOf(make);
            UsingPad = true;
        }

        private static bool pretend;

        /// <summary>A pad's make from the name SDL gives it; anything not Sony's or Nintendo's prints Xbox letters, as the Deck does.</summary>
        private static PadMake MakeOf(string name)
        {
            string n = (name ?? string.Empty).ToLowerInvariant();
            if (n.Contains("ps3") || n.Contains("ps4") || n.Contains("ps5") || n.Contains("playstation") || n.Contains("dualshock") || n.Contains("dualsense")
                || n.Contains("sony") || n == "wireless controller")
            {
                return PadMake.PlayStation;
            }

            return n.Contains("nintendo") || n.Contains("switch") || n.Contains("joy-con") ? PadMake.Nintendo : PadMake.Xbox;
        }

        /// <summary>What a prompt shows for the act on the device last touched, read from the bindings: hands are A on keys, X on a pad, where A jumps.</summary>
        public static Glyph GlyphFor(Act act)
        {
            if (UsingPad)
            {
                foreach (KeyValuePair<Act, Buttons> binding in PadBindings)
                {
                    if (binding.Key == act)
                    {
                        return PadGlyph(binding.Value);
                    }
                }
            }

            foreach (KeyValuePair<Act, Keys> binding in KeyBindings)
            {
                if (binding.Key == act)
                {
                    return new Glyph(false, KeyName(binding.Value), null);
                }
            }

            return new Glyph(false, "?", null);
        }

        /// <summary>Face buttons by place: the one Xbox calls X is the square on a PlayStation pad and Y on a Nintendo one.</summary>
        private static Glyph PadGlyph(Buttons button)
        {
            if (Make == PadMake.PlayStation)
            {
                switch (button)
                {
                    case Buttons.A: return new Glyph(true, "X", "cross");
                    case Buttons.B: return new Glyph(true, "O", "circle");
                    case Buttons.X: return new Glyph(true, "[]", "square");
                    case Buttons.Y: return new Glyph(true, "^", "triangle");
                    case Buttons.LeftShoulder: return new Glyph(true, "L1", null);
                    case Buttons.RightShoulder: return new Glyph(true, "R1", null);
                }
            }

            if (Make == PadMake.Nintendo)
            {
                switch (button)
                {
                    case Buttons.A: return new Glyph(true, "B", null);
                    case Buttons.B: return new Glyph(true, "A", null);
                    case Buttons.X: return new Glyph(true, "Y", null);
                    case Buttons.Y: return new Glyph(true, "X", null);
                    case Buttons.LeftShoulder: return new Glyph(true, "L", null);
                    case Buttons.RightShoulder: return new Glyph(true, "R", null);
                }
            }

            switch (button)
            {
                case Buttons.LeftShoulder: return new Glyph(true, "LB", null);
                case Buttons.RightShoulder: return new Glyph(true, "RB", null);
                default: return new Glyph(true, button.ToString(), null);
            }
        }

        private static string KeyName(Keys key)
        {
            switch (key)
            {
                case Keys.Space: return Strings.KeySpace;
                case Keys.LeftShift:
                case Keys.RightShift: return "Shift";
                case Keys.Escape: return "Esc";
                default: return key.ToString();
            }
        }

        private static uint Bit(Act act)
        {
            return 1u << (int)act;
        }

        /// <summary>Held this frame.</summary>
        public static bool Held(Act act)
        {
            return Now.Held(act);
        }

        /// <summary>Held this frame and not the last.</summary>
        public static bool Pressed(Act act)
        {
            return Now.Pressed(act, Before);
        }
    }
}
