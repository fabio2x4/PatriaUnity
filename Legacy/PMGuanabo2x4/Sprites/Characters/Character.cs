using Microsoft.Xna.Framework;

using PMGuanabo2x4.Models;

namespace PMGuanabo2x4.Sprites.Characters
{
    public class Character
    {
        public Character()
        {
            this.TextureName = string.Empty;
            this.AttackCueName = string.Empty;
            this.DieCueName = string.Empty;
            this.JumpCueName = string.Empty;
            this.TakeHitCueName = string.Empty;
            this.ThrowLowCueName = string.Empty;
            this.ActionCueName = string.Empty;
        }

        /// <summary>Dumps this actor's state and its brain's choice to the Q console. Authored per character.</summary>
        public bool IsForDebug { get; set; }

        public string TextureName { get; set; }
        public Point FrameSize { get; set; }
        public Point SheetSize { get; set; }
        public float Scale { get; set; }
        public Intent Intent { get; set; }
        public int MillisecondsPerFrame { get; set; }
        public string TakeHitCueName { get; set; }
        public string JumpCueName { get; set; }
        public string AttackCueName { get; set; }
        public string DieCueName { get; set; }
        public string ThrowLowCueName { get; set; }
        public string ActionCueName { get; set; }
        public int MaxBlood { get; set; }

        /// <summary>Pixels per second. Zero takes the level's random walker speed, which is far slower than the player.</summary>
        public float Speed { get; set; }

        /// <summary>True keeps it at the altitude it was authored at: gravity never touches it.</summary>
        public bool Flies { get; set; }

        /// <summary>
        /// False lets it share space with the player instead of shoving him out of its body. An
        /// attacker that has to stay outside the player can never look like it touched him.
        /// </summary>
        public bool Solid { get; set; } = true;

        /// <summary>Where it sits in the draw order. Smaller is nearer the camera; the player is 0.02, so an actor at 0.03 passes behind him.</summary>
        public float DrawDepth { get; set; } = 0.03f;

        /// <summary>Behaviour as data. Null gives the default evolved-foe brain, so existing characters are unchanged.</summary>
        public BrainModel Brain { get; set; }
    }
}
