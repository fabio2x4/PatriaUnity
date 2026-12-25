using System;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Models;
using PMGuanabo2x4.Sprites;

namespace PMGuanabo2x4
{
    /// <summary>A lever's arm on its pivot: it rocks as he strains at it, comes down with his hands as it gives, and swings back up once he lets go.</summary>
    public partial class StillObject
    {
        private LeverModel lever;
        private Texture2D arm;
        private UserControlledSprite hauler;
        private float thrown, throwSpeed;

        /// <summary>The swing back up: how hard its weight draws it, and how soon it settles.</summary>
        private const float LeverStiffness = 60.0f, LeverDamping = 7.0f;

        public void ConfigureLever(LeverModel model, Level level)
        {
            lever = model;
            arm = level.Content.Load<Texture2D>(@"Images\" + model.Arm);
        }

        /// <summary>He has taken hold of it.</summary>
        public void HauledBy(UserControlledSprite player)
        {
            hauler = lever == null ? null : player;
        }

        public void UpdateLever(float elapsed)
        {
            if (lever == null || elapsed <= 0.0f)
            {
                return;
            }

            if (hauler != null && !hauler.Exerting)
            {
                hauler = null;
            }

            if (hauler != null)
            {
                thrown = hauler.LeverThrow;
                throwSpeed = 0.0f;
                return;
            }

            throwSpeed += ((-thrown * LeverStiffness) - (throwSpeed * LeverDamping)) * elapsed;
            thrown += throwSpeed * elapsed;
        }

        private void DrawLever(SpriteBatch spriteBatch)
        {
            if (lever == null)
            {
                return;
            }

            Vector2 at = position + (new Vector2(lever.At[0], lever.At[1]) * scale);
            //--- Thrown it comes toward the view too, so it is seen shorter.
            Vector2 size = new Vector2(1.0f, MathHelper.Lerp(1.0f, lever.DownLength, Math.Max(0.0f, thrown))) * scale;
            float turn = MathHelper.ToRadians(MathHelper.Lerp(lever.Up, lever.Down, thrown));
            spriteBatch.Draw(arm, at, null, Tint * Presence, turn, new Vector2(lever.ArmAt[0], lever.ArmAt[1]), size, SpriteEffects.None, DrawDepth - 0.0000002f);
        }
    }
}
