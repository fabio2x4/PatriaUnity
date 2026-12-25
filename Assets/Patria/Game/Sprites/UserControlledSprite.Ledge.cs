using System;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Input;

namespace PMGuanabo2x4.Sprites
{
    /// <summary>The ledge catch: a jump that falls just short of a top takes hold of its edge, hangs a moment and pulls up.</summary>
    public partial class UserControlledSprite
    {
        private enum LedgeHold { None, Hanging, Pulling }

        private LedgeHold ledgeHold;
        private float ledgeClock;
        private float ledgeCooldown;
        private Vector2 ledgeFrom;
        private Vector2 ledgeTo;

        /// <summary>How far over his head his hands take an edge.</summary>
        public const int HandReach = 10;

        private const float HangSeconds = 0.15f;

        /// <summary>Each ClimbLedge frame of the pull up.</summary>
        private const float LedgeFrameSeconds = 0.07f;

        /// <summary>The ClimbLedge frame his body was already at when he caught the edge.</summary>
        private int ledgeStartFrame;

        /// <summary>The first frame of the pull, which is where the hang leaves off.</summary>
        private int PullFrom { get { return Math.Max(1, ledgeStartFrame); } }

        /// <summary>The ClimbLedge frame for where the hang or the pull has got to.</summary>
        private int LedgeFrame
        {
            get
            {
                return ledgeHold == LedgeHold.Hanging ? ledgeStartFrame
                    : Math.Min(LedgeTopY.Length - 1, PullFrom + (int)(ledgeClock / LedgeFrameSeconds));
            }
        }

        /// <summary>So letting go with Down does not catch the same edge on the way down.</summary>
        private const float LedgeCooldown = 0.35f;

        public bool OnLedge { get { return ledgeHold != LedgeHold.None; } }

        /// <summary>Takes hold if he is falling, pressing toward a top his hands can reach and his feet never cleared, and there is room to stand on it.</summary>
        private void TryCatchLedge()
        {
            if (CurrentLevel == null || ledgeCooldown > 0.0f || OnLedge || InWater || AttachedRope != null || HeldBy != null
                || Climbing != null || Gripped != null || Velocity.Y < 0.0f || highestBottom == int.MaxValue)
            {
                return;
            }

            int side = Math.Sign(movement);

            if (side == 0)
            {
                return;
            }

            Rectangle body = CollisionRectangle;
            int probe = side > 0 ? body.Right + 6 : body.Left - 6;
            float top;

            //--- By the hands: anywhere from just over his head down to his feet. A crate only from a real jump, or leaning on one to push it climbs it.
            if (!CurrentLevel.TryLedgeTop(probe, body.Top - HandReach, body.Bottom, out top, !OnGround))
            {
                return;
            }

            //--- A top his feet got above is one he lands on, not one he catches.
            if (highestBottom - top <= 0.0f)
            {
                return;
            }

            Rectangle stand = new Rectangle(side > 0 ? probe : probe - body.Width, (int)top - body.Height - 1, body.Width, body.Height);

            //--- Nor is the floor at the foot of a wall: standing on it beside the wall would put him inside the ground past it.
            if (!CurrentLevel.IsClear(stand) || CurrentLevel.IsUnderGround(stand))
            {
                return;
            }

            ledgeClock = 0.0f;
            ledgeFrom = position;
            ledgeTo = position + new Vector2(stand.X - body.X, stand.Y - body.Y);

            //--- Caught high on the edge he is already most of the way up, and does not drop to a full hang to start again.
            int last = LedgeTopY.Length - 1;
            float rise = ledgeFrom.Y - ledgeTo.Y;
            ledgeStartFrame = 0;

            for (int k = 1; k <= 3; k++)
            {
                if (Math.Abs(LedgeTopY[last] - LedgeTopY[k] - rise) < Math.Abs(LedgeTopY[last] - LedgeTopY[ledgeStartFrame] - rise))
                {
                    ledgeStartFrame = k;
                }
            }

            ledgeHold = ledgeStartFrame < 2 ? LedgeHold.Hanging : LedgeHold.Pulling;
            Velocity = Vector2.Zero;
            jumpTime = 0.0f;
            currentState = SpriteState.Jump;

            if (Game2x4.Trace != null)
            {
                Game2x4.Trace.WriteLine("    player caught a ledge at " + probe + "," + (int)top + ", " + (int)(highestBottom - top) + "px short, from frame " + ledgeStartFrame);
            }
        }

        /// <summary>True while the ledge owns him: a short hang, Down to let go, then the pull up onto the top.</summary>
        private bool UpdateLedge(float elapsed)
        {
            ledgeCooldown = Math.Max(0.0f, ledgeCooldown - elapsed);

            if (!OnLedge)
            {
                return false;
            }

            ledgeClock += elapsed;
            Velocity = Vector2.Zero;

            if (ledgeHold == LedgeHold.Hanging)
            {
                if (Controls.Held(Act.Down))
                {
                    ledgeHold = LedgeHold.None;
                    ledgeCooldown = LedgeCooldown;

                    if (Game2x4.Trace != null)
                    {
                        Game2x4.Trace.WriteLine("    player let go of the ledge");
                    }

                    return false;
                }

                if (ledgeClock >= HangSeconds)
                {
                    ledgeHold = LedgeHold.Pulling;
                    ledgeClock = 0.0f;
                }
            }
            else
            {
                //--- Up first, then over: a body rises past the edge before it can lean onto it.
                float t = MathHelper.Clamp(ledgeClock / ((LedgeTopY.Length - PullFrom) * LedgeFrameSeconds), 0.0f, 1.0f);
                float rise = Smooth(MathHelper.Clamp(t / 0.7f, 0.0f, 1.0f));
                float over = Smooth(MathHelper.Clamp((t - 0.4f) / 0.6f, 0.0f, 1.0f));

                position = new Vector2((float)Math.Round(MathHelper.Lerp(ledgeFrom.X, ledgeTo.X, over)), (float)Math.Round(MathHelper.Lerp(ledgeFrom.Y, ledgeTo.Y, rise)));

                if (t >= 1.0f)
                {
                    ledgeHold = LedgeHold.None;
                    OnGround = true;
                    currentState = SpriteState.Stand;
                    highestBottom = CollisionRectangle.Bottom;
                    previousBottom = CollisionRectangle.Bottom;

                    if (Game2x4.Trace != null)
                    {
                        Game2x4.Trace.WriteLine("    player pulled up onto the ledge at " + (int)position.X + "," + (int)position.Y);
                    }
                }
            }

            wasJumping = isJumping;
            TraceStep(ledgeHold == LedgeHold.Pulling ? "pulling up" : "on a ledge");
            return true;
        }

        private static float Smooth(float t)
        {
            return t * t * (3.0f - (2.0f * t));
        }
    }
}
