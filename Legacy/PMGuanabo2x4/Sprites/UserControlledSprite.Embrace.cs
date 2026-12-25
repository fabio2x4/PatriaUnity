using System;

namespace PMGuanabo2x4.Sprites
{
    /// <summary>The Embrace row's timing, the same for him and for the leader he embraces, so the two arms meet together.</summary>
    public static class Embraces
    {
        /// <summary>Each frame of the reach and the pats, and each frame of letting go.</summary>
        private const float InSeconds = 0.13f, OutSeconds = 0.1f;

        /// <summary>The frame before the pats: letting go plays back from it.</summary>
        private const int Reached = 4;

        /// <summary>The frame of the row at t seconds into an embrace of all those seconds: in, held on its last frame, then let go.</summary>
        public static int Frame(float t, float seconds, int frames)
        {
            float outFrom = seconds - ((Reached + 1) * OutSeconds);

            if (t >= outFrom)
            {
                return Math.Max(0, Reached - (int)((t - outFrom) / OutSeconds));
            }

            return Math.Min(frames - 1, (int)(t / InSeconds));
        }
    }

    /// <summary>An embrace (L5, 15 April: "Lo abrazo. Me abrazan todos."): put where he stands to it, he plays the Embrace row and holds it,
    /// lets go, and is his own again.</summary>
    public partial class UserControlledSprite
    {
        /// <summary>The column of the Embrace row over his middle (tools/sprites/marti_poses.py EMBRACE_HIP).</summary>
        private const int EmbraceHipX = 44;

        private float embraceClock = -1.0f;
        private float embraceSeconds;

        /// <summary>True while he is in an embrace: nothing he presses moves him.</summary>
        public bool Embracing { get { return embraceClock >= 0.0f; } }

        /// <summary>Puts his middle at x facing side, and holds him in the embrace for those seconds.</summary>
        public void Embrace(float seconds, float x, int side)
        {
            position.X += x - CollisionRectangle.Center.X;
            Velocity.X = 0.0f;
            movement = 0.0f;
            Face(side);
            embraceClock = 0.0f;
            embraceSeconds = seconds;
            Trace("embraces");
        }

        private void PoseEmbracing(float elapsed)
        {
            embraceClock += elapsed;

            if (embraceClock >= embraceSeconds)
            {
                embraceClock = -1.0f;
                return;
            }

            if (Has(SpriteState.Embrace))
            {
                Pose(SpriteState.Embrace, Embraces.Frame(embraceClock, embraceSeconds, sheetStatesInfo[RowFor(SpriteState.Embrace)].FrameLength));
            }
            else
            {
                Pose(SpriteState.Stand, 0);
            }
        }
    }
}
