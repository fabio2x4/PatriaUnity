using System;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Audio;
using PMGuanabo2x4.Services;

namespace PMGuanabo2x4
{
    /// <summary>The wind's sound over a chapter (Chapter.Wind, L6's loma): our own loop (tools/audio/wind.py), louder in gusts and higher up.</summary>
    public partial class Level
    {
        private SoundEffectInstance wind;
        private bool windAsked;
        private float windClock;

        private void UpdateWind(float elapsed)
        {
            float strength = Chapter?.Wind ?? 0.0f;

            if (strength <= 0.0f)
            {
                return;
            }

            if (!windAsked)
            {
                windAsked = true;
                wind = AudioManager.Loop("Wind");
                Game2x4.Trace?.WriteLine("    the wind " + (wind != null ? "starts" : "cannot play"));
            }

            if (wind == null)
            {
                return;
            }

            //--- Gusts of its own over the loop's, and louder the higher he climbs over the valley floor (y 700).
            windClock += elapsed;
            float gust = 0.75f + (0.25f * (float)Math.Sin(windClock * 0.37f) * (float)Math.Sin(windClock * 0.11f + 1.3f));
            float height = MathHelper.Clamp((700.0f - Player.CollisionRectangle.Bottom) / 1400.0f, 0.0f, 1.0f);
            wind.Volume = MathHelper.Clamp(strength * gust * (0.6f + (0.4f * height)), 0.0f, 1.0f);
        }

        private void StopWind()
        {
            wind?.Stop();
            wind?.Dispose();
            wind = null;
            windAsked = false;
        }
    }
}
