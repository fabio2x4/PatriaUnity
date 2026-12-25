using System;
using Microsoft.Xna.Framework;

namespace PMGuanabo2x4.Sprites
{
    /// <summary>Climbing a chain-link fence by its mesh, and going over its top rail to the far face (the FenceOver row), as in Inside.</summary>
    public partial class UserControlledSprite
    {
        /// <summary>The fence he is on, or null. While it is set the fence owns where he goes.</summary>
        public FenceObject OnFence { get; private set; }

        /// <summary>The face he is on: -1 its west face, 1 its east.</summary>
        private int fenceSide;

        /// <summary>Seconds into going over the top, or -1 while climbing.</summary>
        private float fenceOverFor = -1.0f;

        /// <summary>Up still held from the climb that took him over: let go before it takes him back.</summary>
        private bool fenceUpSpent;

        private const float FenceClimbSpeed = 120.0f;
        private const float FenceOverSeconds = 1.2f;

        /// <summary>How far from the mesh his body may be and still take it.</summary>
        private const int FenceReach = 16;

        //--- From tools/sprites/marti_poses.py: ClimbRope frame 0's hands on the rope's top (HAND_TOP), and the rail in every FenceOver frame (FENCE_X, FENCE_TOP).
        private const int FenceHandTop = 2;
        private const int FenceOverX = 70;
        private const int FenceOverTop = 52;

        /// <summary>How high his body rises over the rail at the middle of going over.</summary>
        private const float FenceOverLift = 40.0f;

        /// <summary>His body's top at the climb's top: the hands on the rail.</summary>
        private float FenceHighest { get { return OnFence.Top - FenceHandTop; } }

        private bool AtFenceTop { get { return OnFence != null && position.Y <= FenceHighest + 0.5f; } }

        /// <summary>Up beside a fence's mesh takes it: from the ground on a fresh press, in the air whenever.</summary>
        private bool TryTakeFence()
        {
            if (CurrentLevel == null || HeldStill || Sliding != null || climbCooldown > 0.0f || !Controls.Held(Act.Up) || (OnGround && !Pressed(Act.Up)))
            {
                return false;
            }

            FenceObject fence = CurrentLevel.FenceNear(CollisionRectangle, FenceReach);

            if (fence == null)
            {
                return false;
            }

            OnFence = fence;
            fenceSide = CollisionRectangle.Center.X < fence.LineX ? -1 : 1;
            fenceOverFor = -1.0f;
            fenceUpSpent = false;
            Velocity = Vector2.Zero;
            OnGround = false;
            jumpTime = 0.0f;
            jumpBufferRemaining = 0.0f;
            currentState = SpriteState.Jump;
            Face(-fenceSide);
            HoldOnFence(Math.Max(FenceHighest, position.Y), 0.0f);
            Trace("took " + (fence.Id ?? "the fence") + " on its " + (fenceSide < 0 ? "west" : "east") + " face");
            return true;
        }

        /// <summary>Puts his body beside the mesh on his face at a height, or that far across it toward the other face (0 to 1).</summary>
        private void HoldOnFence(float y, float across)
        {
            float half = (CollisionRight - CollisionLeft) * 0.5f;
            float off = half + 4.0f;
            float middle = OnFence.LineX + (fenceSide * off * (1.0f - (2.0f * across)));
            position = new Vector2(middle - half - (CollisionLeft - position.X), y);
        }

        private void ClimbFence(float elapsed)
        {
            //--- Always facing the mesh: the arrows steer the climb here, they do not turn him round.
            Face(-fenceSide);

            if (fenceOverFor >= 0.0f)
            {
                GoOverFence(elapsed);
                return;
            }

            bool up = Controls.Held(Act.Up);
            fenceUpSpent = fenceUpSpent && up;

            //--- The jump button lets go, away from the mesh.
            if (Pressed(Act.Leap))
            {
                LeaveFence(new Vector2(fenceSide * LeapOffSpeed, LeapOffLift));
                return;
            }

            //--- At the rail Up, or a push toward the far side, takes him over.
            int toward = -fenceSide;

            if (AtFenceTop && ((up && !fenceUpSpent) || Math.Sign(movement) == toward))
            {
                fenceOverFor = 0.0f;
                Trace("goes over " + (OnFence.Id ?? "the fence") + " to its " + (toward < 0 ? "west" : "east") + " face");
                return;
            }

            //--- Up or a push toward the mesh climbs up; Down or a push away from it (on with the way he was going once he is over) climbs down.
            bool climbing = (up && !fenceUpSpent) || Math.Sign(movement) == toward;
            bool away = Math.Sign(movement) == fenceSide;
            float dy = climbing ? -FenceClimbSpeed : Controls.Held(Act.Down) || away ? FenceClimbSpeed : 0.0f;
            float y = Math.Max(FenceHighest, position.Y + (dy * elapsed));
            float feet = y + (CollisionBottom - position.Y);
            bool atFoot = feet >= OnFence.Foot;

            if (atFoot)
            {
                y -= feet - OnFence.Foot;
            }

            HoldOnFence(y, 0.0f);

            //--- Down onto the ground, or a step away from the mesh there, and he stands.
            if (atFoot && dy > 0.0f)
            {
                LeaveFence(Vector2.Zero);
                return;
            }

            highestBottom = CollisionRectangle.Bottom;
            wasJumping = isJumping;
        }

        /// <summary>Over the rail, the row playing on its clock; his body rises over the top and comes down on the far face.</summary>
        private void GoOverFence(float elapsed)
        {
            fenceOverFor += elapsed;
            float k = Math.Min(1.0f, fenceOverFor / FenceOverSeconds);

            if (k >= 1.0f)
            {
                fenceSide = -fenceSide;
                fenceOverFor = -1.0f;
                fenceUpSpent = true;
                Face(-fenceSide);
                HoldOnFence(FenceHighest, 0.0f);
                Trace("is over " + (OnFence.Id ?? "the fence") + " on its " + (fenceSide < 0 ? "west" : "east") + " face");
                return;
            }

            float eased = k * k * (3.0f - (2.0f * k));
            HoldOnFence(FenceHighest - ((float)Math.Sin(Math.PI * k) * FenceOverLift), eased);
            highestBottom = CollisionRectangle.Bottom;
            wasJumping = isJumping;
        }

        private void LeaveFence(Vector2 velocity)
        {
            Trace("left " + (OnFence.Id ?? "the fence"));
            OnFence = null;
            fenceOverFor = -1.0f;
            climbCooldown = ClimbCooldown;
            Velocity = velocity;
            highestBottom = CollisionRectangle.Bottom;
            wasJumping = isJumping;
        }

        /// <summary>The FenceOver frame going over has reached.</summary>
        private int FenceOverFrame
        {
            get
            {
                int length = sheetStatesInfo[RowFor(SpriteState.FenceOver)].FrameLength;
                return Math.Min(length - 1, (int)(fenceOverFor / FenceOverSeconds * length));
            }
        }
    }
}
