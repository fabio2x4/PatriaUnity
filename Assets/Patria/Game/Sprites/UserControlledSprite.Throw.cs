using System;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using Microsoft.Xna.Framework.Input;

namespace PMGuanabo2x4.Sprites
{
    /// <summary>A at stones stoops for one; D winds up and holds the arm back, let go throws it, farther the longer it was held.</summary>
    public partial class UserControlledSprite
    {
        /// <summary>Longest wind-up that still adds to the throw.</summary>
        private const float MostCharge = 0.7f;

        /// <summary>Speed of a tossed and of a hurled stone.</summary>
        private const float LeastThrow = 450.0f, MostThrow = 1100.0f;

        /// <summary>The throw goes this far above level, forward.</summary>
        private const float ThrowDegrees = 38.0f;

        /// <summary>Each frame raising the arm, and each from the arm coming over to standing again.</summary>
        private const float WindUpFrameSeconds = 0.07f, ReleaseFrameSeconds = 0.06f;

        //--- Where SS003MARTI row 23 sits in its cells, as tools/sprites/marti_poses.py poses it.
        /// <summary>Where he stands in every Throw cell.</summary>
        private const int ThrowFeetX = 41;

        /// <summary>The frame held while he winds up, the one the stone leaves his hand in, and his fist in each until then.</summary>
        private const int WindUpFrame = 2, ReleaseFrame = 4;
        private static readonly Point[] ThrowHand = { new Point(63, 75), new Point(68, 41), new Point(53, 25), new Point(81, 36), new Point(97, 34) };

        /// <summary>Where his throwing hand is, from his middle and his top, standing.</summary>
        private static readonly Vector2 HandAt = new Vector2(22, 68);

        /// <summary>Seconds D has been held for this throw, or below zero when he is not winding up.</summary>
        private float charge = -1.0f;

        /// <summary>Seconds since he let go of D, or below zero; the strength it was let go at; whether the stone has gone.</summary>
        private float releasing = -1.0f;
        private float releaseStrength;
        private bool stoneGone;

        /// <summary>Each Crouch frame of the stoop for a stone, down to the hand on the ground and back up.</summary>
        private const float StoopFrameSeconds = 0.04f;

        /// <summary>After a stone is taken or thrown, how long before he can take another: one press never gives two.</summary>
        private const float StoneRest = 0.5f;

        /// <summary>Seconds into the stoop, or below zero; whether this stoop has the stone yet; whether he was crouched for it.</summary>
        private float stooping = -1.0f;
        private bool stoopTook;
        private bool stoopCrouched;

        /// <summary>Crouched, the stoop is his near hand down from the knee to the ground and back: the Crouch frames it plays, each
        /// for CrouchedStoopSeconds, and the step whose end takes the stone.</summary>
        private static readonly int[] CrouchedStoop = { 4, 5, 5, 5, 4 };
        private const float CrouchedStoopSeconds = 0.06f;
        private const int CrouchedTakeStep = 2;

        private float stoneRest;

        /// <summary>True once D has been let go since the stone came into his hand; the throw wants a press of its own.</summary>
        private bool freshForThrow;

        /// <summary>What he has in his hand, by HeldModel Id: "stone", "orange", "fire", "leaves"; null when it is empty. One thing at a time.</summary>
        public string Held { get; private set; }

        /// <summary>Seconds what he holds still burns, or below zero for a thing that does not.</summary>
        public float HeldBurns { get; private set; } = -1.0f;

        /// <summary>True while he has something in his hand to throw.</summary>
        public bool HoldsStone { get { return Held != null; } }

        /// <summary>True from the stoop or the wind-up until he stands again.</summary>
        private bool Throwing { get { return charge >= 0.0f || releasing >= 0.0f || stooping >= 0.0f; } }

        /// <summary>Within his reach for a stone: his body and a little either side.</summary>
        private Rectangle StoneReach
        {
            get
            {
                Rectangle reach = CollisionRectangle;
                reach.Inflate(16, 0);
                return reach;
            }
        }

        /// <summary>Standing on something, his hands free and nothing on him.</summary>
        private bool Footing
        {
            get
            {
                return OnGround && Climbing == null && AttachedRope == null && !OnLedge && HeldBy == null && Gripped == null && !InWater
                    && !takingHit && !Dying;
            }
        }

        private void UpdateThrow(float elapsed)
        {
            bool held = Controls.Held(Act.Stone);
            stoneRest = Math.Max(0.0f, stoneRest - elapsed);
            freshForThrow |= !held;
            BurnHeld(elapsed);

            if (stooping >= 0.0f)
            {
                Stoop(elapsed);
            }
            else if (releasing >= 0.0f)
            {
                releasing += elapsed;
            }
            else if (!HoldsStone && Controls.Pressed(Act.Grab) && PryingAt == null && stoneRest <= 0.0f && Footing && FreeToAct && !Crouched
                && CurrentLevel.StoneAt(StoneReach) && !CurrentLevel.UseSpotAt(CollisionRectangle))
            {
                //--- Empty-handed at stones, A stoops for one, unless a use spot is under him.
                stooping = 0.0f;
                stoopTook = false;
                stoopCrouched = false;
            }
            else if (!HoldsStone && Controls.Pressed(Act.Grab) && PryingAt == null && stoneRest <= 0.0f && Footing && Crouched && !GoingDown
                && !LyingDown && !StandingStill && CurrentLevel.StoneAt(StoneReach) && !CurrentLevel.UseSpotAt(CollisionRectangle))
            {
                //--- Crouched, he reaches down for it from where he is and stays down.
                stooping = 0.0f;
                stoopTook = false;
                stoopCrouched = true;
            }
            else if (!HoldsStone && held && freshForThrow && stoneRest <= 0.0f && Footing && FreeToAct && !Crouched && TakeFromBag())
            {
                //--- Nothing to stoop for: D takes a thing to throw out of the jolongo, an orange.
                freshForThrow = false;
                stoneRest = StoneRest;
            }
            else if (charge >= 0.0f && !Footing)
            {
                //--- Knocked or lifted out of it: the stone stays in his hand.
                charge = -1.0f;
            }
            else if (charge < 0.0f && held && freshForThrow && stoneRest <= 0.0f && HoldsStone && Footing && FreeToAct && !Crouched)
            {
                charge = 0.0f;
            }
            else if (charge >= 0.0f && held)
            {
                charge = Math.Min(MostCharge, charge + elapsed);
            }
            else if (charge >= 0.0f)
            {
                releaseStrength = charge / MostCharge;
                charge = -1.0f;
                releasing = 0.0f;
                stoneGone = false;
                stoneRest = StoneRest;
            }

            if (Throwing)
            {
                movement = 0.0f;
                Velocity.X = 0.0f;
            }
        }

        /// <summary>Down through the Crouch frames to the hand on the ground, the stone taken there, and back up.</summary>
        private void Stoop(float elapsed)
        {
            stooping += elapsed;

            if (!Footing)
            {
                stooping = -1.0f;
                return;
            }

            float take = stoopCrouched ? (CrouchedTakeStep + 1) * CrouchedStoopSeconds : (HandDownFrame + 1) * StoopFrameSeconds;

            if (!stoopTook && stooping >= take)
            {
                stoopTook = true;

                if (CurrentLevel.TakeStoneAt(StoneReach, out string kind, out float burns))
                {
                    Held = kind ?? "stone";
                    HeldBurns = burns;
                    freshForThrow = false;
                    stoneRest = StoneRest;
                    Trace("takes " + (Held == "stone" ? "a stone" : "the " + Held));
                }
            }

            if (StoopFrame() < 0)
            {
                stooping = -1.0f;
            }
        }

        /// <summary>The Crouch frame the stoop has reached: down to the hand on the ground, then back; below zero when he is up.</summary>
        private int StoopFrame()
        {
            if (stoopCrouched)
            {
                int at = (int)(stooping / CrouchedStoopSeconds);
                return at < CrouchedStoop.Length ? CrouchedStoop[at] : -1;
            }

            int step = (int)(stooping / StoopFrameSeconds);
            return step <= HandDownFrame ? step : (2 * HandDownFrame) - step;
        }

        /// <summary>The Throw frame for now, or the stoop for a stone: the arm going back and held there, or the throw played through; false when there is none.</summary>
        private bool PoseThrowing()
        {
            if (stooping >= 0.0f && StoopFrame() >= 0)
            {
                Pose(SpriteState.Crouch, StoopFrame());
                return true;
            }

            if (!Has(SpriteState.Throw))
            {
                return false;
            }

            if (charge >= 0.0f)
            {
                Pose(SpriteState.Throw, Math.Min(WindUpFrame, (int)(charge / WindUpFrameSeconds)));
                return true;
            }

            if (releasing < 0.0f)
            {
                return false;
            }

            int frame = WindUpFrame + 1 + (int)(releasing / ReleaseFrameSeconds);

            if (frame >= sheetStatesInfo[RowFor(SpriteState.Throw)].FrameLength)
            {
                releasing = -1.0f;
                return false;
            }

            Pose(SpriteState.Throw, frame);
            return true;
        }

        /// <summary>Sends the stone from his fist on the release frame, once the frame and its place are known.</summary>
        private void ReleaseStoneIfDue()
        {
            if (releasing < 0.0f || stoneGone || currentState != SpriteState.Throw || drivenFrame < ReleaseFrame)
            {
                return;
            }

            stoneGone = true;
            int side = currentLookAt == PlayerLookAtOrientation.Left ? -1 : 1;
            float speed = MathHelper.Lerp(LeastThrow, MostThrow, releaseStrength);
            float angle = MathHelper.ToRadians(ThrowDegrees);
            Vector2 velocity = new Vector2(side * (float)Math.Cos(angle), -(float)Math.Sin(angle)) * speed;

            CurrentLevel.ThrowStone(FistInThrow(ReleaseFrame), velocity, Held, HeldBurns);
            Held = null;
            HeldBurns = -1.0f;
        }

        /// <summary>His fist in a Throw frame, in the world.</summary>
        private Vector2 FistInThrow(int frame)
        {
            Vector2 at, origin;
            float turn;
            ArtPlacement(out at, out turn, out origin);
            //--- The fists the bake measured on the Throw row, or the ones measured on SS003MARTI before it did.
            bool baked = throwGrip != null && throwGrip.Length > 0;
            int k = Math.Min(frame, (baked ? throwGrip.Length : ThrowHand.Length) - 1);
            Point fist = baked ? new Point(throwGrip[k][0], throwGrip[k][1]) : ThrowHand[k];
            return new Vector2(at.X + (Flipped ? artWidth - fist.X : fist.X), at.Y + fist.Y);
        }

        /// <summary>Stowed in his belt or the jolongo while his hands are on something else: a ledge, a rope, roots, a crate, the water.</summary>
        private bool HeldStowed
        {
            get { return Climbing != null || AttachedRope != null || OnLedge || Gripped != null || HeldBy != null || InWater; }
        }

        /// <summary>How he carries what he holds, in the sheet's word for it; null with nothing in his hand or with it stowed.</summary>
        private string HeldCarry
        {
            get { return Held == null || HeldStowed ? null : Services.Backpack.Hand(Held)?.Carry ?? "Low"; }
        }

        /// <summary>The carry the row now showing was read for.</summary>
        private string rowCarry;

        /// <summary>True when the frame now showing says where his hand is.</summary>
        private bool Gripping
        {
            get { return !HeldStowed && currentSheetState.Grip != null && currentFrame.X >= 0 && currentFrame.X < currentSheetState.Grip.Length; }
        }

        /// <summary>His hand in the frame now showing, in the world, the frame drawn at a place.</summary>
        private Vector2 GripAt(Vector2 at)
        {
            int[] grip = currentSheetState.Grip[currentFrame.X];
            return new Vector2(at.X + (Flipped ? artWidth - grip[0] : grip[0]), at.Y + grip[1]);
        }

        /// <summary>Where what he holds is in the world: in his hand, or at his belt while it is stowed.</summary>
        public Vector2 HeldAt
        {
            get
            {
                int side = currentLookAt == PlayerLookAtOrientation.Left ? -1 : 1;
                Rectangle body = CollisionRectangle;

                if (HeldStowed)
                {
                    return new Vector2(body.Center.X - (side * BeltBehind), body.Top + beltHeight);
                }

                if (Gripping)
                {
                    ArtPlacement(out Vector2 at, out _, out _);
                    return GripAt(at);
                }

                if (currentState == SpriteState.Throw && drivenFrame >= 0 && drivenFrame < ThrowHand.Length)
                {
                    return FistInThrow(drivenFrame);
                }

                if (Crouched || currentState == SpriteState.Crawl || currentState == SpriteState.Crouch)
                {
                    return new Vector2(body.Center.X + (side * HandsAhead), body.Bottom - HandsUp);
                }

                return new Vector2(body.Center.X + (side * HandAt.X), body.Top + HandAt.Y);
            }
        }

        /// <summary>How far what he holds is turned: leaning ahead of him by its Tilt, back a little as he runs, back in his belt.</summary>
        private float HeldTurn
        {
            get
            {
                Services.HeldModel model = Services.Backpack.Hand(Held);
                int side = currentLookAt == PlayerLookAtOrientation.Left ? -1 : 1;

                if (model == null || model.Tilt == 0.0f || currentState == SpriteState.Throw)
                {
                    return 0.0f;
                }

                if (HeldStowed)
                {
                    return -side * 0.45f;
                }

                //--- A frame that places his hand has its own sway; without one it leans back a little as he runs.
                return (side * MathHelper.ToRadians(model.Tilt)) - (Gripping ? 0.0f : MathHelper.Clamp(Velocity.X * 0.0005f, -0.2f, 0.2f));
            }
        }

        /// <summary>His fist with what he holds in it, rising and falling with his step.</summary>
        private Vector2 HeldFist
        {
            get
            {
                Vector2 hand = HeldAt;
                bool walking = OnGround && !HeldStowed && !Gripping && Math.Abs(Velocity.X) > 1.0f;
                return walking ? hand + new Vector2(0.0f, 2.5f * (float)Math.Sin(Position.X * 0.09f)) : hand;
            }
        }

        /// <summary>Where the head of what he holds is, the torch's flame, and how far the flame trails behind his run.</summary>
        public Vector2 HeldHead(out float lean)
        {
            lean = MathHelper.Clamp(-Velocity.X * 0.0011f, -0.5f, 0.5f);
            Services.HeldModel model = Services.Backpack.Hand(Held);
            Texture2D art = model == null ? null : CurrentLevel.HeldTexture(Held);

            if (model == null || art == null || model.Flame <= 0.0f || model.FlameAt == null || model.FlameAt.Length < 2)
            {
                return HeldAt;
            }

            Vector2 from = new Vector2(model.FlameAt[0], model.FlameAt[1]) - HeldOrigin(model, art);
            from.X = Flipped ? -from.X : from.X;
            return HeldFist + Vector2.Transform(from, Matrix.CreateRotationZ(HeldTurn));
        }

        /// <summary>The point of its picture that sits in his hand.</summary>
        private Vector2 HeldOrigin(Services.HeldModel model, Texture2D art)
        {
            if (art == CurrentLevel.Pebble)
            {
                return new Vector2(art.Width / 2.0f, art.Height / 2.0f);
            }

            return model?.Grip != null && model.Grip.Length >= 2 ? new Vector2(model.Grip[0], model.Grip[1]) : new Vector2(art.Width / 2.0f, art.Height * 0.7f);
        }

        /// <summary>The belt, from his middle and his top: a hacho stuck in it goes on burning. The height is the sheet's Belt mark, less the collider's top.</summary>
        private const float BeltBehind = 10.0f, BeltHeight = 92.0f;
        private float beltHeight = BeltHeight;

        /// <summary>His fist in each Throw frame until the stone leaves it, from the sheet's Throw row; null for a sheet without one.</summary>
        private int[][] throwGrip;

        /// <summary>His hand is empty: thrown, put on a fire, burnt out.</summary>
        public void EmptyHand()
        {
            Held = null;
            HeldBurns = -1.0f;
            charge = -1.0f;
        }

        /// <summary>Something put into his hand, a hacho lit at a fire or an armful of leaves; what he held lies at his feet.</summary>
        public void TakeInHand(string kind)
        {
            if (string.IsNullOrWhiteSpace(kind))
            {
                return;
            }

            if (Held != null)
            {
                Rectangle body = CollisionRectangle;
                CurrentLevel.LayDown(Held, HeldBurns, new Vector2(body.Center.X, body.Bottom));
            }

            Services.HeldModel model = Services.Backpack.Hand(kind);
            Held = kind;
            HeldBurns = model != null && model.Burns > 0.0f ? model.Burns : -1.0f;
            charge = -1.0f;
            freshForThrow = false;
            stoneRest = StoneRest;
            Trace("takes the " + kind + " in his hand");
        }

        /// <summary>A thing to throw out of the jolongo, one of it spent: the first spent thing he has that names one.</summary>
        private bool TakeFromBag()
        {
            foreach (Services.ItemModel item in Services.Backpack.Items)
            {
                if (item.Spent && !string.IsNullOrWhiteSpace(item.Hand) && CurrentLevel.SpendItem(item.Id))
                {
                    TakeInHand(item.Hand);
                    return true;
                }
            }

            return false;
        }

        /// <summary>What burns in his hand burns down, and water puts it out, in the hand or in the belt.</summary>
        private void BurnHeld(float elapsed)
        {
            if (Held == null || HeldBurns < 0.0f)
            {
                return;
            }

            HeldBurns -= elapsed;
            Vector2 at = HeldAt;

            if (HeldBurns <= 0.0f)
            {
                Trace("the " + Held + " burned out in his hand");
                EmptyHand();
            }
            else if (CurrentLevel.WaterAt(new Rectangle((int)at.X - 3, (int)at.Y - 3, 6, 6)) != null)
            {
                Trace("the " + Held + " was put out by the water");
                EmptyHand();
            }
        }

        /// <summary>His depth to what he holds, and to his near arm over it: inside his own part of the depth, never past the next thing's.</summary>
        private const float HeldDepth = Depths.Part * 0.3f, NearArmDepth = Depths.Part * 0.6f;

        /// <summary>What he holds: in his hand in front of him, true then, so his near arm goes over it; a burning thing in his belt, behind him.</summary>
        private bool DrawHeldStone(SpriteBatch spriteBatch)
        {
            if (Held == null || CurrentLevel.Pebble == null || LyingDown || (HeldStowed && HeldBurns < 0.0f))
            {
                return false;
            }

            Texture2D art = CurrentLevel.HeldTexture(Held);
            Vector2 hand = HeldFist;
            float size = art == CurrentLevel.Pebble ? 0.8f : 1.0f;
            Vector2 origin = HeldOrigin(Services.Backpack.Hand(Held), art);
            origin.X = Flipped ? art.Width - origin.X : origin.X;
            float depth = HeldStowed ? DrawDepth + HeldDepth : DrawDepth - HeldDepth;
            spriteBatch.Draw(art, hand, null, CurrentLevel.HeldTint(Held), HeldTurn, origin, size, FlipSpriteEffect, depth);
            return !HeldStowed;
        }

        /// <summary>His near arm alone, cut by the bake from the frame he is drawn in, drawn again over what he holds: his fingers close on it, his arm goes round it.</summary>
        private void DrawNearArm(SpriteBatch spriteBatch, in SpriteSheetState shown, Vector2 placed, Vector2 origin, float turn, Vector2 drawScale)
        {
            Texture2D page = Pages.Front(shown, currentFrame.Y, currentFrame.X, out Rectangle source, out Rectangle box);

            if (page == null)
            {
                return;
            }

            //--- The same place, turn and scale as the frame; its origin moved by the box's corner, mirrored with him facing left.
            Vector2 boxOrigin = new Vector2(Flipped ? origin.X + box.Right - artWidth : origin.X - box.Left, origin.Y - box.Top);
            spriteBatch.Draw(page, placed, source, IsInvulnerable ? Color.LightCoral : Pages.InkOf(Inks.Player), turn, boxOrigin * density, drawScale / density,
                FlipSpriteEffect, DrawDepth - NearArmDepth);
        }
    }
}
