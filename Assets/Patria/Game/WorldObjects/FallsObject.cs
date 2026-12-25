using System;
using System.Collections.Generic;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Models;

namespace PMGuanabo2x4
{
    /// <summary>
    /// Water falling. Never solid: a sheet of streaks running down at three rates, glassy where it leaves the lip and breaking white as it
    /// falls, its sides wavering and spreading toward the foot; white churn and mist at the foot, and the pool under it stirred. Placed
    /// like a depth prop. Given a Course, the stream that feeds it runs down that line to the lip first, at its own depth.
    /// </summary>
    public sealed class FallsObject
    {
        private struct Mist
        {
            public Vector2 At;
            public Vector2 Velocity;
            public float Age;
            public float Life;
        }

        private readonly Vector2 position;
        private readonly int width;
        private readonly int height;
        private readonly float flow;
        private readonly List<Mist> mist = new List<Mist>();
        private readonly Random random;
        private float clock;

        /// <summary>The feeding stream's line in the world, head to lip, and its length along; null for none.</summary>
        private readonly Vector2[] course;
        private readonly float[] courseAt;

        /// <summary>The water its foot pours into, if any; only a fall on the line stirs one.</summary>
        private WaterObject pool;

        public string Id { get; private set; }

        /// <summary>False until its HiddenUntil signal: water that runs only once a sluice is opened (L14).</summary>
        public bool Shown { get; set; } = true;

        public float Depth { get; private set; }

        public bool Front { get; private set; }

        /// <summary>Its depth in the world batch behind the near pass, given once by the level's DepthLedger.</summary>
        public float DrawAt { get; set; }

        /// <summary>How far in front of DrawAt its own layers reach: the sheets, then the front spray.</summary>
        public const float Span = 0.00005f;

        private const float DefaultFlow = 620.0f;

        //--- Three sheets of streaks, each its own rate, alpha and sideways start, so the fall never shows one pattern.
        private static readonly float[] Rates = { 1.0f, 0.78f, 1.3f };
        private static readonly float[] Alphas = { 0.75f, 0.5f, 0.6f };
        private static readonly int[] Starts = { 0, 37, 81 };

        private static readonly Color Sheet = new Color(40, 118, 110);
        private static readonly Color Papel = new Color(239, 231, 214);

        public FallsObject(FallsObjectModel model)
        {
            position = new Vector2(model.Position.X, model.Position.Y);
            width = Math.Max(8, model.Size.X);
            height = Math.Max(8, model.Size.Y);
            flow = model.Flow > 0.0f ? model.Flow : DefaultFlow;
            Depth = model.Depth > 0.0f ? model.Depth : 1.0f;
            Front = model.Front;
            Id = model.Id;
            random = new Random(model.Position.X ^ model.Position.Y);

            if (model.Course != null && model.Course.Length >= 2)
            {
                course = new Vector2[model.Course.Length];
                courseAt = new float[model.Course.Length];
                for (int i = 0; i < course.Length; i++)
                {
                    course[i] = new Vector2(model.Course[i][0], model.Course[i][1]);
                    courseAt[i] = i == 0 ? 0.0f : courseAt[i - 1] + Vector2.Distance(course[i - 1], course[i]);
                }
            }
        }

        /// <summary>Where it is drawn, as a depth prop is: where it was put while the view is centred on it, sliding by its depth.</summary>
        public Rectangle Apparent(Vector2 camera)
        {
            Vector2 centred = new Vector2(position.X + (width * 0.5f) - (DepthProp.ViewWidth * 0.5f), 0.0f);
            Vector2 at = position + ((camera - centred) * (1.0f - Depth));
            return new Rectangle((int)Math.Round(at.X), (int)Math.Round(at.Y), width, height);
        }

        /// <summary>Its foot, in the world: where it meets the water or the ground.</summary>
        public Rectangle Foot
        {
            get { return new Rectangle((int)position.X, (int)position.Y + height - 24, width, 48); }
        }

        public void PoursInto(WaterObject water)
        {
            pool = Depth == 1.0f ? water : null;
        }

        public void Update(float elapsed, Vector2 camera)
        {
            clock += elapsed;

            if (pool != null)
            {
                pool.Churn(position.X, position.X + width, elapsed);
            }

            //--- Mist off the foot, more for a wider fall.
            Rectangle at = Apparent(camera);

            if (random.NextDouble() < elapsed * width * 0.06)
            {
                mist.Add(new Mist
                {
                    At = new Vector2(at.X + (float)(random.NextDouble() * width), at.Bottom - 6.0f),
                    Velocity = new Vector2((float)((random.NextDouble() - 0.5) * 40.0), -(float)(18.0 + (random.NextDouble() * 30.0))),
                    Life = 2.0f + (float)(random.NextDouble() * 1.5),
                });
            }

            for (int i = mist.Count - 1; i >= 0; i--)
            {
                Mist m = mist[i];
                m.Age += elapsed;
                m.At += m.Velocity * elapsed;

                if (m.Age >= m.Life)
                {
                    mist.RemoveAt(i);
                    continue;
                }

                mist[i] = m;
            }
        }

        public void Draw(SpriteBatch spriteBatch, Vector2 camera, float drawDepth, Color haze, float hazeStrength, Texture2D streaks, Texture2D dot, Texture2D bar)
        {
            Rectangle at = Apparent(camera);
            float fade = Depth < 1.0f ? MathHelper.Clamp((1.0f - Depth) * 1.2f, 0.0f, 0.85f) * hazeStrength : 0.0f;
            Color sheet = Color.Lerp(Sheet, haze, fade);
            Color papel = Color.Lerp(Papel, haze, fade * 0.5f);

            if (bar == null || dot == null)
            {
                return;
            }

            if (course != null)
            {
                DrawCourse(spriteBatch, at, sheet, papel, bar, dot, drawDepth);
            }

            //--- Slice by slice down the fall: its sides waver and spread toward the foot, glassy at the lip, breaking white lower down.
            for (int y = 0; y < height; y += SliceRows)
            {
                int rows = Math.Min(SliceRows, height - y);
                float t = y / (float)height;
                float left, right;
                Sides(at, y, t, out left, out right);
                int x0 = (int)Math.Floor(left), across = Math.Max(2, (int)Math.Ceiling(right - left));

                float body = 0.42f + (0.2f * t);
                spriteBatch.Draw(bar, new Rectangle(x0 - (across / 8), at.Y + y, across + (across / 4), rows), null, sheet * body, 0.0f, Vector2.Zero, SpriteEffects.None, drawDepth);
                float white = MathHelper.Lerp(0.16f, 0.42f, Smooth(MathHelper.Clamp(t * 2.2f, 0.0f, 1.0f)));
                spriteBatch.Draw(bar, new Rectangle(x0 + (across / 5), at.Y + y, across - (across * 2 / 5), rows), null, papel * white, 0.0f, Vector2.Zero, SpriteEffects.None, drawDepth - 0.000005f);

                if (streaks != null)
                {
                    //--- Few streaks on the glassy tongue, the full sheet of them once it has broken up.
                    float broken = 0.35f + (0.65f * Smooth(MathHelper.Clamp(t * 4.0f, 0.0f, 1.0f)));
                    int inset = Math.Max(1, across / 12);
                    int wide = Math.Max(1, Math.Min(streaks.Width, across - (2 * inset)));

                    for (int layer = 0; layer < Rates.Length; layer++)
                    {
                        //--- The water gathers speed as it falls: the streaks lower down run on further ahead of those over them.
                        float scroll = (clock * flow * Rates[layer]) + (y * 0.35f * t);
                        int sourceY = (int)(((y - scroll) % streaks.Height + streaks.Height) % streaks.Height);
                        int take = Math.Min(rows, streaks.Height - sourceY);
                        spriteBatch.Draw(streaks, new Rectangle(x0 + inset, at.Y + y, across - (2 * inset), take), new Rectangle(Starts[layer] % (streaks.Width - wide + 1), sourceY, wide, take),
                            papel * (Alphas[layer] * broken), 0.0f, Vector2.Zero, SpriteEffects.None, drawDepth - (0.00001f * (layer + 1)));
                    }
                }
            }

            float front = drawDepth - 0.00005f;

            //--- The lip: the water rounding over the edge, bright, with a glint sliding along it.
            spriteBatch.Draw(dot, new Rectangle(at.X - 6, at.Y - 7, width + 12, 18), null, papel * 0.6f, 0.0f, Vector2.Zero, SpriteEffects.None, front);
            float glint = at.X + (width * (0.5f + (0.4f * (float)Math.Sin(clock * 1.3f))));
            spriteBatch.Draw(dot, new Rectangle((int)glint - 14, at.Y - 4, 28, 9), null, papel * 0.8f, 0.0f, Vector2.Zero, SpriteEffects.None, front);

            //--- The foot: white churn that swells and falls back, never in step.
            int blobs = Math.Max(3, width / 14);

            for (int i = 0; i < blobs; i++)
            {
                float phase = (clock * 3.1f) + (i * 1.7f);
                float r = 22.0f + (8.0f * (float)Math.Sin(phase)) + (6.0f * (float)Math.Sin((phase * 0.37f) + i));
                float x = at.X + ((i + 0.5f) * width / blobs) + (6.0f * (float)Math.Sin((clock * 2.3f) + i));
                float y = at.Bottom - 4.0f + (3.0f * (float)Math.Sin((clock * 4.1f) + (i * 2.0f)));
                float alpha = 0.7f + (0.25f * (float)Math.Sin((phase * 1.3f) + 0.5f));
                spriteBatch.Draw(dot, new Rectangle((int)(x - r), (int)(y - (r * 0.6f)), (int)(r * 2.0f), (int)(r * 1.2f)), null, papel * alpha, 0.0f, Vector2.Zero, SpriteEffects.None, front);
            }

            for (int i = 0; i < mist.Count; i++)
            {
                Mist m = mist[i];
                float t = m.Age / m.Life;
                float r = 10.0f + (32.0f * t);
                float alpha = 0.2f * (1.0f - t) * Math.Min(1.0f, m.Age * 4.0f);
                spriteBatch.Draw(dot, new Rectangle((int)(m.At.X - r), (int)(m.At.Y - r), (int)(r * 2.0f), (int)(r * 2.0f)), null, papel * alpha, 0.0f, Vector2.Zero, SpriteEffects.None, front);
            }
        }

        /// <summary>Rows a slice of the sheet takes: the sides waver by slice.</summary>
        private const int SliceRows = 4;

        /// <summary>How much wider the foot is than the lip, as a share of its width.</summary>
        private const float Spread = 0.22f;

        /// <summary>Where the sheet's sides are at a row: narrowed a little where it rounds the lip, spread toward the foot, each side wavering on its own as the water runs down.</summary>
        private void Sides(Rectangle at, int y, float t, out float left, out float right)
        {
            float lip = (1.0f - MathHelper.Clamp(y / 26.0f, 0.0f, 1.0f)) * width * 0.06f;
            float spread = width * Spread * t * 0.5f;
            float run = clock * flow * 0.018f;
            float sway = 0.35f + t;
            float west = ((2.6f * (float)Math.Sin((y * 0.043f) - run)) + (1.6f * (float)Math.Sin((y * 0.117f) - (run * 1.7f) + 1.3f))) * sway;
            float east = ((2.6f * (float)Math.Sin((y * 0.039f) - run + 2.2f)) + (1.6f * (float)Math.Sin((y * 0.131f) - (run * 1.5f) + 4.0f))) * sway;
            left = at.X + lip - spread + west;
            right = at.X + width - lip + spread + east;
        }

        private static float Smooth(float t)
        {
            return t * t * (3.0f - (2.0f * t));
        }

        /// <summary>
        /// The stream that feeds it, down its course to the lip: a ribbon widening as it comes, darker teal under a paler core, glints carried
        /// down it at the water's pace and white where it drops steeply. Slid by its depth with the fall, so it never parts from it.
        /// </summary>
        private void DrawCourse(SpriteBatch spriteBatch, Rectangle at, Color sheet, Color papel, Texture2D bar, Texture2D dot, float drawDepth)
        {
            Vector2 slide = new Vector2(at.X - position.X, at.Y - position.Y);
            float length = courseAt[courseAt.Length - 1];
            const float Step = 3.0f;

            for (float d = 0.0f; d < length; d += Step)
            {
                Vector2 p, dir;
                Along(d, out p, out dir);
                float t = d / length;
                float wide = MathHelper.Lerp(5.0f, width * 0.55f, t * t);
                float steep = Math.Abs(dir.Y);
                float angle = (float)Math.Atan2(dir.Y, dir.X) + MathHelper.PiOver2;
                Vector2 scale = new Vector2(wide / bar.Width, Step + 1.0f);
                Vector2 origin = new Vector2(bar.Width * 0.5f, 0.0f);
                spriteBatch.Draw(bar, p + slide, null, sheet * 0.6f, angle, origin, scale, SpriteEffects.None, drawDepth);
                spriteBatch.Draw(bar, p + slide, null, papel * (0.18f + (0.3f * steep)), angle, origin, scale * new Vector2(0.55f, 1.0f), SpriteEffects.None, drawDepth - 0.000005f);
            }

            //--- Glints carried down, a few to every hundred pixels of the course, each its own size.
            float pace = flow * 0.35f;
            for (float g = (clock * pace) % 34.0f; g < length; g += 34.0f)
            {
                Vector2 p, dir;
                Along(g, out p, out dir);
                float t = g / length;
                float wobble = (float)Math.Sin((g * 0.21f) + (clock * 3.0f)) * MathHelper.Lerp(1.0f, width * 0.15f, t);
                Vector2 side = new Vector2(-dir.Y, dir.X) * wobble;
                float r = 2.0f + (3.0f * t) + (2.0f * Math.Abs(dir.Y));
                Vector2 c = p + slide + side;
                spriteBatch.Draw(dot, new Rectangle((int)(c.X - r), (int)(c.Y - (r * 0.6f)), (int)(r * 2.0f), (int)(r * 1.2f)), null, papel * 0.75f, 0.0f, Vector2.Zero, SpriteEffects.None, drawDepth - 0.00001f);
            }
        }

        /// <summary>The point d along the course and the way it runs there.</summary>
        private void Along(float d, out Vector2 at, out Vector2 dir)
        {
            int i = 1;
            while (i < courseAt.Length - 1 && courseAt[i] < d)
            {
                i++;
            }

            float span = Math.Max(0.001f, courseAt[i] - courseAt[i - 1]);
            float t = MathHelper.Clamp((d - courseAt[i - 1]) / span, 0.0f, 1.0f);
            at = Vector2.Lerp(course[i - 1], course[i], t);
            dir = Vector2.Normalize(course[i] - course[i - 1]);
        }
    }
}
