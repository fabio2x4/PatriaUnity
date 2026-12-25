using System.Collections.Generic;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Services.Presentation;
using PMGuanabo2x4.Models;

namespace PMGuanabo2x4
{
    /// <summary>A stretch of a chapter with a mood of its own: the colour taken down, mist low over the distance, one soft light, the edges closed in.</summary>
    public partial class Level
    {
        private List<float[]> moods = new List<float[]>();
        private List<HazeSpanModel> hazes = new List<HazeSpanModel>();
        private readonly List<MistBand> mists = new List<MistBand>();
        private readonly List<LeafFall> leafFalls = new List<LeafFall>();

        /// <summary>The chapter's own haze; the haze drawn this frame is it, or a span's colour eased in.</summary>
        private Color chapterHaze = PaperInk;
        private Color moodMistInk = Mist;

        private float rainKept = 1.0f;

        /// <summary>How hard it is raining here: the chapter's rain, less what a mood's lull has taken.</summary>
        public float RainNow { get { return Chapter.Rain * rainKept; } }

        //--- A haze span is distance told by tone alone, so over it the wash is drawn whatever the press setting.
        private float hazeForced;

        /// <summary>How much of each authored Fade is drawn this frame: the press setting's, or a haze span's where it is stronger.</summary>
        public float HazeStrengthNow { get { return System.Math.Max(Game2x4.HazeStrength, hazeForced); } }

        //--- The mood where the view is this frame, already eased in by how far into its span the view has come.
        private float moodMist;
        private float moodGlow;

        /// <summary>The mist's ink: papel gone grey.</summary>
        private static readonly Color Mist = new Color(214, 212, 206);

        /// <summary>How far into a span the middle of the view is, 0 to 1, eased over its fall.</summary>
        private static float SpanWeight(float x, float from, float to, float fall)
        {
            float w = MathHelper.Clamp(System.Math.Min(x - from, to - x) / (fall > 0.0f ? fall : 600.0f), 0.0f, 1.0f);
            return w * w * (3.0f - (2.0f * w));
        }

        /// <summary>[from, to, fall, saturation, mist, vignette, glow, rain kept, motes]: the strongest span the middle of the view is in, faded over its fall.</summary>
        private void UpdateMood(float elapsed)
        {
            float x = cameraPosition + (viewport.Width / 2.0f);
            float saturation = 1.0f;
            float vignette = 0.0f;
            float rain = 1.0f;
            float motes = 0.0f;
            moodMist = 0.0f;
            moodGlow = 0.0f;

            for (int i = 0; i < moods.Count; i++)
            {
                float[] m = moods[i];

                if (m.Length < 4)
                {
                    continue;
                }

                float w = SpanWeight(x, m[0], m[1], m[2]);

                if (w <= 0.0f)
                {
                    continue;
                }

                saturation = System.Math.Min(saturation, MathHelper.Lerp(1.0f, m[3], w));
                moodMist = System.Math.Max(moodMist, (m.Length > 4 ? m[4] : 0.0f) * w);
                vignette = System.Math.Max(vignette, (m.Length > 5 ? m[5] : 0.0f) * w);
                moodGlow = System.Math.Max(moodGlow, (m.Length > 6 ? m[6] : 0.0f) * w);
                rain = System.Math.Min(rain, MathHelper.Lerp(1.0f, m.Length > 7 ? m[7] : 1.0f, w));
                motes = System.Math.Max(motes, (m.Length > 8 ? m[8] : 0.0f) * w);
            }

            Game2x4.SetMood(saturation, vignette);
            Ambience.RainKept = rain;
            rainKept = rain;

            //--- Motes are the storm's dust gone calm: the wind drops, the specks slow and catch the light.
            if (dust == null && motes > 0.0f)
            {
                dust = new StormDust(1.0f, viewport.Bounds);
                dust.FadeTo(0.0f, 0.0f);
            }

            if (dust != null)
            {
                dust.Calm = MathHelper.Clamp(motes * 4.0f, 0.0f, 1.0f);
                dust.Floor = motes;
            }

            haze = chapterHaze;
            moodMistInk = Mist;
            hazeForced = 0.0f;

            for (int i = 0; i < hazes.Count; i++)
            {
                float w = SpanWeight(x, hazes[i].From, hazes[i].To, hazes[i].Fall);

                if (w > 0.0f)
                {
                    Color ink = ParseHaze(hazes[i].Color);
                    //--- Over what came before, so two spans meeting in their falls blend rather than jump.
                    haze = Color.Lerp(haze, ink, w);
                    moodMistInk = Color.Lerp(moodMistInk, ink, w);
                    hazeForced = System.Math.Max(hazeForced, w);
                }
            }

            for (int i = 0; i < mists.Count; i++)
            {
                mists[i].Update(elapsed);
            }

            Rectangle view = ViewWorld;

            for (int i = 0; i < leafFalls.Count; i++)
            {
                leafFalls[i].Update(elapsed, this, view);
            }
        }

        /// <summary>Inside the world batch, at his line.</summary>
        private void DrawLeaves(SpriteBatch spriteBatch)
        {
            for (int i = 0; i < leafFalls.Count; i++)
            {
                leafFalls[i].Draw(spriteBatch, 0.1455f - (i * 0.00002f));
            }
        }

        /// <summary>Inside the world batch, each band among the behind props at its depth, in the haze's colour.</summary>
        private void DrawMists(SpriteBatch spriteBatch)
        {
            Rectangle view = ViewWorld;

            for (int i = 0; i < mists.Count; i++)
            {
                float depth = MathHelper.Clamp(BehindNear + ((1.0f - mists[i].Depth) * 0.045f), BehindNear, BehindFar) + 0.0001f - (i * Depths.Part);
                mists[i].Draw(spriteBatch, CameraVector, view, depth, haze * HazeStrengthNow);
            }
        }

        /// <summary>Behind the world, over the far layers: clear at the top of the view, thickening down toward the ground.</summary>
        private void DrawMoodMist(SpriteBatch spriteBatch)
        {
            if (moodMist <= 0.0f)
            {
                return;
            }

            fade ??= MakeFade(GraphicsDevice);
            int top = (int)(viewport.Height * 0.2f);
            int full = (int)(viewport.Height * 0.72f);
            spriteBatch.Draw(fade, new Rectangle(0, top, viewport.Width, full - top), moodMistInk * moodMist);
            spriteBatch.Draw(CommonTextures.EmptyTexture4Line, new Rectangle(0, full, viewport.Width, viewport.Height - full), moodMistInk * moodMist);
        }

        /// <summary>One soft white light high on the left, laid on over the world as light is: it adds.</summary>
        private void DrawMoodGlow(SpriteBatch spriteBatch)
        {
            Texture2D dot = Game2x4.Water?.Dot;

            if (moodGlow <= 0.0f || dot == null)
            {
                return;
            }

            spriteBatch.Begin(SpriteSortMode.Deferred, LightPlate.Add, SamplerState.LinearClamp, null, null, null, VirtualScreen.Frame);
            spriteBatch.Draw(dot, new Rectangle(-420, -520, 1500, 1050), Color.White * (moodGlow * 0.55f));
            spriteBatch.Draw(dot, new Rectangle(-60, -160, 760, 520), Color.White * (moodGlow * 0.35f));
            spriteBatch.End();
        }
    }
}
