using System;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Input;

namespace PMGuanabo2x4.Sprites
{
    /// <summary>S kicks and F punches, one blow a press; each lands only on the frames its foot or fist is out.</summary>
    public partial class UserControlledSprite
    {
        //--- Where SS003MARTI's Kick and Morph (the punch) rows put his middle in their cells, and how far past it the foot or fist is out in each frame.
        private const int KickMiddleX = 52, PunchMiddleX = 37;
        private static readonly int[] KickTip = { 0, 0, 0, 0, 56, 42, 0, 0 };
        private static readonly int[] PunchTip = { 0, 0, 56, 56, 0, 0 };

        /// <summary>Milliseconds a kick and a punch keep him from acting again, just past their rows.</summary>
        private const int KickDelay = 560, PunchDelay = 420;

        /// <summary>How long a press is kept for a blow he is not yet free to throw: standing up from a crouch, the last frames of the one before.</summary>
        private const float BlowBuffer = 0.2f;

        private bool throwingPunch;
        private float kickAsked, punchAsked;

        /// <summary>Counts every kick and punch, so the level lands each blow once.</summary>
        public int Blows { get; private set; }

        /// <summary>True while a punch rather than a kick is out.</summary>
        public bool Punching { get { return throwingPunch && currentState == SpriteState.Morph; } }

        /// <summary>From his middle to the tip of the foot or fist, his full height, on the frames it is out; empty otherwise.</summary>
        public Rectangle BlowReach
        {
            get
            {
                if (!StickReach.IsEmpty)
                {
                    return StickReach;
                }

                int[] tips = currentState == SpriteState.Kick && throwingKick ? KickTip : Punching ? PunchTip : null;

                if (tips == null || currentFrame.X >= tips.Length || tips[currentFrame.X] <= 0)
                {
                    return Rectangle.Empty;
                }

                Rectangle body = CollisionRectangle;
                int tip = tips[currentFrame.X];
                bool right = currentLookAt == PlayerLookAtOrientation.Right;
                return new Rectangle(right ? body.Center.X : body.Center.X - tip, body.Top, tip, body.Height);
            }
        }

        private static bool IsBlow(SpriteState state)
        {
            return state == SpriteState.Kick || state == SpriteState.Morph;
        }

        /// <summary>The blow's art placed by his middle, as the throw is, so one to the left does not jump him across the screen.</summary>
        private float BlowArtX()
        {
            int column = currentState == SpriteState.Kick ? KickMiddleX : PunchMiddleX;
            return (float)Math.Round(position.X + (bodyWidth / 2.0f) - (Flipped ? artWidth - column : column));
        }

        private void ThrowKick(GameTime gameTime)
        {
            Strike(gameTime, Act.Kick, SpriteState.Kick, KickDelay, ref throwingKick, ref kickAsked);
        }

        private void ThrowPunch(GameTime gameTime)
        {
            Strike(gameTime, Act.Punch, SpriteState.Morph, PunchDelay, ref throwingPunch, ref punchAsked);
        }

        /// <summary>A press starts the blow, as soon as he is free to; holding it down does not repeat it.</summary>
        private void Strike(GameTime gameTime, Act act, SpriteState state, int delay, ref bool striking, ref float asked)
        {
            bool fresh = Controls.Now.Pressed(act, previousInput);
            asked = fresh ? BlowBuffer : Math.Max(0.0f, asked - (float)gameTime.ElapsedGameTime.TotalSeconds);

            if (shotCountDown <= 0)
            {
                if (striking)
                {
                    striking = false;
                }
                else if (asked > 0.0f && CanKick)
                {
                    asked = 0.0f;
                    currentState = state;
                    shotCountDown = delay;
                    striking = true;
                    Blows++;
                    PlaySound();
                }
            }
            else if (striking)
            {
                shotCountDown -= gameTime.ElapsedGameTime.Milliseconds;
            }

            if (striking && currentState == state)
            {
                Velocity.X = 0;
            }
        }
    }
}
