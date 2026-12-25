using System;

namespace PMGuanabo2x4.Sprites
{
    /// <summary>Down in a crouch: under a fence, behind a low wall, out of a lantern's line. And lying down to sleep.</summary>
    public partial class UserControlledSprite
    {
        /// <summary>Rows off the top of his collider while he is down, which leaves him 69px tall.</summary>
        private const int CrouchHeadroom = 77;

        /// <summary>Fraction of his walk left to him crouched.</summary>
        private const float CrawlPace = 0.4f;

        /// <summary>Ground covered per Crawl frame, so a planted foot holds: two crouched steps are eight of them.</summary>
        private const float CrawlStride = 8.75f;

        /// <summary>Each Crouch frame going down, and coming back up, which is quicker.</summary>
        private const float CrouchFrameSeconds = 0.055f;
        private const float RiseFrameSeconds = 0.04f;

        /// <summary>Each LieDown frame on the way to the floor; the last is held.</summary>
        private const float LieFrameSeconds = 0.22f;

        //--- Where SS003MARTI rows 20 to 22 sit in their cells, as tools/sprites/marti_poses.py poses them.
        /// <summary>The middle of his body in every Crouch and Crawl frame.</summary>
        private const int CrouchMiddleX = 48;

        /// <summary>His near fist crouched, resting on his front knee: ahead of his middle and above his feet.</summary>
        private const int HandsAhead = 36;
        private const int HandsUp = 50;

        /// <summary>The hip he sits and lies back on in every LieDown frame, and the middle of the kneeling ones.</summary>
        private const int LieHipX = 62;

        private float lyingFor;

        /// <summary>True once he has lain down to sleep; only a respawn or the next chapter gets him up.</summary>
        public bool LyingDown { get; private set; }

        /// <summary>True once a chapter's end has stood him where he is (L13's balcony): nothing he presses moves him again.</summary>
        public bool StandingStill { get; private set; }

        /// <summary>How long the walk he came in with takes to run down before he stands: a few slowing steps, not a stop dead.</summary>
        private const float SettleSeconds = 1.1f;

        /// <summary>Seconds of the run-down left, and which way it carries him (zero when he was not walking).</summary>
        private float settleFor;
        private int settleWay;

        /// <summary>Stands him for the rest of the chapter, facing as he is, once the steps he was taking have slowed to a halt.</summary>
        public void StandStill()
        {
            StandingStill = true;
            settleWay = OnGround ? Math.Sign(Velocity.X) : 0;
            settleFor = settleWay != 0 ? SettleSeconds : 0.0f;
            Trace("stands still");
        }

        /// <summary>Stands him still and raises his arms to the crowd once (the Win row), as his steps run down: L13's balcony.</summary>
        public void Hail()
        {
            StandStill();
            hailFor = 0.0f;
            Trace("hails");
        }

        /// <summary>Seconds into his hail, or below zero.</summary>
        private float hailFor = -1.0f;

        /// <summary>The Win frames the hail plays, its arms held up over the middle.</summary>
        private static readonly int[] HailFrames = { 0, 1, 2, 3, 4, 3, 4, 3, 4, 5, 6 };
        private const float HailFrameSeconds = 0.25f;

        private bool PoseHailing(float elapsed)
        {
            if (hailFor < 0.0f || settleFor > 0.0f || !Has(SpriteState.Win))
            {
                return false;
            }

            hailFor += elapsed;
            int k = (int)(hailFor / HailFrameSeconds);
            if (k >= HailFrames.Length)
            {
                hailFor = -1.0f;
                return false;
            }

            Pose(SpriteState.Win, HailFrames[k]);
            return true;
        }

        /// <summary>The run-down's pace, walking pace easing to nothing, and the Stand pose once it is done.</summary>
        private void Settle(float elapsed)
        {
            settleFor = Math.Max(0.0f, settleFor - elapsed);
            float t = settleFor / SettleSeconds;
            movement = settleWay * t * t * (3.0f - 2.0f * t);

            if (OnGround && (currentState == SpriteState.Walk || currentState == SpriteState.Run))
            {
                currentState = movement != 0.0f ? SpriteState.Walk : SpriteState.Stand;
            }
        }

        /// <summary>True when he went down only as far as sitting, and stays sitting.</summary>
        private bool sitsOnly;

        /// <summary>Down on one knee and onto the ground, sitting there for the rest of the chapter.</summary>
        public void SitDown()
        {
            LieDown();
            sitsOnly = true;
            Trace("sits down");
        }

        /// <summary>Down on one knee, sitting, and lying back on the floor where he stands.</summary>
        public void LieDown()
        {
            if (LyingDown)
            {
                //--- Sitting, he lies back from the sitting frame on.
                if (sitsOnly)
                {
                    sitsOnly = false;
                    lyingFor = SitFrame * LieFrameSeconds;
                    Trace("lies back");
                }

                return;
            }

            LyingDown = true;
            lyingFor = 0.0f;
            Crouched = false;
            risingFor = -1.0f;
            Headroom = CrouchHeadroom;
            Velocity.X = 0.0f;
            Gripped = null;
            Trace("lies down");
        }

        private float crouchedFor;
        private float crawlPhase;

        /// <summary>Seconds into getting up, or below zero; and the Crouch frame he gets up from.</summary>
        private float risingFor = -1.0f;
        private int risingFrom;

        /// <summary>True while he is down, by choice or because there is no room over him to stand.</summary>
        public bool Crouched { get; private set; }

        /// <summary>His body's top were he standing: a crouch lowers it by its headroom.</summary>
        public int StandingTop { get { return CollisionRectangle.Top - (int)(Headroom * scale); } }

        private int CrouchLength { get { return sheetStatesInfo[RowFor(SpriteState.Crouch)].FrameLength; } }

        /// <summary>The Crouch frame his hand reaches the ground in, where a stone is picked up.</summary>
        private const int HandDownFrame = 5;

        /// <summary>Steps of the way down: every Crouch frame but the hand on the ground, which only the stoop for a stone plays.</summary>
        private int DownSteps { get { return CrouchLength - 1; } }

        /// <summary>The Crouch frame a step of the way down shows, passing over the hand on the ground (it dipped him under the crouch).</summary>
        private static int DownFrame(int step)
        {
            return step >= HandDownFrame ? step + 1 : step;
        }

        /// <summary>True while he is still on his way down; he crawls only once he is there.</summary>
        private bool GoingDown { get { return Crouched && crouchedFor < DownSteps * CrouchFrameSeconds; } }

        /// <summary>Down held on the ground goes down; letting go stands him up where his head has room.</summary>
        private void UpdateCrouch(InputState input)
        {
            bool free = Climbing == null && AttachedRope == null && !OnLedge && HeldBy == null && Gripped == null && !InWater && Sliding == null
                && !Dying;
            bool wants = free && !StandingStill && OnGround && input.Held(Act.Down) && Has(SpriteState.Crouch) && (Crouched || LadderUnderfoot() == null);

            if (wants && !Crouched)
            {
                Crouched = true;
                crouchedFor = risingFor >= 0.0f ? (DownSteps - 1 - RiseFrame()) * CrouchFrameSeconds : 0.0f;
                risingFor = -1.0f;
                Headroom = CrouchHeadroom;
                Trace("down");
            }
            else if (Crouched && (!wants || !free) && stooping < 0.0f && CanStand())
            {
                StandUp(free && OnGround);
            }

            if (risingFor >= 0.0f)
            {
                //--- Getting up takes him a moment; he goes nowhere while it does.
                movement = 0.0f;
                run = false;
                return;
            }

            if (!Crouched)
            {
                return;
            }

            //--- A jump, a blow or a throw stands him up first, if there is room; under a lid none of them can happen.
            bool acting = Fresh(input, Act.Jump) || Fresh(input, Act.Kick) || Fresh(input, Act.Punch) || Fresh(input, Act.Stone)
                || Fresh(input, Act.Machete) || Fresh(input, Act.PitchFire);
            bool dropping = oneWayFooting > 0 && input.Held(Act.Down) && Fresh(input, Act.Jump);

            if (acting && !dropping && CanStand())
            {
                StandUp(false);
                return;
            }

            run = false;
            movement = GoingDown ? 0.0f : Math.Sign(movement) * CrawlPace;

            if (!dropping)
            {
                isJumping = false;
            }
        }

        private bool Fresh(InputState input, Act act)
        {
            return input.Pressed(act, previousInput);
        }

        /// <summary>True when nothing solid is where his head would be standing.</summary>
        private bool CanStand()
        {
            return Headroom == 0 || CurrentLevel.ClearanceAbove(CollisionRectangle, Headroom) >= Headroom;
        }

        /// <summary>Up on his feet. Played back through the way down, unless he is getting up to act or has left the ground.</summary>
        private void StandUp(bool slowly)
        {
            if (!Crouched)
            {
                return;
            }

            risingFrom = Math.Min(DownSteps - 1, (int)(crouchedFor / CrouchFrameSeconds));
            risingFor = slowly ? 0.0f : -1.0f;
            Crouched = false;
            Headroom = 0;
            Trace("up");
        }

        /// <summary>Up off the floor where he lay down: the night is over and the chapter goes on.</summary>
        public void GetUp()
        {
            if (!LyingDown)
            {
                return;
            }

            ForceStand();
            LyingDown = false;
            currentState = SpriteState.Stand;
            forceReadFrame = true;
            Trace("gets up");
        }

        /// <summary>Back on his feet whatever is over him; for a respawn or a put-back, which place him standing.</summary>
        private void ForceStand()
        {
            Crouched = false;
            risingFor = -1.0f;
            Headroom = 0;
        }

        /// <summary>The step of the way down he has come back up to.</summary>
        private int RiseFrame()
        {
            return risingFrom - (int)(risingFor / RiseFrameSeconds);
        }

        /// <summary>Down through the kneel to the crouch, then the crouched walk by the ground covered, or the crouch held still.</summary>
        private void PoseCrouched(float elapsed, float movedX)
        {
            crouchedFor += elapsed;
            int down = (int)(crouchedFor / CrouchFrameSeconds);

            if (down < DownSteps)
            {
                Pose(SpriteState.Crouch, DownFrame(down));
                return;
            }

            if (movement != 0.0f && Has(SpriteState.Crawl))
            {
                crawlPhase += Math.Abs(movedX);
                Pose(SpriteState.Crawl, Cycle(crawlPhase, CrawlStride, SpriteState.Crawl));
                return;
            }

            Pose(SpriteState.Crouch, CrouchLength - 1);
        }

        /// <summary>The way down played back; false once he is standing.</summary>
        private bool PoseRising(float elapsed)
        {
            if (risingFor < 0.0f)
            {
                return false;
            }

            risingFor += elapsed;
            int frame = RiseFrame();

            if (frame < 0 || !OnGround)
            {
                risingFor = -1.0f;
                return false;
            }

            Pose(SpriteState.Crouch, DownFrame(frame));
            return true;
        }

        private void PoseLying(float elapsed)
        {
            lyingFor += elapsed;
            int last = sheetStatesInfo[RowFor(SpriteState.LieDown)].FrameLength - 1;
            Pose(SpriteState.LieDown, Math.Min(sitsOnly ? SitFrame : last, (int)(lyingFor / LieFrameSeconds)));
        }

        private void Trace(string what)
        {
            if (Game2x4.Trace != null)
            {
                Game2x4.Trace.WriteLine("    player " + what + " at " + (int)position.X + "," + (int)position.Y);
            }
        }
    }
}
