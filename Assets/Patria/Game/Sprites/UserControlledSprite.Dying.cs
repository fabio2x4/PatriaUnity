using System;
using Microsoft.Xna.Framework;
using PMGuanabo2x4.Services.Presentation;

namespace PMGuanabo2x4.Sprites
{
    /// <summary>A blow taken, and the last one: he reels where he is hit; out of blood he says ¡Caray!, his knees go, he falls back and lies there as the view goes dark.</summary>
    public partial class UserControlledSprite
    {
        /// <summary>His word at the last blow, a cloud by his head and the Caray cue (his voice, awaited as Caramba's is).</summary>
        private const string LastWord = "¡Caray!";

        /// <summary>The column of the TakeHit and OutOfBlood rows his feet stand on.</summary>
        private const int HurtFeetX = 43, FallFeetX = 50;

        /// <summary>When each frame of the reel gives way to the next: thrown back at once, slower to come upright.</summary>
        private static readonly float[] HurtUntil = { 0.05f, 0.19f, 0.30f, 0.38f, 0.45f, 0.50f };

        /// <summary>The fall, frame by frame and until when: he staggers, his knees go, back on his hands, his elbows, flat.</summary>
        private static readonly (SpriteState Row, int Frame, float Until)[] FallFrames =
        {
            (SpriteState.TakeHit, 1, 0.22f), (SpriteState.OutOfBlood, 0, 0.40f), (SpriteState.OutOfBlood, 1, 0.72f), (SpriteState.LieDown, 2, 0.90f),
            (SpriteState.LieDown, 3, 1.04f), (SpriteState.LieDown, 4, 1.18f), (SpriteState.LieDown, 5, 1.32f), (SpriteState.LieDown, 6, float.MaxValue),
        };

        /// <summary>His head's top in each of those frames, from between his feet: how far behind him and how far up.</summary>
        private static readonly Vector2[] FallHeads =
        {
            new Vector2(14, 128), new Vector2(8, 134), new Vector2(-8, 104), new Vector2(20, 84), new Vector2(46, 62), new Vector2(60, 42), new Vector2(64, 28), new Vector2(64, 26),
        };

        private Vector2 fallHead;

        /// <summary>The top of his head in the world, where his words and thoughts hang; going down with him as he falls.</summary>
        public Vector2 HeadTop
        {
            get
            {
                Rectangle body = CollisionRectangle;
                return Dying && !InWater ? new Vector2(body.Center.X - (fallHead.X * (Flipped ? -1.0f : 1.0f)), body.Bottom - fallHead.Y) : new Vector2(body.Center.X, body.Top);
            }
        }

        /// <summary>When the view starts to go dark, how long it takes, and how long it stays so.</summary>
        private const float DarkAt = 2.1f, DarkSeconds = 0.7f, DarkHold = 0.25f;

        /// <summary>Seconds into a blow's reel, into his fall, and into his dying whole; below zero none.</summary>
        private float hurtClock = -1.0f, fallClock = -1.0f, dyingClock = -1.0f;

        /// <summary>He is out of blood: nothing he presses moves him and nothing strikes him again.</summary>
        public bool Dying { get { return dyingClock >= 0.0f; } }

        public override bool IsDead()
        {
            return Dying;
        }

        /// <summary>Lets go of whatever he held or hung from and goes down.</summary>
        private void StartDying()
        {
            if (Dying)
            {
                return;
            }

            Trace("is out of blood");
            CurrentLife = 0;
            dyingClock = 0.0f;
            fallClock = 0.0f;
            hurtClock = -1.0f;
            ReleaseRope();
            if (Climbing != null)
            {
                LeaveClimb(Vector2.Zero);
            }

            Gripped = null;
            ForceStand();
            CurrentLevel.Menu.Show(StatusShowingType.Player);
            CurrentLevel.ShowCaption(LastWord, 2.0f, null, Voice.Spoken);
            Game2x4.PlayCue("Caray");
        }

        private void UpdateDying(float elapsed)
        {
            if (!Dying)
            {
                return;
            }

            float before = dyingClock;
            dyingClock += elapsed;

            //--- In the air he only reels; the knees go once there is ground under them.
            if (OnGround || InWater || fallClock < FallFrames[0].Until || dyingClock > DarkAt)
            {
                fallClock += elapsed;
            }

            if (before < DarkAt && dyingClock >= DarkAt)
            {
                CurrentLevel.FadeScreen(DarkSeconds, DarkHold);
            }

            if (dyingClock >= DarkAt + DarkSeconds + 0.05f)
            {
                PlayerDie();
            }
        }

        /// <summary>The frame of his fall the clock has reached; in water he is only left still in it.</summary>
        private void PoseDying()
        {
            if (InWater && Has(SpriteState.Tread))
            {
                Pose(SpriteState.Tread, 0);
                return;
            }

            int k = 0;
            while (fallClock > FallFrames[k].Until)
            {
                k++;
            }

            fallHead = dyingClock <= 0.02f ? FallHeads[0] : Vector2.Lerp(fallHead, FallHeads[k], 0.25f);
            Pose(FallFrames[k].Row, FallFrames[k].Frame);
        }

        /// <summary>The reel of a blow, whatever he was doing on his feet; held by a rope, a climb, a ledge or water he only flushes.</summary>
        private bool PoseHurt(float elapsed)
        {
            if (hurtClock < 0.0f)
            {
                return false;
            }

            hurtClock += elapsed;
            bool free = AttachedRope == null && Climbing == null && !OnLedge && OnFence == null && !InWater && !Crouched && Sliding == null && HeldBy == null;
            if (hurtClock >= HurtUntil[HurtUntil.Length - 1] || !free || !Has(SpriteState.TakeHit))
            {
                hurtClock = -1.0f;
                return false;
            }

            int k = 0;
            while (hurtClock > HurtUntil[k])
            {
                k++;
            }

            Pose(SpriteState.TakeHit, k);
            return true;
        }
    }
}
