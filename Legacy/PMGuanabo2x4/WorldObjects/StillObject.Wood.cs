using System;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Sprites;

namespace PMGuanabo2x4
{
    /// <summary>Old wood: broken by weight from above as well as by blows, visibly shaken by a blow it survives, and what it hides.</summary>
    public partial class StillObject
    {
        /// <summary>Breaks when the player or a crate drops onto it from at least this many pixels. Zero never.</summary>
        public float BreaksUnder { get; set; }

        /// <summary>For a crate: breaks itself landing from a drop of at least this many pixels. Zero never.</summary>
        public float BreaksOnLanding { get; set; }

        /// <summary>Asked to break outside the combat pass; the level breaks it on its next sweep, with the same crash and signal a last shot gets.</summary>
        public bool BreakRequested { get; private set; }

        /// <summary>Neither drawn nor solid until its HiddenUntil signal: what a crate is holding.</summary>
        public bool Hidden { get; set; }

        /// <summary>A ledge jumped up through from below and dropped through with Down and jump: solid only to what comes down onto its top.</summary>
        public bool OneWay { get; set; }

        /// <summary>The share of his top speed he keeps while standing on it; mud. Zero does not slow.</summary>
        public float Slows { get; set; }

        /// <summary>How well feet hold on it, 0 to 1. One is ground; wet bark is less.</summary>
        public float Grip { get; set; } = 1.0f;

        /// <summary>How far into its top a body's feet may already be and still count as coming down onto it.</summary>
        private const int OneWayTolerance = 4;

        protected bool LandsOnOneWay(Sprite sprite)
        {
            //--- Falling, a ledge steps him up onto it as a solid one would, so a jump that just reaches it from the side still lands.
            return sprite.previousBottom <= CollisionRectangle.Top + Math.Max(OneWayTolerance, sprite.StepHeight)
                && sprite.CurrentVelocity.Y >= 0.0f
                && !sprite.DropsThroughOneWays;
        }

        private float joltRemaining;

        /// <summary>Key-line cracks laid over a breakable that has taken a blow; the second once half its toughness is gone.</summary>
        public static Texture2D[] CrackPlates;

        /// <summary>Draws the cracks its blows have made, stretched over its box and just in front of it.</summary>
        public void DrawCracks(SpriteBatch spriteBatch)
        {
            if (damageTaken <= 0 || Toughness <= 0 || Broken || CrackPlates == null || Cracked != null)
            {
                return;
            }

            Texture2D plate = CrackPlates[damageTaken * 2 >= Toughness ? 1 : 0];
            Rectangle box = CollisionRectangle;
            box.Offset((int)JoltOffset.X, 0);

            spriteBatch.Draw(plate, box, null, Color.White, 0.0f, Vector2.Zero, SpriteEffects.None, Math.Max(0.0f, DrawDepth - 0.0002f));
        }

        private const float JoltSeconds = 0.18f;
        private const float JoltPixels = 3.0f;

        public void RequestBreak(string why)
        {
            if (BreakRequested || Broken)
            {
                return;
            }

            BreakRequested = true;

            if (Game2x4.Trace != null)
            {
                Game2x4.Trace.WriteLine("    " + (Id ?? Intent.ToString()) + " breaking: " + why);
            }
        }

        /// <summary>A blow it took and survived: it shakes, so the next one is seen to be closer to the last.</summary>
        public void Jolt()
        {
            joltRemaining = JoltSeconds;
        }

        /// <summary>Whole pixels sideways to draw it at while it shakes.</summary>
        protected Vector2 JoltOffset
        {
            get
            {
                if (joltRemaining <= 0.0f)
                {
                    return Vector2.Zero;
                }

                float strength = joltRemaining / JoltSeconds;
                return new Vector2((float)Math.Round(Math.Sin(joltRemaining * 90.0f) * JoltPixels * strength), 0.0f);
            }
        }

        private void UpdateJolt(float elapsed)
        {
            if (joltRemaining > 0.0f)
            {
                joltRemaining = Math.Max(0.0f, joltRemaining - elapsed);
            }
        }

        /// <summary>Called as a body is stood on top of it; a drop from high enough breaks it.</summary>
        private void NoteHeavyLanding(Sprite sprite, Vector2 depth)
        {
            UserControlledSprite player = sprite as UserControlledSprite;

            if (BreaksUnder <= 0.0f || depth.Y >= 0.0f || player == null || player.DropHeight < BreaksUnder)
            {
                return;
            }

            RequestBreak("the player dropped " + (int)player.DropHeight + "px onto it");
        }

        /// <summary>A crate came down on it from this many pixels.</summary>
        public void TakeDroppedLoad(float drop, string what)
        {
            if (BreaksUnder > 0.0f && drop >= BreaksUnder)
            {
                RequestBreak((what ?? "a body") + " dropped " + (int)drop + "px onto it");
            }
        }
    }
}
