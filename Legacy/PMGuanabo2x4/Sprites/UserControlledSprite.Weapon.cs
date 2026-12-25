using System;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Models;

namespace PMGuanabo2x4.Sprites
{
    /// <summary>
    /// What he swings, drawn live in his fist (Fabio, 2026-12-15): the Machete row is baked with an empty hand and each frame's Weapon,
    /// so the machete and Martí's stick share it. The stick is his until the machete in la cueva; Maceo and Gómez always have the machete.
    /// </summary>
    public partial class UserControlledSprite
    {
        //--- The machete's picture and the stick's share one frame (tools/ballpen/machete.py): the hand's grip, the point, and the
        //--- weapon's length grip to point in sheet pixels.
        private static readonly Vector2 WeaponGrip = new Vector2(32.0f, 22.0f);
        private static readonly Vector2 WeaponTip = new Vector2(236.0f, 20.0f);
        private const float WeaponReach = 51.0f;

        /// <summary>The stick held longer than the machete: a stout cudgel, never a wand (Fabio, 2026-12-15).</summary>
        private const float StickLength = 66.0f;
        private const string MacheteTexture = "BP1760MACHETE", StickTexture = "BP1888STICK";

        /// <summary>The Machete row's frames before the blade is in his hand: it is still at his belt.</summary>
        private const int TuckedFrames = 2;

        /// <summary>Carried, the blade's turn off his forearm (shoulder to fist): the wrist cocked, so it points ahead of a hanging arm.</summary>
        private const float CarryCock = 72.0f;

        /// <summary>His shoulder's height in a frame, sheet pixels from its top (marti_poses: the hip at 82, the torso over it).</summary>
        private const float ShoulderY = 40.0f;

        private Texture2D machetePicture, stickPicture;

        /// <summary>True while the swing under way is the stick's, which strikes as a kick does and cuts nothing.</summary>
        private bool swingingStick;

        /// <summary>He has a row to swing with: the machete if he carries it, else his stick.</summary>
        public bool CanSwing { get { return Has(SpriteState.Machete); } }

        /// <summary>A man baked with the vaina on his hip (Maceo, Gómez): before it is drawn, the blade is in the baked vaina.</summary>
        private bool WearsVaina { get { return Pages.Mark("Machete", 0.0f) > 0.0f; } }

        /// <summary>The stick's blow, his full height ahead of him on the frame it lands; empty otherwise.</summary>
        private Rectangle StickReach
        {
            get { return blade == Blade.Swinging && swingingStick && ChopStep(bladeClock) == BlowStep ? BladeAhead : Rectangle.Empty; }
        }

        /// <summary>The weapon in his fist, or at his belt before he draws it, between his body and his near arm; true when drawn.</summary>
        private bool DrawWeapon(SpriteBatch spriteBatch, in SpriteSheetState shown)
        {
            float[][] weapon = shown.Weapon;

            if (blade == Blade.Carried)
            {
                return DrawCarriedWeapon(spriteBatch, shown);
            }

            if (shown.State != SpriteState.Machete || weapon == null || currentFrame.X < 0 || currentFrame.X >= weapon.Length || CurrentLevel == null)
            {
                return false;
            }

            if (currentFrame.X < TuckedFrames && WearsVaina)
            {
                return false;
            }

            bool stick = swingingStick || !HasMachete;
            Texture2D art = WeaponPicture(stick);

            if (art == null)
            {
                return false;
            }

            float[] w = weapon[currentFrame.X];
            ArtPlacement(out Vector2 at, out _, out _);
            Vector2 fist = new Vector2(at.X + (Flipped ? artWidth - w[0] : w[0]), at.Y + w[1]);
            float angle = MathHelper.ToRadians(w[2]);
            Vector2 origin = new Vector2(Flipped ? art.Width - WeaponGrip.X : WeaponGrip.X, WeaponGrip.Y);
            float size = scale * (stick ? StickLength : WeaponReach) / Vector2.Distance(WeaponGrip, WeaponTip);
            spriteBatch.Draw(art, fist, null, IsInvulnerable ? Color.LightCoral : Inks.Player, Flipped ? -angle : angle, origin, size, FlipSpriteEffect,
                DrawDepth - HeldDepth);
            return true;
        }

        /// <summary>Carried through a walk, a run, a jump or standing: in the fist the row's Grip gives, turned off his forearm.</summary>
        private bool DrawCarriedWeapon(SpriteBatch spriteBatch, in SpriteSheetState shown)
        {
            if (shown.Carry != null || shown.Grip == null || currentFrame.X < 0 || currentFrame.X >= shown.Grip.Length || CurrentLevel == null
                || Array.IndexOf(CarryRows, shown.State) < 0)
            {
                return false;
            }

            bool stick = swingingStick || !HasMachete;
            Texture2D art = WeaponPicture(stick);

            if (art == null)
            {
                return false;
            }

            int[] g = shown.Grip[currentFrame.X];
            float shoulderX = shown.HipX > 0 ? shown.HipX : (shown.Body > 0 ? shown.Body : shown.FrameWidth) / 2.0f;
            float arm = MathHelper.ToDegrees((float)Math.Atan2(g[1] - ShoulderY, g[0] - shoulderX));
            float angle = MathHelper.ToRadians(arm - CarryCock);
            ArtPlacement(out Vector2 at, out _, out _);
            Vector2 fist = GripAt(at);
            Vector2 origin = new Vector2(Flipped ? art.Width - WeaponGrip.X : WeaponGrip.X, WeaponGrip.Y);
            float size = scale * (stick ? StickLength : WeaponReach) / Vector2.Distance(WeaponGrip, WeaponTip);
            spriteBatch.Draw(art, fist, null, IsInvulnerable ? Color.LightCoral : Inks.Player, Flipped ? -angle : angle, origin, size, FlipSpriteEffect,
                DrawDepth - HeldDepth);
            return true;
        }

        private Texture2D WeaponPicture(bool stick)
        {
            string name = stick ? StickTexture : MacheteTexture;
            ref Texture2D art = ref stick ? ref stickPicture : ref machetePicture;

            if (art == null && Level.HasAsset(@"Images\" + name))
            {
                art = CurrentLevel.Content.Load<Texture2D>(@"Images\" + name);
            }

            return art;
        }
    }
}
