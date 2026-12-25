using System;
using Microsoft.Xna.Framework;

namespace PMGuanabo2x4
{
    /// <summary>The pulling half of a crate: held with the reach key, it follows him as he backs away, so a crate shoved into a corner is never lost.</summary>
    public partial class PushableObject
    {
        /// <summary>How far from the crate's face his hands may be and still take hold.</summary>
        private const int GripReach = 8;

        /// <summary>Most a pull may move the crate in one frame, so a lost frame cannot fling it.</summary>
        private const int MaxPullStep = 12;

        /// <summary>Gap between his body and the crate when he took hold, which the pull keeps.</summary>
        private int gripGap;

        /// <summary>True if a body of this kind can be taken hold of at all: a float is swum, a hung thing is out of reach. A round one is dragged like a crate, or one rolled into a corner is lost.</summary>
        private bool Grippable { get { return !floats && !hanging && !Broken && !Hidden; } }

        /// <summary>Takes or keeps hold while he reaches for it beside it on the ground, follows him while he backs away, and lets go otherwise.</summary>
        private void UpdateGrip()
        {
            if (Player == null)
            {
                return;
            }

            bool holding = ReferenceEquals(Player.Gripped, this);

            if (!Grippable || !Player.IsReachingOut || !Player.OnGround || Player.HeldBy != null || Player.AttachedRope != null)
            {
                if (holding)
                {
                    LetGo();
                }

                return;
            }

            Rectangle mine = CollisionRectangle;
            Rectangle body = Player.CollisionRectangle;

            if (!holding)
            {
                if (Player.Gripped != null || !TryReach(mine, body))
                {
                    return;
                }

                holding = true;
            }

            int side = Player.GripSide;
            int delta = side > 0 ? (body.Right + gripGap) - mine.Left : (body.Left - gripGap) - mine.Right;

            //--- Only a pull is ours to do; walking into it is a shove and the push path already answers it.
            if (delta * side >= 0)
            {
                return;
            }

            //--- Further than a pull can account for: he has been knocked or carried away from it, not walked.
            if (Math.Abs(delta) > MaxPullStep)
            {
                LetGo();
                return;
            }

            float target = position.X + delta;

            if (maxX > minX)
            {
                target = MathHelper.Clamp(target, minX, maxX);
            }

            if (target == position.X || IsBlocked(target))
            {
                LetGo();
                return;
            }

            if (isRoller)
            {
                Turn(target - position.X);
            }

            position.X = target;

            if (stepUp > 0)
            {
                position.Y -= stepUp;
                fallSpeed = 0.0f;
            }
        }

        /// <summary>True when his hands are at the crate's face on the side he is looking, and he takes hold.</summary>
        private bool TryReach(Rectangle mine, Rectangle body)
        {
            //--- Hands, not feet: the crate must stand beside his body, not under it or over his head.
            if (body.Bottom <= mine.Top + StepHeight || body.Top >= mine.Bottom)
            {
                return false;
            }

            //--- Whichever side it touches, not the side he faces: A and a direction pressed together turn him round first.
            int right = mine.Left - body.Right;
            int left = body.Left - mine.Right;
            int side = right >= -2 && right <= GripReach ? 1 : left >= -2 && left <= GripReach ? -1 : 0;

            if (side == 0)
            {
                return false;
            }

            int gap = side > 0 ? right : left;

            gripGap = Math.Max(0, gap);
            Player.Grip(this, side);

            if (Game2x4.Trace != null)
            {
                Game2x4.Trace.WriteLine("    player took hold of " + (Id ?? "a crate") + " at " + ((int)position.X) + "," + ((int)position.Y));
            }

            return true;
        }

        private void LetGo()
        {
            Player.LetGo();

            if (Game2x4.Trace != null)
            {
                Game2x4.Trace.WriteLine("    player let go of " + (Id ?? "a crate") + " at " + ((int)position.X) + "," + ((int)position.Y));
            }
        }
    }
}
