using System;

namespace PMGuanabo2x4.Sprites
{
    /// <summary>Stood a while with nothing asked of him (Fabio, 2026-12-12), he scratches his head, yawns, stretches or scuffs a foot, and
    /// stands again. A fidget is only a picture of standing: every update starts him standing, so anything asked ends it as it ends Stand.</summary>
    public partial class UserControlledSprite
    {
        private static readonly SpriteState[] Fidgets = { SpriteState.Scratch, SpriteState.Yawn, SpriteState.Stretch, SpriteState.Scuff };

        /// <summary>Standing this long before the first fidget; after one, FidgetGapSeconds and up to as many again.</summary>
        private const float BoredSeconds = 10.0f;
        private const float FidgetGapSeconds = 6.0f;

        /// <summary>Each fidget frame (tools/sprites/marti_poses.py scratch, yawn, stretch, scuff).</summary>
        private const float FidgetFrameSeconds = 0.1f;

        /// <summary>The Stand frame a fidget may start from: the row's sway and breath are at rest there, as on every fidget's first and last frame.</summary>
        private const int StandRestFrame = 0;

        private float boredFor;
        private float boredAt = BoredSeconds;
        private float fidgetClock;
        private SpriteState fidget = SpriteState.Unknown;
        private SpriteState lastFidget = SpriteState.Unknown;
        private bool stoodThisUpdate;

        private static bool IsFidget(SpriteState state)
        {
            return Array.IndexOf(Fidgets, state) >= 0;
        }

        /// <summary>At the top of each update: whatever fidget he was in, the rest of the update sees him standing.</summary>
        private void StandFromFidget()
        {
            if (IsFidget(currentState))
            {
                currentState = SpriteState.Stand;
            }
        }

        /// <summary>True while nothing about him rules a fidget out: empty hands, free, not held for a scene.</summary>
        private bool MayFidget
        {
            get { return Held == null && HeldBy == null && Gripped == null && !StandingStill && !Mounted && !InWater && (WadingIn == null || !WadingIn.Mire); }
        }

        /// <summary>His standing pose this update: the Stand row breathing, or a fidget once he has stood long enough.</summary>
        private void PoseStanding(float elapsed)
        {
            stoodThisUpdate = true;
            standClock += elapsed;
            boredFor += elapsed;

            if (fidget == SpriteState.Unknown && boredFor >= boredAt && MayFidget)
            {
                int at = Cycle(standClock, StandFrameSeconds, SpriteState.Stand);
                SpriteState next = at == StandRestFrame ? Pick() : SpriteState.Unknown;

                if (next != SpriteState.Unknown)
                {
                    fidget = next;
                    lastFidget = next;
                    fidgetClock = 0.0f;
                    Trace("fidgets, " + next);
                }
            }

            if (fidget != SpriteState.Unknown)
            {
                int frame = (int)(fidgetClock / FidgetFrameSeconds);
                fidgetClock += elapsed;

                if (frame < sheetStatesInfo[RowFor(fidget)].FrameLength && MayFidget)
                {
                    Pose(fidget, frame);
                    return;
                }

                //--- Back on Stand's first frame, which every fidget ends on.
                fidget = SpriteState.Unknown;
                standClock = 0.0f;
                boredFor = 0.0f;
                boredAt = FidgetGapSeconds * (1.0f + (float)Game2x4.rnd.NextDouble());
            }

            Pose(SpriteState.Stand, Cycle(standClock, StandFrameSeconds, SpriteState.Stand));
        }

        /// <summary>A fidget his sheet has, never the last one twice running; Unknown when it has none.</summary>
        private SpriteState Pick()
        {
            SpriteState[] rows = Array.FindAll(Fidgets, s => Has(s) && s != lastFidget);

            if (rows.Length == 0)
            {
                return Has(lastFidget) ? lastFidget : SpriteState.Unknown;
            }

            return rows[Game2x4.rnd.Next(rows.Length)];
        }

        /// <summary>After the pose is chosen: any update he did not simply stand, the wait starts over.</summary>
        private void BoredUnlessStood()
        {
            if (!stoodThisUpdate)
            {
                boredFor = 0.0f;
                boredAt = BoredSeconds;
                fidget = SpriteState.Unknown;
            }

            stoodThisUpdate = false;
        }
    }
}
