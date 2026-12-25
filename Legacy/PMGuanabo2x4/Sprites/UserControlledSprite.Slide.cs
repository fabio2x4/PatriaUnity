using System;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;

namespace PMGuanabo2x4.Sprites
{
    /// <summary>Down a chute on his seat, feet first: the ground's own slope takes him, faster as he goes; a jump leaves it, level ground stands him up.</summary>
    public partial class UserControlledSprite
    {
        private const float DefaultChuteSpeed = 520.0f;
        private const float DefaultChuteSteep = 14.0f;

        /// <summary>How fast he gathers speed on the chute at its steepest; less where it is gentler.</summary>
        private const float SlideAcceleration = 900.0f;

        /// <summary>Under this the ground is level enough to stand up on, and he does once he has been on it this long.</summary>
        private const float SlideLevelDegrees = 7.0f;
        private const float SlideOutSeconds = 0.1f;

        /// <summary>The first frame, the drop onto his seat, held this long; then the row by ground covered.</summary>
        private const float SlideDropSeconds = 0.14f;
        private const float SlideStride = 34.0f;

        /// <summary>The hip he sits on in every Slide frame (SheetSplice SlideRow), and his feet's line.</summary>
        private const int SlideHipX = 44;
        private const int SlideFeetY = 157;

        /// <summary>The chute he is going down, or null.</summary>
        public ChuteModel Sliding { get; private set; }

        private int slideSide;
        private float slideSpeed;
        private float slideLevelFor;
        private float slideFor;
        private float slidePhase;
        private float slideTurn;
        private float slideTurnWanted;

        /// <summary>Takes a chute, keeps him on it, or lets him off it; true while he is on it. Runs before his own walking is worked out.</summary>
        private bool UpdateSlide(float elapsed)
        {
            ChuteModel chute = CurrentLevel?.ChuteAt(CollisionRectangle.Center.X);
            float fall = 0.0f;
            bool slope = OnGround && CurrentLevel != null && CurrentLevel.GroundSlopeAt(CollisionRectangle.Center.X, CollisionRectangle.Bottom, out fall);
            float degrees = MathHelper.ToDegrees((float)Math.Atan(Math.Abs(fall)));

            if (Sliding == null)
            {
                bool free = Climbing == null && AttachedRope == null && !OnLedge && HeldBy == null && !LyingDown && !InWater && !Dying;

                if (chute == null || !free || !slope || degrees < (chute.Steep > 0.0f ? chute.Steep : DefaultChuteSteep)
                    || (chute.Side != 0 && Math.Sign(fall) != chute.Side))
                {
                    return false;
                }

                StartSlide(chute, Math.Sign(fall));
            }

            //--- A jump off it, or out of its span: off it, with the speed he had.
            if (chute != Sliding || (!OnGround && Velocity.Y < 0.0f && jumpTime > 0.0f))
            {
                EndSlide(false);
                return false;
            }

            if (slope)
            {
                slideTurnWanted = (float)Math.Atan(fall);
                //--- Level, or rising the way he goes: the chute has run out under him.
                bool level = degrees < SlideLevelDegrees || (Sliding.Side != 0 && Math.Sign(fall) != Sliding.Side);
                slideLevelFor = level ? slideLevelFor + elapsed : 0.0f;

                if (slideLevelFor >= SlideOutSeconds)
                {
                    EndSlide(true);
                    return false;
                }

                //--- Gone up it the wrong way, he is turned round and taken down.
                int down = Math.Sign(fall);
                if (Sliding.Side == 0 && down != 0 && down != slideSide && degrees >= SlideLevelDegrees)
                {
                    slideSide = down;
                    slideSpeed = 0.0f;
                    Face(down);
                }

                //--- Steeper is faster.
                float pull = MathHelper.Clamp(degrees / 35.0f, 0.2f, 1.0f);
                slideSpeed = Math.Min(Sliding.Speed > 0.0f ? Sliding.Speed : DefaultChuteSpeed, slideSpeed + (SlideAcceleration * pull * elapsed));
            }

            slideFor += elapsed;
            slideTurn = MathHelper.Lerp(slideTurn, OnGround ? slideTurnWanted : slideTurnWanted * 0.5f, Math.Min(1.0f, elapsed * 10.0f));
            return true;
        }

        private void StartSlide(ChuteModel chute, int side)
        {
            Sliding = chute;
            slideSide = side;
            slideSpeed = Math.Max(0.0f, Velocity.X * side);
            slideLevelFor = 0.0f;
            slideFor = 0.0f;
            slideTurn = 0.0f;
            Crouched = false;
            risingFor = -1.0f;
            Gripped = null;
            Headroom = CrouchHeadroom;
            Face(side);
            Trace("sits down to slide " + (side > 0 ? "east" : "west"));

            if (!string.IsNullOrWhiteSpace(chute.Starts))
            {
                CurrentLevel.Events.Publish(chute.Starts);
            }
        }

        /// <summary>Off the chute: on his feet if there is room over him, crouched if not. Run out keeps some of the speed.</summary>
        private void EndSlide(bool runOut)
        {
            ChuteModel was = Sliding;
            Sliding = null;
            Velocity.X = slideSide * slideSpeed * (runOut ? 0.6f : 1.0f);
            slideSpeed = 0.0f;

            if (CanStand())
            {
                Headroom = 0;
            }
            else
            {
                Crouched = true;
                crouchedFor = CrouchLength * CrouchFrameSeconds;
            }

            currentState = OnGround ? SpriteState.Run : SpriteState.Jump;
            forceReadFrame = true;
            Trace(runOut ? "slides out onto his feet" : "leaves the chute");

            if (runOut && !string.IsNullOrWhiteSpace(was.Ends))
            {
                CurrentLevel.Events.Publish(was.Ends);
            }
        }

        /// <summary>His speed along x on the chute this frame, in place of walking and drag.</summary>
        private float SlideVelocityX
        {
            get { return slideSide * slideSpeed; }
        }

        private void Face(int side)
        {
            currentLookAt = side < 0 ? PlayerLookAtOrientation.Left : PlayerLookAtOrientation.Right;
            FlipSpriteEffect = side < 0 ? SpriteEffects.FlipHorizontally : SpriteEffects.None;
        }

        /// <summary>The drop onto his seat, then the row by ground covered.</summary>
        private void PoseSliding(float movedX)
        {
            slidePhase += Math.Abs(movedX);
            int length = sheetStatesInfo[RowFor(SpriteState.Slide)].FrameLength;
            int frame = slideFor < SlideDropSeconds || length < 2 ? 0 : 1 + ((int)(slidePhase / SlideStride) % (length - 1));
            Pose(SpriteState.Slide, frame);
        }

        /// <summary>Seated on the chute at his middle, turned to its slope about his hip.</summary>
        private void PlaceSliding(ref Vector2 at, ref float turn, ref Vector2 origin)
        {
            at = new Vector2((float)Math.Round(position.X + (bodyWidth / 2.0f)), DrawPosition.Y + SlideFeetY);
            origin = new Vector2(Flipped ? artWidth - SlideHipX : SlideHipX, SlideFeetY);
            turn = slideTurn;
        }
    }
}
