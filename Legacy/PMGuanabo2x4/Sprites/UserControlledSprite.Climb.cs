using System;
using Microsoft.Xna.Framework;

namespace PMGuanabo2x4.Sprites
{
    /// <summary>Going up and down: ledges he jumps up through and drops through, and vines and ladders he climbs.</summary>
    public partial class UserControlledSprite
    {
        private int oneWayFooting;
        private float dropThroughRemaining;
        private float climbCooldown;

        /// <summary>Long enough to fall clear of a ledge's top before it would catch him again.</summary>
        private const float DropThroughTime = 0.3f;

        /// <summary>Three whole pixels a frame: a speed that is not a whole number per frame is rounded down by the move.</summary>
        private const float ClimbSpeed = 180.0f;
        private const float ClimbSideSpeed = 110.0f;

        /// <summary>So the jump that let go of a vine does not take it again on the way past.</summary>
        private const float ClimbCooldown = 0.3f;

        private const float LeapOffSpeed = 170.0f;
        private const float LeapOffLift = -800.0f;
        private const float StepOffLift = -350.0f;

        /// <summary>His fists over his feet in the climb frames: on a wide tangle he hangs by them, so they are what stays among its roots.</summary>
        private const int HangGrip = 146;

        /// <summary>The vine or ladder he is on, or null. While it is set the climb owns where he goes.</summary>
        public ClimbableObject Climbing { get; private set; }

        /// <summary>Also climbing down a ladder that runs on below his feet: the ledge at its head or a gallery it passes does not stop him.</summary>
        public override bool DropsThroughOneWays
        {
            get
            {
                return dropThroughRemaining > 0.0f
                    || (Climbing != null && !Climbing.Wide && Controls.Held(Act.Down) && CollisionRectangle.Bottom < Climbing.CollisionRectangle.Bottom - LadderFoot);
            }
        }

        /// <summary>How far a ladder must run on below his feet for Down to take it, and where one-way floors catch him again.</summary>
        private const int LadderFoot = 24;

        /// <summary>A one-way ledge is holding him up this frame.</summary>
        public void NoteOneWayFooting()
        {
            oneWayFooting = 2;
        }

        private void DropThroughLedge()
        {
            dropThroughRemaining = DropThroughTime;
            isJumping = false;
            jumpBufferRemaining = 0.0f;
            OnGround = false;
            oneWayFooting = 0;

            //--- The press that dropped him is not a fresh one next frame, and the ledge he left is no coyote ground.
            wasJumping = true;
            coyoteRemaining = 0.0f;

            if (Game2x4.Trace != null)
            {
                Game2x4.Trace.WriteLine("    player dropped through a ledge at " + (int)position.X + "," + (int)position.Y);
            }
        }

        private bool Pressed(Act act)
        {
            return Controls.Now.Pressed(act, previousInput);
        }

        /// <summary>Up while in a climbable's reach takes it: in the air whenever, from the ground on a fresh press. A fresh Down standing at
        /// a ladder's head takes it going down, rather than crouching.</summary>
        private bool TryTakeClimbable(float elapsed)
        {
            climbCooldown = Math.Max(0.0f, climbCooldown - elapsed);
            bool up = Controls.Held(Act.Up) && (!OnGround || Pressed(Act.Up));
            bool down = !up && OnGround && Pressed(Act.Down);

            if (HeldStill || Sliding != null || CurrentLevel == null || climbCooldown > 0.0f || (!up && !down))
            {
                return false;
            }

            ClimbableObject vine = down ? LadderUnderfoot() : CurrentLevel.ClimbableAt(CollisionRectangle);

            if (vine == null)
            {
                return false;
            }

            Climbing = vine;
            Velocity = Vector2.Zero;
            OnGround = false;
            jumpTime = 0.0f;
            jumpBufferRemaining = 0.0f;
            currentState = SpriteState.Jump;

            if (Game2x4.Trace != null)
            {
                Game2x4.Trace.WriteLine("    player took " + (vine.Id ?? "a climbable") + " at " + (int)position.X + "," + (int)position.Y);
            }

            return true;
        }

        /// <summary>A ladder in reach running on below his feet, which Down takes instead of crouching; null when there is none.</summary>
        private ClimbableObject LadderUnderfoot()
        {
            ClimbableObject vine = CurrentLevel?.ClimbableAt(CollisionRectangle);
            return vine != null && !vine.Wide && vine.CollisionRectangle.Bottom >= CollisionRectangle.Bottom + LadderFoot ? vine : null;
        }

        private void Climb(float elapsed)
        {
            Rectangle volume = Climbing.CollisionRectangle;
            Rectangle body = CollisionRectangle;
            int side = Math.Sign(movement);

            //--- The jump button leaves it with a leap; Up is the climb, so it is not a jump here.
            if (Pressed(Act.Leap))
            {
                LeaveClimb(new Vector2(side * LeapOffSpeed, LeapOffLift));
                return;
            }

            float up = Controls.Held(Act.Up) ? -ClimbSpeed : Controls.Held(Act.Down) ? ClimbSpeed : 0.0f;

            //--- At the top his feet are level with it: a step to the side takes him off onto whatever is there.
            bool atTop = body.Bottom <= volume.Top + 3;

            if (atTop && side != 0 && !Climbing.Wide)
            {
                LeaveClimb(new Vector2(side * LeapOffSpeed, StepOffLift));
                return;
            }

            //--- A pixel inside the top, not level with it: a box that only touches does not overlap, and he would be let go.
            if (up < 0.0f && body.Bottom + (up * elapsed) < volume.Top + 1)
            {
                up = (volume.Top + 1 - body.Bottom) / elapsed;
            }

            //--- On a wide tangle he hangs by his hands, kept a little inside its top and bottom roots; Down past the lowest lets go.
            if (Climbing.Wide)
            {
                float grip = body.Bottom - HangGrip;
                float highest = volume.Top + 10.0f;
                float lowest = volume.Bottom - 12.0f;

                if (up > 0.0f && grip >= lowest)
                {
                    LeaveClimb(Vector2.Zero);
                    return;
                }

                up = grip < highest ? Math.Min(ClimbSpeed, (highest - grip) / elapsed)
                    : grip > lowest ? -Math.Min(ClimbSpeed, (grip - lowest) / elapsed)
                    : MathHelper.Clamp(up, (highest - grip) / elapsed, (lowest - grip) / elapsed);
            }

            int offCentre = (int)Math.Round(Climbing.CentreXAt(body.Center.Y)) - body.Center.X;
            float across = Climbing.Wide ? side * ClimbSideSpeed : Math.Abs(offCentre) <= 3 ? 0.0f : offCentre * 8.0f;

            if (side != 0)
            {
                currentLookAt = side > 0 ? PlayerLookAtOrientation.Right : PlayerLookAtOrientation.Left;
            }

            Velocity = new Vector2(across, up);
            MoveAndCollide(elapsed);

            //--- Taken going down from a solid floor beside its head: he is drawn across onto it before that floor can end the climb.
            bool ontoIt = !Climbing.Wide && up > 0.0f && Math.Abs(offCentre) > 3 && CollisionRectangle.Bottom < volume.Bottom - LadderFoot;

            //--- Climbed down onto the ground, or off the bottom or the side of it.
            if ((ContactBelow && up > 0.0f && !ontoIt) || !CollisionRectangle.Intersects(volume))
            {
                LeaveClimb(Vector2.Zero);
                return;
            }

            highestBottom = CollisionRectangle.Bottom;
            wasJumping = isJumping;
            TraceStep("climbing");
        }

        /// <summary>Knocked off whatever he is climbing, flung at that speed: a bite on the web.</summary>
        public void ThrowOffClimb(Vector2 velocity)
        {
            if (Climbing != null)
            {
                Game2x4.Trace?.WriteLine("    player is thrown off " + (Climbing.Id ?? "a climbable") + " at " + (int)position.X + "," + (int)position.Y);
                LeaveClimb(velocity);
            }
        }

        private void LeaveClimb(Vector2 velocity)
        {
            if (Game2x4.Trace != null)
            {
                Game2x4.Trace.WriteLine("    player left " + (Climbing.Id ?? "a climbable") + " at " + (int)position.X + "," + (int)position.Y);
            }

            Climbing = null;
            climbCooldown = ClimbCooldown;
            Velocity = velocity;
            highestBottom = CollisionRectangle.Bottom;
            wasJumping = isJumping;
        }
    }
}
