using System;
using Microsoft.Xna.Framework;

namespace PMGuanabo2x4.Sprites
{
    /// <summary>Pulling planks off with strain, kneeling at them, and going back on his seat when one gives; and leaning on a ladder to push it over.</summary>
    public partial class UserControlledSprite
    {
        /// <summary>The kneeling Crouch frames he pulls in, rocking between them, and where his hands are in each.</summary>
        private static readonly int[] PryFrames = { 1, 2 };
        private static readonly int[] PryHandsX = { 91, 94 };

        /// <summary>One heave, there and back, and how far back he leans into it, in radians.</summary>
        private const float PrySeconds = 0.7f;
        private const float PryLean = 0.11f;

        /// <summary>How long he sits where he went down when a plank gave, and how hard it threw him.</summary>
        private const float SitBackSeconds = 0.75f;
        private const float SitBackThrow = 1800.0f;

        /// <summary>The sitting frame of the LieDown row.</summary>
        private const int SitFrame = 2;

        private int prySide;
        private float pryClock;

        /// <summary>Seconds left of a heave at a use spot (Heave), held there until it is done; negative otherwise.</summary>
        private float heaveFor = -1.0f;
        private float sitBackFor = -1.0f;

        /// <summary>The boards he is pulling at, or null.</summary>
        public StillObject PryingAt { get; private set; }

        /// <summary>The ladder he is pushing over, or null.</summary>
        public ClimbableObject PushingOver { get; private set; }

        /// <summary>Free to take hold of something to pull or push: standing on his own feet and not already busy.</summary>
        public bool FreeToPry
        {
            get
            {
                return Climbing == null && AttachedRope == null && !OnLedge && HeldBy == null && Gripped == null && !LyingDown && !InWater && Sliding == null
                    && !Crouched && risingFor < 0.0f && sitBackFor < 0.0f && !Dying && FreeToAct;
            }
        }

        private bool HeldStill { get { return PryingAt != null || PushingOver != null || sitBackFor >= 0.0f || Exerting; } }

        public void Pry(StillObject boards, int side)
        {
            if (PryingAt == null)
            {
                pryClock = 0.0f;
                Trace("takes hold of " + (boards.Id ?? "the boards"));
            }

            PryingAt = boards;
            prySide = side;
            Face(side);
        }

        public void StopPrying()
        {
            PryingAt = null;
        }

        /// <summary>Kneels him with his hands on the near end of a thing and heaves at it for those seconds: a boat turned over.</summary>
        public void Heave(StillObject thing, int side, float seconds)
        {
            Rectangle face = thing.CollisionRectangle;
            float knee = side > 0 ? face.Left - PryHandsX[0] + CrouchMiddleX : face.Right + PryHandsX[0] - CrouchMiddleX;
            position.X += knee - CollisionRectangle.Center.X;
            Velocity.X = 0.0f;
            movement = 0.0f;
            Pry(thing, side);
            heaveFor = seconds;
            Trace("heaves at " + (thing.Id ?? "it") + " for " + seconds + "s");
        }

        /// <summary>The side to step back in toward this update, set by boards he kept hold of through a sit-back; 0 otherwise.</summary>
        private int stepIn;

        public void StepBackIn(int side)
        {
            stepIn = side;
        }

        /// <summary>A plank gave: back on his seat, away from it, for a moment.</summary>
        public void SitBack(int side)
        {
            PryingAt = null;
            sitBackFor = 0.0f;
            prySide = side;
            Velocity.X = -side * SitBackThrow;
            Trace("goes back on his seat");
        }

        public void PushOver(ClimbableObject ladder, int side)
        {
            if (PushingOver == null)
            {
                Trace("leans on " + (ladder.Id ?? "the ladder"));
            }

            PushingOver = ladder;
            Face(side);
        }

        public void StopPushingOver()
        {
            PushingOver = null;
        }

        /// <summary>Kneeling at the planks and heaving, sitting where one threw him, or leaning on the ladder; false otherwise.</summary>
        private bool PoseHeaving(float elapsed, float movedX)
        {
            if (sitBackFor >= 0.0f)
            {
                sitBackFor += elapsed;

                if (sitBackFor < SitBackSeconds || !OnGround)
                {
                    Pose(SpriteState.LieDown, SitFrame);
                    return true;
                }

                //--- Up through the kneel, as from a crouch.
                sitBackFor = -1.0f;
                risingFrom = 2;
                risingFor = 0.0f;
                return false;
            }

            if (heaveFor >= 0.0f)
            {
                heaveFor -= elapsed;
                if (heaveFor < 0.0f)
                {
                    StopPrying();
                }
            }

            if (PryingAt != null && Has(SpriteState.Crouch))
            {
                pryClock += elapsed;
                int k = (int)(pryClock / (PrySeconds * 0.5f)) % PryFrames.Length;
                Pose(SpriteState.Crouch, PryFrames[k]);
                return true;
            }

            if (PushingOver != null && Has(SpriteState.Strain))
            {
                strainClock += elapsed;
                Pose(SpriteState.Strain, Cycle(strainClock, StrainFrameSeconds, SpriteState.Strain));
                return true;
            }

            return false;
        }

        /// <summary>His hands on the planks' face, leaning back into the heave about his knee.</summary>
        private bool PlaceHeaving(ref Vector2 at, ref float turn, ref Vector2 origin)
        {
            bool flipped = Flipped;

            if (PryingAt != null && currentState == SpriteState.Crouch)
            {
                Rectangle face = PryingAt.CollisionRectangle;
                int k = Math.Max(0, Array.IndexOf(PryFrames, drivenFrame));
                int hands = PryHandsX[k];
                float heave = 0.5f - (0.5f * (float)Math.Cos(pryClock * MathHelper.TwoPi / PrySeconds));
                float knee = flipped ? face.Right + hands - CrouchMiddleX : face.Left - hands + CrouchMiddleX;

                origin = new Vector2(flipped ? artWidth - CrouchMiddleX : CrouchMiddleX, SlideFeetY);
                at = new Vector2((float)Math.Round(knee), DrawPosition.Y + SlideFeetY);
                turn = (flipped ? 1.0f : -1.0f) * PryLean * heave;
                return true;
            }

            if (PushingOver != null && currentState == SpriteState.Strain)
            {
                //--- Hands flat on the ladder where his hands are, the frame laid out as a push.
                float rail = PushingOver.CentreXAt(CollisionRectangle.Top + 50);
                at.X = (float)Math.Round(flipped ? rail + 6 - (artWidth - PushHandsX) : rail - 6 - PushHandsX);
                return true;
            }

            return false;
        }
    }
}
