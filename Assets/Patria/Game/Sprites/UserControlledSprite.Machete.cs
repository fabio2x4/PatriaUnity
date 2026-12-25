using System;
using System.Linq;
using Microsoft.Xna.Framework;

namespace PMGuanabo2x4.Sprites
{
    /// <summary>The machete (Fabio, 2026-12-10: Maceo and Gómez always carry it, and nothing is ever done with no action of his): A at
    /// what wants it, or X anywhere, draws it from the vaina and chops; it stays in his fist as he walks, runs or jumps (2026-12-21)
    /// until X is held to put it back. The blow lands on the Machete row's blow frame, and what it reaches answers then.</summary>
    public partial class UserControlledSprite
    {
        private enum Blade { Sheathed, Drawing, Swinging, Guard, Sheathing, Carried }

        //--- The Machete row (tools/sprites/marti_poses.py machete): 0-2 draw it, 3 the guard, 4-8 the chop; put back is 3, 2, 1, 0.
        /// <summary>The column of the Machete row over his middle (MACHETE_HIP).</summary>
        private const int MacheteHipX = 44;
        private const int GuardFrame = 3;
        private static readonly int[] ChopFrames = { 4, 5, 6, 7, 8 };
        private static readonly float[] ChopSeconds = { 0.11f, 0.05f, 0.08f, 0.08f, 0.07f };

        /// <summary>The step of ChopFrames the blow lands on.</summary>
        private const int BlowStep = 2;
        private const float DrawFrameSeconds = 0.06f, SheatheFrameSeconds = 0.055f;

        /// <summary>How long he stands on guard with nothing asked before lowering it to his side, still in his fist.</summary>
        private const float GuardSeconds = 1.4f;

        /// <summary>How long X is held to put it back in the vaina.</summary>
        private const float PutAwaySeconds = 0.45f;

        /// <summary>The rows he carries it through, his fist read from their Grip.</summary>
        private static readonly SpriteState[] CarryRows = { SpriteState.Walk, SpriteState.Run, SpriteState.Stand, SpriteState.Jump };

        /// <summary>How far ahead of his middle the blade reaches, and its band from his top down.</summary>
        private const int BladeReach = 110, BladeTop = 30, BladeBottom = 150;

        private Blade blade = Blade.Sheathed;
        private float bladeClock;
        private bool chopAsked;
        private float putAwayHeld;

        /// <summary>How many blows have landed; a thing that answers the machete counts them, so none is taken twice.</summary>
        public int Chops { get; private set; }

        /// <summary>Where the last blow reached, in the world.</summary>
        public Rectangle ChopReach { get; private set; }

        /// <summary>The side the last blow came from, +1 his right.</summary>
        public int ChopSide { get; private set; }

        /// <summary>True from drawing the machete until it is back in its vaina, or lowered to his side to go about with it.</summary>
        public bool Wielding { get { return blade != Blade.Sheathed && blade != Blade.Carried; } }

        /// <summary>True while it is out of the vaina at all, at guard or carried in his fist.</summary>
        public bool BladeOut { get { return blade != Blade.Sheathed; } }

        /// <summary>Where he can go about with it in his fist: on his feet or in a jump, his hands free of anything else.</summary>
        private bool KeepsBlade
        {
            get
            {
                return Climbing == null && AttachedRope == null && !OnLedge && HeldBy == null && Gripped == null && !InWater && !takingHit && !Dying
                    && Held == null && !Crouched && !LyingDown;
            }
        }

        /// <summary>He has the machete and a row to use it with.</summary>
        public bool HasMachete { get { return Game2x4.CurrentRun.Has("machete") && Has(SpriteState.Machete); } }

        /// <summary>The blade's reach now, ahead of him, for asking whether a thing would take a blow.</summary>
        public Rectangle BladeAhead
        {
            get
            {
                Rectangle body = CollisionRectangle;
                int side = currentLookAt == PlayerLookAtOrientation.Right ? 1 : -1;
                int middle = body.Center.X;
                return new Rectangle(side > 0 ? middle : middle - BladeReach, body.Top + BladeTop - 20, BladeReach, BladeBottom - BladeTop + 20);
            }
        }

        private void UpdateMachete(float elapsed)
        {
            //--- X swings whatever he has; A only draws the machete at what wants cutting.
            bool asked = Controls.Pressed(Act.Machete) || (HasMachete && Controls.Pressed(Act.Grab) && CurrentLevel.WantsMachete(this));

            //--- Carried: on a climb, a rope, in the water, hit, or his hand wanted for something else, it is back in its vaina at once.
            if (blade == Blade.Carried && (!KeepsBlade || (!CarryRows.Contains(currentState) && currentState != SpriteState.Machete)))
            {
                blade = Blade.Sheathed;
                Trace(swingingStick ? "puts the stick back" : "puts the machete back");
            }

            //--- Knocked or lifted off his feet: it is back in its vaina at once.
            if (Wielding && !Footing)
            {
                blade = Blade.Sheathed;
                chopAsked = false;
                return;
            }

            //--- X held: back in the vaina, from guard or from his side.
            putAwayHeld = BladeOut && Controls.Now.Held(Act.Machete) ? putAwayHeld + elapsed : 0.0f;

            if (putAwayHeld >= PutAwaySeconds && (blade == Blade.Guard || blade == Blade.Carried) && Footing)
            {
                blade = Blade.Guard;
                PutBack();
                putAwayHeld = float.NegativeInfinity;
            }

            if (asked && CanSwing && Footing && !HoldsStone)
            {
                if (blade == Blade.Carried)
                {
                    //--- From his side straight into the chop, where he stands.
                    StartChop();
                }
                else if (blade == Blade.Sheathed && FreeToAct)
                {
                    blade = Blade.Drawing;
                    bladeClock = 0.0f;
                    chopAsked = true;
                    swingingStick = !HasMachete;
                    Trace(swingingStick ? "draws the stick" : "draws the machete");
                }
                else if (blade == Blade.Guard)
                {
                    StartChop();
                }
                else if (blade == Blade.Sheathing)
                {
                    //--- Back out from where the blade is in the vaina.
                    blade = Blade.Drawing;
                    bladeClock = Math.Max(0.0f, GuardFrame - SheatheFrame()) * DrawFrameSeconds;
                    chopAsked = true;
                }
                else if (Wielding)
                {
                    chopAsked = true;
                }
            }

            if (!Wielding)
            {
                return;
            }

            bladeClock += elapsed;

            switch (blade)
            {
                case Blade.Drawing:
                    if (bladeClock >= GuardFrame * DrawFrameSeconds)
                    {
                        blade = Blade.Guard;
                        bladeClock = 0.0f;

                        if (chopAsked)
                        {
                            StartChop();
                        }
                    }
                    break;

                case Blade.Swinging:
                    int was = ChopStep(bladeClock - elapsed);
                    int now = ChopStep(bladeClock);

                    if (was < BlowStep && now >= BlowStep)
                    {
                        Land();
                    }

                    if (now >= ChopFrames.Length)
                    {
                        blade = Blade.Guard;
                        bladeClock = 0.0f;

                        if (chopAsked)
                        {
                            StartChop();
                        }
                    }
                    break;

                case Blade.Guard:
                    if (bladeClock >= GuardSeconds)
                    {
                        blade = Blade.Carried;
                    }
                    break;

                case Blade.Sheathing:
                    if (SheatheFrame() < 0)
                    {
                        blade = Blade.Sheathed;
                        Trace(swingingStick ? "puts the stick back" : "puts the machete back");
                    }
                    break;
            }
        }

        private void StartChop()
        {
            blade = Blade.Swinging;
            bladeClock = 0.0f;
            chopAsked = false;
            Game2x4.PlayCue("HT004SWRD");
        }

        /// <summary>The blow: what the blade reaches now takes it; the stick's lands as a kick does (Level.ResolveKick), and cuts nothing.</summary>
        private void Land()
        {
            if (swingingStick)
            {
                Blows++;
                Trace("strikes with the stick at " + BladeAhead.X + ".." + BladeAhead.Right);
                return;
            }

            ChopSide = currentLookAt == PlayerLookAtOrientation.Right ? 1 : -1;
            ChopReach = BladeAhead;
            Chops++;
            Trace("chops at " + ChopReach.X + ".." + ChopReach.Right);
        }

        /// <summary>On guard, a step or a jump puts it back first.</summary>
        private void PutBack()
        {
            if (blade == Blade.Guard)
            {
                blade = Blade.Sheathing;
                bladeClock = 0.0f;
            }
        }

        /// <summary>The step of the chop t seconds into it; past the last when it is over.</summary>
        private static int ChopStep(float t)
        {
            float at = 0.0f;

            for (int i = 0; i < ChopSeconds.Length; i++)
            {
                at += ChopSeconds[i];

                if (t < at)
                {
                    return i;
                }
            }

            return ChopSeconds.Length;
        }

        /// <summary>The frame putting it back has reached, from the guard down to the hand off the hilt; below zero once it is in.</summary>
        private int SheatheFrame()
        {
            return GuardFrame - (int)(bladeClock / SheatheFrameSeconds);
        }

        /// <summary>The Machete row's frame now.</summary>
        private int BladeFrame()
        {
            switch (blade)
            {
                case Blade.Drawing:
                    return Math.Min(GuardFrame, (int)(bladeClock / DrawFrameSeconds));
                case Blade.Swinging:
                    return ChopFrames[Math.Min(ChopFrames.Length - 1, ChopStep(bladeClock))];
                case Blade.Sheathing:
                    return Math.Max(0, SheatheFrame());
                default:
                    return GuardFrame;
            }
        }

        /// <summary>Holds him where he stands while he draws, swings or puts it back; on guard a step or a jump takes it along in his fist.</summary>
        private bool HoldForMachete(InputState input)
        {
            if (!Wielding)
            {
                return false;
            }

            if (blade == Blade.Guard && (input.Held(Act.Left) || input.Held(Act.Right) || input.Held(Act.Jump)))
            {
                blade = Blade.Carried;
                return false;
            }

            movement = 0.0f;
            run = false;
            isJumping = false;
            Velocity.X = 0.0f;
            Steering = movement;
            return true;
        }
    }
}
