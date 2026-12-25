using System;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Models;

namespace PMGuanabo2x4
{
    /// <summary>A picture that comes to its place from where the last one stood: a boulder rolled off, a pole drawn from a gate, a lid thrown up, a wire let fall.</summary>
    public partial class StillObject
    {
        /// <summary>Turns a spring makes about its rest before it is still, and how fast they die.</summary>
        private const float SpringTurns = 3.0f;
        private const float SpringFade = 4.0f;

        private ArriveModel arrive;
        private Level arriveLevel;
        private Texture2D arriveWas;

        /// <summary>Seconds since its signal, its delay taken off; null until the signal comes.</summary>
        private float? arriveClock;
        private bool arrived;

        /// <summary>True from its signal until it is in its place: not solid yet.</summary>
        public bool Arriving { get { return arrive != null && arriveClock.HasValue && !arrived; } }

        /// <summary>Wires the coming; one whose signal fired before a checkpoint is simply there.</summary>
        public void ConfigureArrive(ArriveModel model, string on, Level level)
        {
            arrive = model;
            arriveLevel = level;
            arriveWas = string.IsNullOrWhiteSpace(model.Was) ? null : level.Content.Load<Texture2D>(@"Images\" + model.Was);
            arrived = level.Events.HasFired(on);

            if (!arrived)
            {
                level.Events.Subscribe(on, () => arriveClock = arriveClock ?? -model.Delay);
            }
        }

        private void UpdateArrive(float elapsed)
        {
            if (!Arriving)
            {
                return;
            }

            arriveClock += elapsed;

            if (arriveClock < arrive.Seconds)
            {
                return;
            }

            arrived = true;
            arriveLevel?.SolidsChanged();

            if (arrive.Dust)
            {
                Rectangle whole = PictureRectangle;
                arriveLevel?.Puff(new Rectangle(whole.X, whole.Bottom - (whole.Height / 4), whole.Width, whole.Height / 4));
            }

            Game2x4.Trace?.WriteLine("    " + (Id ?? Intent.ToString()) + " comes to rest");
        }

        /// <summary>How much of the way is left, 1 to 0; a spring goes past its rest and back.</summary>
        private float ArriveLeft()
        {
            if (arrived)
            {
                return 0.0f;
            }

            float t = MathHelper.Clamp((arriveClock ?? 0.0f) / arrive.Seconds, 0.0f, 1.0f);
            switch (arrive.Way)
            {
                case ArriveWay.Falls:
                    return 1.0f - (t * t);
                case ArriveWay.Springs:
                    return (float)(Math.Exp(-SpringFade * t) * Math.Cos(MathHelper.TwoPi * SpringTurns * t)) * (1.0f - t);
                default:
                    return 1.0f - MathHelper.SmoothStep(0.0f, 1.0f, t);
            }
        }

        /// <summary>Its picture as far along as it is; false for one that lies square in its place, which is drawn as ever.</summary>
        private bool DrawArriving(SpriteBatch spriteBatch)
        {
            if (arrive == null || Presence <= 0.0f || SideGone || (arrived && arrive.Rests == 0.0f))
            {
                return false;
            }

            float left = ArriveLeft();
            Vector2 about = arrive.About != null ? new Vector2(arrive.About[0], arrive.About[1]) : new Vector2(Width, Height) * 0.5f;
            Vector2 from = arrive.From != null ? new Vector2(arrive.From[0], arrive.From[1]) : Vector2.Zero;
            Vector2 stretch = arrive.Stretch != null ? Vector2.Lerp(Vector2.One, new Vector2(arrive.Stretch[0], arrive.Stretch[1]), left) : Vector2.One;
            float angle = MathHelper.ToRadians(MathHelper.Lerp(arrive.Rests, arrive.Degrees, left));
            Vector2 at = position + (about * scale) + (from * left) + JoltOffset;
            Texture2D picture = textureImage;

            if (arriveWas != null && left > 0.5f)
            {
                //--- The first half of the way it is still the old picture, turned on from how that one stood.
                at.Y += ((Height - about.Y) - (arriveWas.Height * 0.5f)) * scale;
                about = new Vector2(arriveWas.Width, arriveWas.Height) * 0.5f;
                angle = MathHelper.ToRadians(arrive.Degrees * (left - 1.0f));
                picture = arriveWas;
            }

            if (arrive.Grounded)
            {
                //--- Raised so its lowest corner rolls on the ground and not under it.
                at.Y -= (LowestCorner(picture, about, angle) - (picture.Height - about.Y)) * scale;
            }

            int foot = Math.Min(arrive.Foot, picture.Height);
            Color colour = Tint * Presence;
            spriteBatch.Draw(picture, at, new Rectangle(0, 0, picture.Width, picture.Height - foot), colour, angle, about, stretch * scale, SpriteEffects.None, DrawDepth);
            if (foot > 0)
            {
                spriteBatch.Draw(picture, position + new Vector2(0.0f, (picture.Height - foot) * scale), new Rectangle(0, picture.Height - foot, picture.Width, foot), colour, 0.0f,
                    Vector2.Zero, scale, SpriteEffects.None, DrawDepth);
            }

            return true;
        }

        private static float LowestCorner(Texture2D picture, Vector2 about, float angle)
        {
            float s = (float)Math.Sin(angle), c = (float)Math.Cos(angle);
            float across = Math.Max(-about.X * s, (picture.Width - about.X) * s);
            float down = Math.Max(-about.Y * c, (picture.Height - about.Y) * c);
            return across + down;
        }
    }
}
