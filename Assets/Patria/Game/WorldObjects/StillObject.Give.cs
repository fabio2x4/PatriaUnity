using System;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Models;
using PMGuanabo2x4.Sprites;

namespace PMGuanabo2x4
{
    /// <summary>Give: a solid that sinks under weight and eases back, a mushroom cap or a plank on two stones.</summary>
    public partial class StillObject
    {
        private bool gives;
        private float giveDepth;
        private float giveImpact;
        private float giveReturn;
        private float giveBounce;
        private float giveSquash;
        private Level giveLevel;

        /// <summary>Where it rests unloaded, in world Y.</summary>
        private float restY;

        /// <summary>How far it has sunk, in pixels; negative while a bounce carries it above rest.</summary>
        private float sink;
        private float sinkSpeed;

        /// <summary>Of the sink, the part taken by flattening rather than moving; the top drops either way.</summary>
        private int squashPixels;

        private bool riddenNow;
        private bool riddenBefore;
        private float landingSpeed;
        private int giveTraceTick;

        /// <summary>A loaded give presses down this fast; a critically damped spring at this rate settles in about a fifth of a second.</summary>
        private const float PressRate = 30.0f;

        /// <summary>Most a load can press it, in multiples of its Give, however much is piled on.</summary>
        private const float MaxLoad = 2.0f;

        /// <summary>Most it can sink at all, impact included, in multiples of its Give.</summary>
        private const float MaxSink = 3.0f;

        /// <summary>Extra sink from the last landing, fading out.</summary>
        private float impactSink;
        private bool watchingPeak;

        /// <summary>Seconds for a landing's extra sink to fade to a third.</summary>
        private const float ImpactFade = 0.2f;

        public const float DefaultGiveImpact = 1.5f;
        public const float DefaultGiveReturn = 0.8f;

        public bool Gives { get { return gives; } }

        public void ConfigureGive(SpriteModelBase model, Level level)
        {
            gives = model.Give > 0.0f;
            giveDepth = model.Give;
            giveImpact = model.GiveImpact > 0.0f ? model.GiveImpact : DefaultGiveImpact;
            giveReturn = model.GiveReturn > 0.0f ? model.GiveReturn : DefaultGiveReturn;
            giveBounce = MathHelper.Clamp(model.GiveBounce, 0.0f, 1.0f);
            giveSquash = MathHelper.Clamp(model.GiveSquash, 0.0f, 1.0f);
            giveLevel = level;
            restY = position.Y;
        }

        /// <summary>Called as a body is separated from it vertically; a body pushed up is standing on it.</summary>
        private void NoteGiveRider(Sprite sprite, Vector2 depth)
        {
            if (!gives || depth.Y >= 0.0f || !(sprite is UserControlledSprite))
            {
                return;
            }

            if (!riddenBefore)
            {
                landingSpeed = Math.Max(landingSpeed, sprite.CurrentVelocity.Y);
            }

            riddenNow = true;
        }

        //--- After the player has moved and collided this frame, so riddenNow is this frame's answer.
        private void UpdateGive(float elapsed)
        {
            if (!gives || elapsed <= 0.0f)
            {
                return;
            }

            float load = (riddenNow ? 1.0f : 0.0f) + CrateLoad();

            //--- A landing deepens where it is pressed to, briefly; a kick to its speed is eaten by the damping in a frame.
            if (riddenNow && !riddenBefore && landingSpeed > 0.0f)
            {
                impactSink = Math.Max(impactSink, (landingSpeed / 100.0f) * giveImpact);
                watchingPeak = true;

                if (Game2x4.Trace != null)
                {
                    Game2x4.Trace.WriteLine("    give " + (Id ?? Intent.ToString()) + " landed on at " + (int)landingSpeed + " px/s");
                }
            }

            impactSink *= (float)Math.Exp(-elapsed / ImpactFade);

            //--- Down fast and up slow: one spring either slams down too slowly or springs back too fast.
            float target = (giveDepth * Math.Min(load, MaxLoad)) + impactSink;
            bool pressing = load > 0.0f && target >= sink;
            float rate = pressing ? PressRate : 5.0f / giveReturn;
            float damping = pressing ? 1.0f : 1.0f - (0.85f * giveBounce);

            sinkSpeed += ((rate * rate * (target - sink)) - (2.0f * damping * rate * sinkSpeed)) * elapsed;
            sink = MathHelper.Clamp(sink + (sinkSpeed * elapsed), -giveDepth, giveDepth * MaxSink);

            if (watchingPeak && sinkSpeed <= 0.0f)
            {
                watchingPeak = false;

                if (Game2x4.Trace != null)
                {
                    Game2x4.Trace.WriteLine("    give " + (Id ?? Intent.ToString()) + " deepest " + sink.ToString("F1"));
                }
            }

            int oldTop = CollisionRectangle.Top;
            int whole = (int)Math.Round(sink);
            int squash = whole > 0 ? (int)Math.Round(whole * giveSquash) : 0;

            position.Y = restY + (whole - squash);
            squashPixels = squash;
            Displacement = new Vector2(0.0f, CollisionRectangle.Top - oldTop);

            //--- He goes with it, or a quick press drops it out from under him for a frame and he reads as falling.
            if (riddenNow && Displacement.Y != 0.0f && Player != null)
            {
                Player.Position = new Vector2(Player.Position.X, Player.Position.Y + Displacement.Y);
            }

            riddenBefore = riddenNow;
            riddenNow = false;
            landingSpeed = 0.0f;

            if (Game2x4.Trace != null && (whole != 0 || riddenBefore) && ++giveTraceTick % 10 == 0)
            {
                Game2x4.Trace.WriteLine("    give " + (Id ?? Intent.ToString()) + " sink " + sink.ToString("F1") + " load " + load.ToString("F1"));
            }
        }

        /// <summary>Weight of the crates resting on it, the player counting as one.</summary>
        private float CrateLoad()
        {
            if (giveLevel == null)
            {
                return 0.0f;
            }

            float load = 0.0f;

            for (int i = 0; i < giveLevel.StillObjects.Count; i++)
            {
                PushableObject crate = giveLevel.StillObjects[i] as PushableObject;

                if (crate != null && ReferenceEquals(crate.Support, this))
                {
                    load += Math.Max(crate.Weight, 0.5f);
                }
            }

            return load;
        }

        /// <summary>Flattened by the squash and widened a little to keep its bulk, standing on its own base.</summary>
        private void DrawSquashed(SpriteBatch spriteBatch)
        {
            float height = textureImage.Height * scale;
            float flatten = (height - squashPixels) / height;
            float widen = 1.0f + (0.5f * squashPixels / height);
            Vector2 drawScale = new Vector2(scale * widen, scale * flatten);
            Vector2 where = new Vector2(position.X - (textureImage.Width * (drawScale.X - scale) * 0.5f), position.Y + squashPixels);

            spriteBatch.Draw(textureImage, where, null, Color.White, rotation, Vector2.Zero, drawScale, SpriteEffects.None, DrawDepth);
        }
    }
}
