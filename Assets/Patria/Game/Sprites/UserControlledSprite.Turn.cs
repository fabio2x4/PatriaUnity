using System;
using Microsoft.Xna.Framework.Graphics;

namespace PMGuanabo2x4.Sprites
{
    /// <summary>Coming round to face the other way through the front view, on a sheet with a Turn row (Maceo's, 2026-12-22).</summary>
    public partial class UserControlledSprite
    {
        /// <summary>Each Turn frame: three-quarter, front, the other three-quarter.</summary>
        private const float TurnFrameSeconds = 0.06f;

        /// <summary>Seconds into the turn he is making; below zero when he is not turning.</summary>
        private float turnClock = -1.0f;

        /// <summary>True for a turn from facing right to facing left, the way the row is drawn; the other way plays it backwards.</summary>
        private bool turnToLeft;

        private float TurnSeconds
        {
            get { return sheetStatesInfo[RowFor(SpriteState.Turn)].FrameLength * TurnFrameSeconds; }
        }

        /// <summary>Called as he comes to face the other way: on foot, walking or standing with empty hands, he is shown turning.</summary>
        private void StartTurn(bool toLeft)
        {
            bool onFoot = OnGround && !run && !InWater && (currentState == SpriteState.Stand || currentState == SpriteState.Walk || currentState == SpriteState.Turn);

            if (!onFoot || !Has(SpriteState.Turn) || Held != null || blade != Blade.Sheathed)
            {
                turnClock = -1.0f;
                return;
            }

            //--- Turned back before he was round: the turn runs back from where it had got to.
            turnClock = turnClock >= 0.0f && toLeft != turnToLeft ? Math.Max(0.0f, TurnSeconds - turnClock) : 0.0f;
            turnToLeft = toLeft;
        }

        /// <summary>Poses him in the turn while it lasts; once round, or off his feet, he goes back to his walk or stand.</summary>
        private bool PoseTurning(float elapsed)
        {
            if (turnClock < 0.0f)
            {
                return false;
            }

            if (!OnGround || run || InWater || turnClock >= TurnSeconds || !Has(SpriteState.Turn))
            {
                turnClock = -1.0f;

                if (currentState == SpriteState.Turn)
                {
                    currentState = movement != 0.0f ? SpriteState.Walk : SpriteState.Stand;
                }

                return false;
            }

            int length = sheetStatesInfo[RowFor(SpriteState.Turn)].FrameLength;
            int step = Math.Min(length - 1, (int)(turnClock / TurnFrameSeconds));
            turnClock += elapsed;
            Pose(SpriteState.Turn, turnToLeft ? step : length - 1 - step);
            return true;
        }

        /// <summary>The mirror his frame is drawn with: none through the turn, whose row runs from facing right to facing left.</summary>
        private SpriteEffects ShownFlip
        {
            get { return currentState == SpriteState.Turn ? SpriteEffects.None : FlipSpriteEffect; }
        }
    }
}
