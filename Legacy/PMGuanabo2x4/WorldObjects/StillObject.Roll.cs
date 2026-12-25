using System;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Models;

namespace PMGuanabo2x4
{
    /// <summary>A roll over about its long axis, seen from the side: one picture flattens edge-on as it lifts and is gone, the other opens out and settles.</summary>
    public partial class StillObject
    {
        private const float DefaultRollSeconds = 0.9f;

        /// <summary>How high it lifts at the middle of the roll, as a share of its height.</summary>
        private const float RollLift = 0.35f;

        private float rollClock = -1.0f;
        private float rollSeconds = DefaultRollSeconds;
        private bool rollingIn;
        private string rollLands;
        private Level rollLevel;

        /// <summary>True while it is rolling: neither solid nor stood on.</summary>
        public bool Rolling { get { return rollClock >= 0.0f; } }

        /// <summary>Wires the roll: out on RollsOn, or in as HiddenUntil shows it. One already fired before a checkpoint is simply done.</summary>
        public void ConfigureRoll(SpriteModelBase model, Level level)
        {
            rollLevel = level;
            rollSeconds = model.RollSeconds > 0.0f ? model.RollSeconds : DefaultRollSeconds;
            rollLands = model.RollLands;

            if (!string.IsNullOrWhiteSpace(model.RollsOn))
            {
                if (level.Events.HasFired(model.RollsOn))
                {
                    Hidden = true;
                    return;
                }

                level.Events.Subscribe(model.RollsOn, () => StartRoll(false));
            }

            if (model.RollsIn && !string.IsNullOrWhiteSpace(model.HiddenUntil) && !level.Events.HasFired(model.HiddenUntil))
            {
                level.Events.Subscribe(model.HiddenUntil, () => StartRoll(true));
            }
        }

        private void StartRoll(bool rollIn)
        {
            rollClock = 0.0f;
            rollingIn = rollIn;
            Game2x4.Trace?.WriteLine("    " + (Id ?? Intent.ToString()) + (rollIn ? " rolls in" : " rolls over"));
        }

        private void UpdateRoll(float elapsed)
        {
            if (rollClock < 0.0f)
            {
                return;
            }

            rollClock += elapsed;
            float end = rollingIn ? rollSeconds : rollSeconds * 0.5f;

            if (rollClock < end)
            {
                return;
            }

            rollClock = -1.0f;

            if (!rollingIn)
            {
                Hidden = true;
                return;
            }

            rollLevel?.SolidsChanged();
            Game2x4.Trace?.WriteLine("    " + (Id ?? Intent.ToString()) + " settles");

            if (!string.IsNullOrWhiteSpace(rollLands))
            {
                rollLevel?.Events.Publish(rollLands);
            }
        }

        /// <summary>Its picture as far through the roll as it is, squashed about its middle and lifted; false when it is not rolling.</summary>
        private bool DrawRolled(SpriteBatch spriteBatch)
        {
            if (rollClock < 0.0f)
            {
                return false;
            }

            //--- Out flattens over the first half, in opens out over the second; the lift peaks between them.
            float a = MathHelper.Pi * rollClock / rollSeconds;
            float open = rollingIn ? -(float)Math.Cos(a) : (float)Math.Cos(a);

            if (open <= 0.0f)
            {
                return true;
            }

            float h = textureImage.Height * scale;
            Vector2 at = position + JoltOffset + new Vector2(0.0f, (h * (1.0f - open) * 0.5f) - (h * RollLift * (float)Math.Sin(a)));
            spriteBatch.Draw(textureImage, at, null, Color.White, 0.0f, Vector2.Zero, new Vector2(scale, scale * open), SpriteEffects.None, DrawDepth);
            return true;
        }
    }
}
