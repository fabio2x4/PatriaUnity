using System;
using System.Linq;
using Microsoft.Xna.Framework;
using PMGuanabo2x4.Models;

namespace PMGuanabo2x4.Sprites
{
    public partial class UserControlledSprite
    {
        /// <summary>How far his standing drawing reaches from his middle, over all its frames, taken alike both ways he faces; 0 when the sheet has no Span.</summary>
        private float standReach;

        /// <summary>Reads the Stand row's Span, so bodies meet his drawing rather than the cell's empty sides.</summary>
        private void MeasureStanding()
        {
            SpriteSheetState stand = sheetStatesInfo.FirstOrDefault(r => r.State == SpriteState.Stand && r.Carry == null);

            if (stand.Span == null || stand.Span.Length == 0)
            {
                return;
            }

            float middle = stand.FrameWidth * 0.5f;
            //--- The nearer side: what reaches further is a thin tail behind him (Gómez's scabbard), and the same either way, a turn beside a crate never shoves it.
            standReach = Math.Min(middle - stand.Span.Min(s => s[0]), stand.Span.Max(s => s[1]) - middle);
        }

        /// <summary>True in the poses his box is far wider than his body (lying, crawling, swimming, hanging, riding): those keep the whole box.</summary>
        private bool Sprawled
        {
            get
            {
                return Mounted || AttachedRope != null || InWater || currentState == SpriteState.Crawl || currentState == SpriteState.LieDown
                    || currentState == SpriteState.Slide || currentState == SpriteState.Swim || currentState == SpriteState.Tread
                    || currentState == SpriteState.ClimbRope || currentState == SpriteState.SwingRope || currentState == SpriteState.Wheel;
            }
        }

        /// <summary>His box narrowed to the columns his standing drawing fills, which is what a body he walks into meets (Fabio, 2026-12-15: the log in L1).</summary>
        public override Rectangle ContactRectangle
        {
            get
            {
                Rectangle box = CollisionRectangle;

                if (standReach <= 0.0f || Sprawled)
                {
                    return box;
                }

                float middle = position.X + (bodyWidth * 0.5f * scale);
                int left = (int)Math.Floor(middle - (standReach * scale));
                int right = (int)Math.Ceiling(middle + (standReach * scale));

                left = Math.Max(box.Left, left);
                right = Math.Min(box.Right, right);
                return right - left < 8 ? box : new Rectangle(left, box.Top, right - left, box.Height);
            }
        }

        private int contactTick;

        /// <summary>His drawn columns this frame in the world, from the row's Span; false for a turned pose or a sheet without Span.</summary>
        public bool DrawnColumns(out float left, out float right)
        {
            left = right = 0.0f;
            int[][] span = currentFrame.Y >= 0 && currentFrame.Y < sheetStatesInfo.Count ? sheetStatesInfo[currentFrame.Y].Span : null;

            if (span == null || currentFrame.X < 0 || currentFrame.X >= span.Length)
            {
                return false;
            }

            ArtPlacement(out Vector2 at, out float turn, out _);
            if (turn != 0.0f)
            {
                return false;
            }

            int[] s = span[currentFrame.X];
            left = Flipped ? at.X + ((artWidth - s[1]) * scale) : at.X + (s[0] * scale);
            right = Flipped ? at.X + ((artWidth - s[0]) * scale) : at.X + (s[1] * scale);
            return true;
        }

        /// <summary>Under --trace, every 20 frames off a push, the room between his drawing and the face of the body he last leaned on (tools/playtest contact check).</summary>
        private void TraceContact()
        {
            PushableObject body = Gripped ?? leaningOn;

            SpriteState shown = currentFrame.Y >= 0 && currentFrame.Y < sheetStatesInfo.Count ? sheetStatesInfo[currentFrame.Y].State : currentState;

            if (Game2x4.Trace == null || body == null || !OnGround || IsPush(shown) || shown == SpriteState.Strain || ++contactTick % 20 != 0
                || !DrawnColumns(out float left, out float right))
            {
                return;
            }

            Rectangle face = body.FaceFor(this);
            float gap = face.Center.X > (left + right) * 0.5f ? face.Left - right : left - face.Right;

            if (gap < 60.0f)
            {
                Game2x4.Trace.WriteLine("    " + (body.Id ?? "body") + " contact gap " + (int)Math.Round(gap) + " in " + shown);
            }
        }
    }
}
