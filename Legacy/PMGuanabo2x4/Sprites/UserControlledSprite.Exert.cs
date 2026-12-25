using System;
using Microsoft.Xna.Framework;

namespace PMGuanabo2x4.Sprites
{
    /// <summary>Hauling on a lever: up to its knob, leaning back on it until it gives, down with it, and letting go (the ExertForce row).</summary>
    public partial class UserControlledSprite
    {
        /// <summary>His middle, and his hands on the knob, in the ExertForce row (marti_poses EXERT_MIDDLE, EXERT_KNOB).</summary>
        private const int ExertMiddleX = 40;
        private const int ExertKnobX = 102;

        /// <summary>Seconds of the reach and of the grip, of each rock of the strain, of each step down with the lever, and of letting go.</summary>
        private const float ExertReach = 0.14f;
        private const float ExertStrain = 0.12f;
        private const float ExertSweep = 0.12f;
        private const float ExertRelease = 0.18f;

        /// <summary>His walk to where his hands close on the knob, in px a second.</summary>
        private const float ExertWalkSpeed = 160.0f;

        /// <summary>Seconds since he took hold, negative when he is not hauling; and when the lever gives (its use spot's Exert).</summary>
        private float exertClock = -1.0f;
        private float exertGives;

        /// <summary>Where his middle stands at the lever, whether he is still walking there, and the side he faces there.</summary>
        private float exertMiddle;
        private bool exertWalking;
        private int exertSide;

        public bool Exerting
        {
            get { return exertClock >= 0.0f; }
        }

        /// <summary>How far down he has the lever: rocked a little in the strain, down with the steps of its giving, 1 there until he lets go.</summary>
        public float LeverThrow
        {
            get
            {
                if (exertClock < ExertReach * 2.0f)
                {
                    return 0.0f;
                }

                float down = MathHelper.Clamp((exertClock - (exertGives - (ExertSweep * 1.5f))) / (ExertSweep * 2.0f), 0.0f, 1.0f);
                return Math.Max(down, 0.03f + (0.03f * (float)Math.Sin((exertClock - (ExertReach * 2.0f)) * MathHelper.Pi / ExertStrain)));
            }
        }

        /// <summary>Walks him to where his hands close on the knob facing it, and starts the haul; the lever gives those seconds after the use.</summary>
        public void Exert(Vector2 knob, int side, float seconds)
        {
            float middle = knob.X - (side * (ExertKnobX - ExertMiddleX));
            float walk = middle - (position.X + (bodyWidth / 2.0f));
            exertMiddle = (float)Math.Round(middle);
            exertWalking = true;
            exertSide = side;
            Velocity.X = 0.0f;
            movement = 0.0f;
            exertClock = 0.0f;
            exertGives = Math.Max(seconds - (Math.Abs(walk) / ExertWalkSpeed), (ExertReach * 2.0f) + ExertSweep);
            Trace("hauls on the lever at " + (int)knob.X + "," + (int)knob.Y + " for " + seconds + "s");
        }

        /// <summary>0 reaching, 1 closing on the knob, 2 and 3 the strain rocked, 4 to 6 down with the lever as it gives, 7 letting go.</summary>
        private int ExertFrame()
        {
            float t = exertClock;

            if (t < ExertReach)
            {
                return 0;
            }

            if (t < ExertReach * 2.0f)
            {
                return 1;
            }

            if (t < exertGives - ExertSweep)
            {
                return 2 + ((int)((t - (ExertReach * 2.0f)) / ExertStrain) % 2);
            }

            if (t < exertGives + ExertSweep)
            {
                return t < exertGives ? 4 : 5;
            }

            return t < exertGives + (ExertSweep * 2.0f) ? 6 : 7;
        }

        private bool PoseExerting(float elapsed)
        {
            if (exertClock < 0.0f)
            {
                return false;
            }

            float left = exertMiddle - (position.X + (bodyWidth / 2.0f));

            if (exertWalking && left != 0.0f)
            {
                float step = Math.Sign(left) * Math.Min(Math.Abs(left), ExertWalkSpeed * elapsed);
                position.X += step;
                walkPhase += Math.Abs(step);
                Face(Math.Sign(step));
                Pose(SpriteState.Walk, Cycle(walkPhase, WalkStride, SpriteState.Walk));
                return true;
            }

            exertWalking = false;
            Face(exertSide);
            exertClock += elapsed;

            if (exertClock >= exertGives + (ExertSweep * 2.0f) + ExertRelease || !Has(SpriteState.ExertForce))
            {
                exertClock = -1.0f;
                return false;
            }

            Pose(SpriteState.ExertForce, ExertFrame());
            return true;
        }

        /// <summary>The row laid out about his middle, so the hands stay on the knob he was stood at.</summary>
        private bool PlaceExerting(ref Vector2 at)
        {
            if (exertClock < 0.0f || currentState != SpriteState.ExertForce)
            {
                return false;
            }

            float middle = position.X + (bodyWidth / 2.0f);
            at.X = (float)Math.Round(middle - (Flipped ? artWidth - ExertMiddleX : ExertMiddleX));
            return true;
        }
    }
}
