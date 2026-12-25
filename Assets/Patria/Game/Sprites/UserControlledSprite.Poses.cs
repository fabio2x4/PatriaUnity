using System;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Services.Sheets;

namespace PMGuanabo2x4.Sprites
{
    /// <summary>The poses something else owns: a crate, a ledge, a vine, a rope. Each is drawn pinned to what he holds, and keeps his standing body.</summary>
    public partial class UserControlledSprite
    {
        /// <summary>The current row's own cell width; frameSize.X is his body's, which these poses keep at standing width.</summary>
        private int artWidth;

        /// <summary>His standing width, kept by a pose however wide its frames are drawn.</summary>
        private int bodyWidth;

        /// <summary>The frame a pose shows this update, or -1 when the clock plays the row.</summary>
        private int drivenFrame = -1;

        //--- Where SS003MARTI's art sits in its cells, as tools/sprites/marti_poses.py poses them.
        /// <summary>First column past his hands in every Push frame.</summary>
        private const int PushHandsX = 109;

        /// <summary>Middle of his stride in a Push frame, so the lean starts from where his walk stood.</summary>
        private const int PushFeetX = 46;

        /// <summary>The ledge corner in every ClimbLedge frame.</summary>
        private const int LedgeCornerX = 60;

        /// <summary>The ledge's top in each ClimbLedge frame; the last is the stand pose, a pixel down its cell.</summary>
        private static readonly int[] LedgeTopY = { 7, 10, 67, 157, 156, 158, 158 };

        /// <summary>The vine in every ClimbRope frame.</summary>
        private const int VineX = 44;

        /// <summary>The ladder's middle in every ClimbBack frame, and the vine's in every ClimbVine one (marti_poses.LADDER_X).</summary>
        private const int LadderX = 40;

        /// <summary>His hands in every SwingRope frame, which the frame turns about.</summary>
        private static readonly Vector2 SwingGrip = new Vector2(58, 4);

        /// <summary>His tilt in each SwingRope frame; positive swings his feet back.</summary>
        private static readonly int[] SwingDegrees = { 0, 8, 12, 8, 0, -8, -12, -8 };

        /// <summary>Ground covered per Run frame: two steps every 16 frames, the cadence going with his speed.</summary>
        private const float RunStride = 13.0f;

        /// <summary>Ground run so far, which picks the Run frame.</summary>
        private float runPhase;

        /// <summary>Ground covered per Walk frame, so the planted foot holds the ground: 20 + 32 px of stance over 0.6 of 12 frames (marti_poses.py).</summary>
        private const float WalkStride = 7.22f;

        /// <summary>Ground walked so far, which picks the Walk frame.</summary>
        private float walkPhase;

        private const float StandFrameSeconds = SheetPages.StandFrameSeconds;
        private float standClock;

        /// <summary>Under this many px a frame his stride is getting nowhere, and after BlockedSeconds of it he stands.</summary>
        private const float BlockedStep = 0.25f;
        private const float BlockedSeconds = 0.1f;
        private float blockedFor;

        /// <summary>Ground covered per Push frame, so the planted foot holds: 16 + 46 px of stance over 0.62 of 12 frames (marti_poses.py PUSH_*).</summary>
        private const float PushStride = 8.33f;

        /// <summary>True while the push's stride is his slog through mud, not a crate.</summary>
        private bool miring;

        /// <summary>Ground covered per Push frame in mud: each leg dragged out of it.</summary>
        private const float MireStride = 6.5f;

        /// <summary>Radians off straight a rope may hang and still be climbed in the vine's pose; further over he swings.</summary>
        private const float RopeClimbLean = 0.3f;

        /// <summary>Height climbed per ClimbRope frame; a hand on the rope slides down its cell by as much (marti_poses.CLIMB_STRIDE).</summary>
        private const float ClimbStride = 12.0f;

        /// <summary>How fast he leans from his walk onto the crate, in leans per second.</summary>
        private const float LeanRate = 7.0f;

        /// <summary>How long a push outlives its last contact, so a slow crate does not flicker him back to walking.</summary>
        private const float PushHoldSeconds = 0.12f;

        /// <summary>How long a crate he is pushing into must stay put before he strains at it.</summary>
        private const float StuckSeconds = 0.2f;

        /// <summary>Each Strain frame: slow, an effort not a stride.</summary>
        private const float StrainFrameSeconds = 0.12f;

        /// <summary>The row of a Swim frame that lies on the water's surface: just under his back, so his shoulders and the arm coming over show.</summary>
        private const int SwimWaterY = 82;

        /// <summary>Each Swim frame while he strokes; treading water plays the row slower on a sheet without Tread.</summary>
        private const float SwimFrameSeconds = 0.11f;
        private const float TreadingRate = 0.35f;

        //--- From tools/sprites/marti_poses.py: the Tread row's hip (TREAD_HIP) and the surface in its cell (TREAD_WATER_Y).
        private const int TreadHipX = 44;
        private const int TreadWaterY = 66;

        /// <summary>Each Tread frame: one eggbeater kick of each leg in 1.2s.</summary>
        private const float TreadFrameSeconds = 0.1f;
        private float treadClock;

        /// <summary>The water he swam in this update, or the last he did; read only while InWater.</summary>
        private WaterObject swimmingIn;
        private float swimClock;

        private PushableObject pushedCrate;
        private PushableObject leaningOn;
        private PushableObject watchedCrate;
        private float watchedX;
        private float stuckFor;
        private float strainClock;
        private float pushHold;
        private float pushPhase;
        private float pushLean;
        private float climbPhase;
        private Vector2 poseLastPosition;

        /// <summary>Told by a crate as it takes his shove, so he can lean on it.</summary>
        public void PushAgainst(PushableObject crate)
        {
            pushedCrate = crate;
        }

        /// <summary>Under this its top is below his hands and he bends to it; over this it is taller than he is and his arms go up.</summary>
        private const int PushLowUnder = 100;
        private const int PushHighOver = 150;

        private static bool IsPush(SpriteState state)
        {
            return state == SpriteState.Push || state == SpriteState.PushLow || state == SpriteState.PushHigh;
        }

        /// <summary>The push row for the crate's height over his feet: hands on a low one's face, raised to a tall one's.</summary>
        private SpriteState PushFor(PushableObject crate)
        {
            int height = CollisionRectangle.Bottom - crate.CollisionRectangle.Top;
            SpriteState wanted = height < PushLowUnder ? SpriteState.PushLow : height > PushHighOver ? SpriteState.PushHigh : SpriteState.Push;
            return Has(wanted) ? wanted : SpriteState.Push;
        }

        private static bool KeepsBody(SpriteState state)
        {
            return IsPush(state) || state == SpriteState.Strain || state == SpriteState.ClimbLedge || state == SpriteState.ClimbRope || state == SpriteState.SwingRope
                || state == SpriteState.Swim || state == SpriteState.Crouch || state == SpriteState.LieDown || state == SpriteState.Crawl || state == SpriteState.Throw
                || state == SpriteState.Slide || state == SpriteState.Wheel || state == SpriteState.FenceOver || state == SpriteState.Tread
                || state == SpriteState.Embrace || state == SpriteState.Machete || state == SpriteState.ClimbBack || state == SpriteState.ExertForce
                || state == SpriteState.ClimbVine || state == SpriteState.Turn || state == SpriteState.TakeHit || state == SpriteState.OutOfBlood;
        }

        /// <summary>True for a row drawn at his position with its cell as his body, baked wider than that body (its Body).</summary>
        private bool PlainBody
        {
            get
            {
                SpriteState state = currentSheetState.State;
                return currentSheetState.Body > 0 && currentSheetState.HipX == 0 && !KeepsBody(state) && !IsBlow(state) && state != SpriteState.Run;
            }
        }

        private bool Flipped
        {
            get { return FlipSpriteEffect == SpriteEffects.FlipHorizontally; }
        }

        /// <summary>Puts him in whichever pose holds him this update, after everything else has had its say.</summary>
        private void ChoosePose(float elapsed)
        {
            Vector2 moved = position - poseLastPosition;
            poseLastPosition = position;
            TraceContact();
            drivenFrame = -1;
            miring = false;

            if (Dying)
            {
                PoseDying();
                BoredUnlessStood();
                return;
            }

            PushableObject crate = CrateUnderHand(elapsed);
            bool blocked = WalkingIntoWall(elapsed, moved.X);

            if (crate == null)
            {
                pushLean = 0.0f;
            }

            if (OnFence != null)
            {
                Face(-fenceSide);
            }

            if (OnFence != null && fenceOverFor >= 0.0f && Has(SpriteState.FenceOver))
            {
                Pose(SpriteState.FenceOver, FenceOverFrame);
            }
            else if (OnFence != null && Has(SpriteState.ClimbRope))
            {
                //--- Hand over hand up the mesh; at the rail, both hands on it as going over starts.
                climbPhase -= moved.Y;
                Pose(SpriteState.ClimbRope, AtFenceTop ? 0 : Cycle(climbPhase, ClimbStride, SpriteState.ClimbRope));
            }
            else if (Turning != null && Has(SpriteState.Wheel))
            {
                Face(1);
                Pose(SpriteState.Wheel, WheelFrame);
            }
            else if (LyingDown && Has(SpriteState.LieDown))
            {
                PoseLying(elapsed);
            }
            else if (Embracing)
            {
                PoseEmbracing(elapsed);
            }
            else if (PoseHailing(elapsed))
            {
            }
            else if (PoseHurt(elapsed))
            {
            }
            else if (Wielding && Has(SpriteState.Machete))
            {
                Pose(SpriteState.Machete, BladeFrame());
            }
            else if (PoseExerting(elapsed))
            {
            }
            else if (PoseHeaving(elapsed, moved.X))
            {
            }
            else if (Sliding != null && Has(SpriteState.Slide))
            {
                PoseSliding(moved.X);
            }
            else if (PoseThrowing())
            {
            }
            else if (Crouched)
            {
                PoseCrouched(elapsed, moved.X);
            }
            else if (PoseRising(elapsed))
            {
            }
            else if (AttachedRope != null && ClimbingRope && Math.Abs(AttachedRope.Angle) < RopeClimbLean && Has(SpriteState.ClimbRope))
            {
                //--- Hand over hand up a rope hanging near straight: the vine's climb, on the rope's line.
                climbPhase -= moved.Y;
                Pose(SpriteState.ClimbRope, Cycle(climbPhase, ClimbStride, SpriteState.ClimbRope));
            }
            else if (AttachedRope != null && Has(SpriteState.SwingRope))
            {
                Pose(SpriteState.SwingRope, SwingFrame());
            }
            else if (Climbing != null && Climbing.Ladder && moved.Y == 0.0f && CollisionRectangle.Bottom <= Climbing.CollisionRectangle.Top + 3 && Has(SpriteState.Stand))
            {
                //--- Up on its head there is no rung left under his hands: he stands on it, until a step takes him off.
                standClock += elapsed;
                Pose(SpriteState.Stand, Cycle(standClock, StandFrameSeconds, SpriteState.Stand));
            }
            else if (Climbing != null && Climbing.Ladder && Has(SpriteState.ClimbBack))
            {
                //--- A ladder is climbed facing it, his back to the view: rung over rung, the cycle run by the height climbed.
                climbPhase -= moved.Y;
                Pose(SpriteState.ClimbBack, Cycle(climbPhase, ClimbStride, SpriteState.ClimbBack));
            }
            else if (Climbing != null && !Climbing.Wide && Has(SpriteState.ClimbVine))
            {
                //--- A vine is climbed facing it too, on a sheet that has it: both hands on its stem.
                climbPhase -= moved.Y;
                Pose(SpriteState.ClimbVine, Cycle(climbPhase, ClimbStride, SpriteState.ClimbVine));
            }
            else if (Climbing != null && Has(SpriteState.ClimbRope))
            {
                //--- Up runs the cycle forward and down runs it back; across a net counts too.
                climbPhase -= moved.Y;
                climbPhase += Climbing.Wide ? Math.Abs(moved.X) : 0.0f;
                Pose(SpriteState.ClimbRope, Cycle(climbPhase, ClimbStride, SpriteState.ClimbRope));
            }
            else if (OnLedge && Has(SpriteState.ClimbLedge))
            {
                Pose(SpriteState.ClimbLedge, LedgeFrame);
            }
            else if (OnGround && movement != 0.0f && WadingIn != null && WadingIn.Mire && Gripped == null && Has(SpriteState.Push))
            {
                //--- In mud to the waist he leans into it and drags each leg: the push's slow stride, with nothing under his hands.
                miring = true;
                pushPhase += Math.Abs(moved.X);
                Pose(SpriteState.Push, Cycle(pushPhase, MireStride, SpriteState.Push));
            }
            else if (crate != null && Has(SpriteState.Push))
            {
                int side = Math.Sign(crate.CollisionRectangle.Center.X - CollisionRectangle.Center.X);

                //--- Facing the crate even while backing away from it: a pull runs the cycle backwards.
                currentLookAt = side < 0 ? PlayerLookAtOrientation.Left : PlayerLookAtOrientation.Right;
                FlipSpriteEffect = side < 0 ? SpriteEffects.FlipHorizontally : SpriteEffects.None;
                pushLean = Math.Min(1.0f, pushLean + (LeanRate * elapsed));

                //--- Pushing into it and it has not moved for a moment: it is not going to, and he strains.
                bool pressing = Math.Sign(movement) == side;
                stuckFor = pressing && ReferenceEquals(crate, watchedCrate) && crate.Position.X == watchedX ? stuckFor + elapsed : 0.0f;
                watchedCrate = crate;
                watchedX = crate.Position.X;

                if (stuckFor >= StuckSeconds && Has(SpriteState.Strain))
                {
                    strainClock += elapsed;
                    Pose(SpriteState.Strain, Cycle(strainClock, StrainFrameSeconds, SpriteState.Strain));
                }
                else
                {
                    strainClock = 0.0f;
                    pushPhase += moved.X * (side < 0 ? -1.0f : 1.0f);
                    SpriteState push = PushFor(crate);
                    Pose(push, Cycle(pushPhase, PushStride, push));
                }
            }
            else if (InWater && swimmingIn != null && currentState != SpriteState.TakeHit && Has(SpriteState.Swim))
            {
                bool stroking = movement != 0.0f || isJumping;

                //--- Steering nowhere he treads water upright, head and shoulders out.
                if (!stroking && Has(SpriteState.Tread))
                {
                    treadClock += elapsed;
                    Pose(SpriteState.Tread, Cycle(treadClock, TreadFrameSeconds, SpriteState.Tread));
                }
                else
                {
                    swimClock += elapsed * (stroking ? 1.0f : TreadingRate);
                    Pose(SpriteState.Swim, Cycle(swimClock, SwimFrameSeconds, SpriteState.Swim));
                }
            }
            else if (PoseTurning(elapsed))
            {
            }
            else if (blocked && Has(SpriteState.Stand))
            {
                //--- Walking into a solid covers no ground, so the stride would freeze mid-step: he stands and breathes.
                standClock += elapsed;
                Pose(SpriteState.Stand, Cycle(standClock, StandFrameSeconds, SpriteState.Stand));
            }
            else if (OnGround && currentState == SpriteState.Run && Has(SpriteState.Run))
            {
                runPhase += Math.Abs(moved.X);
                Pose(SpriteState.Run, Cycle(runPhase, RunStride, SpriteState.Run));
            }
            else if (OnGround && currentState == SpriteState.Walk && movement != 0.0f && !run && Has(SpriteState.Walk))
            {
                walkPhase += Math.Abs(moved.X);
                Pose(SpriteState.Walk, Cycle(walkPhase, WalkStride, SpriteState.Walk));
            }
            else if (OnGround && currentState == SpriteState.Stand && movement == 0.0f && Has(SpriteState.Stand))
            {
                PoseStanding(elapsed);
            }
            else if (KeepsBody(currentState))
            {
                currentState = !OnGround ? SpriteState.Jump : movement == 0.0f ? SpriteState.Stand : run ? SpriteState.Run : SpriteState.Walk;
            }

            BoredUnlessStood();
        }

        /// <summary>The crate he is leaning on: one he holds, or one he walked into a moment ago and is still walking into.</summary>
        private PushableObject CrateUnderHand(float elapsed)
        {
            if (pushedCrate != null)
            {
                leaningOn = pushedCrate;
                pushHold = PushHoldSeconds;
            }
            else
            {
                pushHold = Math.Max(0.0f, pushHold - elapsed);
            }

            bool onFoot = currentState == SpriteState.Stand || currentState == SpriteState.Walk || currentState == SpriteState.Run || IsPush(currentState) || currentState == SpriteState.Strain;

            if (!OnGround || !onFoot || InWater || HeldBy != null)
            {
                return null;
            }

            if (Gripped != null)
            {
                return Gripped;
            }

            if (leaningOn == null || pushHold <= 0.0f || movement == 0.0f)
            {
                return null;
            }

            int side = Math.Sign(leaningOn.CollisionRectangle.Center.X - CollisionRectangle.Center.X);
            return Math.Sign(movement) == side ? leaningOn : null;
        }

        /// <summary>True once his walk or run has covered no ground for a moment: a wall or a solid is in his way.</summary>
        private bool WalkingIntoWall(float elapsed, float movedX)
        {
            bool striding = OnGround && movement != 0.0f && (currentState == SpriteState.Walk || currentState == SpriteState.Run || (currentState == SpriteState.Stand && blockedFor > 0.0f));
            blockedFor = striding && Math.Abs(movedX) < BlockedStep ? blockedFor + elapsed : 0.0f;
            return blockedFor >= BlockedSeconds;
        }

        private bool Has(SpriteState state)
        {
            return RowFor(state) >= 0;
        }

        private void Pose(SpriteState state, int frame)
        {
            //--- Against last update's state: the walk has already been put back on him this update.
            if (previousState != state && Game2x4.Trace != null)
            {
                Game2x4.Trace.WriteLine("    player pose " + state + " from frame " + frame + " at " + (int)position.X + "," + (int)position.Y);
            }

            currentState = state;
            drivenFrame = frame;
        }

        /// <summary>The frame a distance travelled has reached, wrapping round the row both ways.</summary>
        private int Cycle(float phase, float stride, SpriteState state)
        {
            int length = sheetStatesInfo[RowFor(state)].FrameLength;
            int step = (int)Math.Floor(phase / stride) % length;
            return step < 0 ? step + length : step;
        }

        /// <summary>The SwingRope frame nearest the rope's own angle; Draw turns it the rest of the way.</summary>
        private int SwingFrame()
        {
            float wanted = SwingLean() * (Flipped ? -1.0f : 1.0f);
            int best = 0;

            for (int k = 1; k < SwingDegrees.Length; k++)
            {
                if (Math.Abs(SwingDegrees[k] - wanted) < Math.Abs(SwingDegrees[best] - wanted))
                {
                    best = k;
                }
            }

            return best;
        }

        /// <summary>The turn on screen, in degrees, that hangs his feet along the rope.</summary>
        private float SwingLean()
        {
            return -MathHelper.ToDegrees(AttachedRope.Angle);
        }

        /// <summary>Where the frame is drawn, and turned about what. Plain states draw at his position as they always have.</summary>
        private void ArtPlacement(out Vector2 at, out float turn, out Vector2 origin)
        {
            at = DrawPosition;
            turn = 0.0f;
            origin = Vector2.Zero;

            //--- A plain row widened for its art keeps its old cell over his body; facing left, the extra columns fall behind him.
            if (PlainBody && Flipped)
            {
                at.X -= artWidth - currentSheetState.Body;
            }

            if (IsBlow(currentState))
            {
                at.X = BlowArtX();
                return;
            }

            if ((currentState == SpriteState.Run || (currentState == SpriteState.Walk && currentSheetState.HipX > 0)) && currentSheetState.State == currentState)
            {
                //--- The run's and walk's cells are wider than his body: his hip goes over his middle, whichever way he faces.
                float hipX = currentSheetState.HipX > 0 ? currentSheetState.HipX : artWidth / 2.0f;
                float middle = position.X + (bodyWidth / 2.0f);
                at.X = (float)Math.Round(middle - (Flipped ? artWidth - hipX : hipX));
                return;
            }

            if (drivenFrame < 0)
            {
                return;
            }

            if (PlaceHeaving(ref at, ref turn, ref origin) || PlaceExerting(ref at))
            {
                return;
            }

            bool flipped = Flipped;

            if (miring && currentState == SpriteState.Push)
            {
                //--- Stood where his walk is, the stride's middle over his feet.
                at.X = (float)Math.Round(position.X + (bodyWidth / 2.0f) - (flipped ? artWidth - PushFeetX : PushFeetX));
            }
            //--- Strain is drawn on the same stance with the hands at the same place, so it pins the same way.
            else if ((IsPush(currentState) || currentState == SpriteState.Strain) && (Gripped ?? leaningOn) != null)
            {
                //--- Hands flat on the crate's face, leaning there from where his walk was standing.
                Rectangle face = (Gripped ?? leaningOn).FaceFor(this);
                float pressed = flipped ? face.Right - (artWidth - PushHandsX) : face.Left - PushHandsX;
                float standing = position.X + (bodyWidth / 2.0f) - (flipped ? artWidth - PushFeetX : PushFeetX);
                at.X = (float)Math.Round(MathHelper.Lerp(standing, pressed, Smooth(pushLean)));
            }
            else if (currentState == SpriteState.Slide)
            {
                PlaceSliding(ref at, ref turn, ref origin);
            }
            else if (currentState == SpriteState.Embrace || currentState == SpriteState.Machete)
            {
                int hip = currentState == SpriteState.Embrace ? EmbraceHipX : MacheteHipX;
                float middle = position.X + (bodyWidth / 2.0f);
                at.X = (float)Math.Round(middle - (flipped ? artWidth - hip : hip));
            }
            else if (currentState == SpriteState.Crouch || currentState == SpriteState.Crawl || currentState == SpriteState.LieDown || currentState == SpriteState.Throw
                || currentState == SpriteState.TakeHit || currentState == SpriteState.OutOfBlood)
            {
                //--- Each of these rows is laid out about one column: his middle crouched, the hip he lies back on, where he stands to throw.
                int column = currentState == SpriteState.Crouch || currentState == SpriteState.Crawl ? CrouchMiddleX : currentState == SpriteState.LieDown ? LieHipX
                    : currentState == SpriteState.TakeHit ? HurtFeetX : currentState == SpriteState.OutOfBlood ? FallFeetX : ThrowFeetX;
                float middle = position.X + (bodyWidth / 2.0f);
                at.X = (float)Math.Round(middle - (flipped ? artWidth - column : column));
            }
            else if (currentState == SpriteState.ClimbLedge)
            {
                //--- The cliff stays put and he moves over it: every frame is placed by where he will stand.
                int last = LedgeTopY.Length - 1;
                at = new Vector2(
                    flipped ? ledgeTo.X - (artWidth - LedgeCornerX - bodyWidth) : ledgeTo.X - LedgeCornerX,
                    ledgeTo.Y - 1 + LedgeTopY[last] - LedgeTopY[Math.Min(drivenFrame, last)]);
            }
            else if (currentState == SpriteState.FenceOver && OnFence != null)
            {
                //--- The rail stays put and he goes over it: every frame is placed by where the rail is.
                at = new Vector2((float)Math.Round(OnFence.LineX - (flipped ? artWidth - FenceOverX : FenceOverX)), (float)Math.Round(OnFence.Top - FenceOverTop));
            }
            else if (currentState == SpriteState.ClimbRope && OnFence != null)
            {
                at.X = (float)Math.Round(OnFence.LineX - (flipped ? artWidth - VineX : VineX));
            }
            else if (currentState == SpriteState.Wheel && Turning != null)
            {
                //--- The hub of every frame on the wheel's hub, so his hands stay on its handle.
                at = new Vector2((float)Math.Round(Turning.Hub.X - WheelHubX), (float)Math.Round(Turning.Hub.Y - WheelHubY));
            }
            else if (currentState == SpriteState.ClimbRope && AttachedRope != null)
            {
                float rope = AttachedRope.Hand.X;
                at.X = (float)Math.Round(rope - (flipped ? artWidth - VineX : VineX));
            }
            else if ((currentState == SpriteState.ClimbBack || currentState == SpriteState.ClimbVine) && Climbing != null)
            {
                float rails = Climbing.CentreXAt(CollisionRectangle.Top + 40);
                at.X = (float)Math.Round(rails - (flipped ? artWidth - LadderX : LadderX));
            }
            else if (currentState == SpriteState.ClimbRope && Climbing != null)
            {
                float vine = Climbing.Wide ? CollisionRectangle.Center.X : Climbing.CentreXAt(CollisionRectangle.Top + 40);
                at.X = (float)Math.Round(vine - (flipped ? artWidth - VineX : VineX));
            }
            else if (currentState == SpriteState.Swim && swimmingIn != null)
            {
                //--- Lying along the surface over the middle of his body; only a plunge from a height takes him under it for a moment.
                at.X = (float)Math.Round(position.X + (bodyWidth / 2.0f) - (artWidth / 2.0f));
                at.Y = (float)Math.Round(Math.Max(swimmingIn.SurfaceY, CollisionRectangle.Top - 10) - SwimWaterY);
            }
            else if (currentState == SpriteState.Tread && swimmingIn != null)
            {
                //--- Upright over the middle of his body, the surface across his chest.
                float middle = position.X + (bodyWidth / 2.0f);
                at.X = (float)Math.Round(middle - (flipped ? artWidth - TreadHipX : TreadHipX));
                at.Y = (float)Math.Round(Math.Max(swimmingIn.SurfaceY, CollisionRectangle.Top - 10) - TreadWaterY);
            }
            else if (currentState == SpriteState.SwingRope && AttachedRope != null)
            {
                //--- Hands on the rope's end, and turned the rest of the way the frame's own tilt does not cover.
                float drawn = SwingDegrees[Math.Min(drivenFrame, SwingDegrees.Length - 1)] * (flipped ? -1.0f : 1.0f);
                at = AttachedRope.Hand;
                turn = MathHelper.ToRadians(SwingLean() - drawn);
                origin = flipped ? new Vector2(artWidth - SwingGrip.X, SwingGrip.Y) : SwingGrip;
            }
        }
    }
}
