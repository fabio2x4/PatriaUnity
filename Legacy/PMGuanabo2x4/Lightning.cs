using System;
using System.Collections.Generic;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;

namespace PMGuanabo2x4
{
    /// <summary>A storm's lightning: a bolt printed beyond the land, and the page going pale with it. Inks only, so every press setting keeps it.</summary>
    public class Lightning
    {
        /// <summary>Mean seconds between strikes. Each wait is drawn between half and one and a half of it.</summary>
        private readonly float every;

        private float untilNext;

        private float sinceStrike = float.MaxValue;

        /// <summary>The trunk first, then its forks, each a run of points from the cloud down.</summary>
        private readonly List<Vector2[]> strokes = new List<Vector2[]>();

        /// <summary>Start, length and peak of each pulse: a real strike is several return strokes, the last held longest.</summary>
        private static readonly Vector3[] Pulses =
        {
            new Vector3(0.00f, 0.07f, 0.85f),
            new Vector3(0.13f, 0.06f, 0.50f),
            new Vector3(0.24f, 0.34f, 0.75f),
        };

        private static readonly Color Key = new Color(20, 17, 14);
        private static readonly Color Paper = new Color(239, 231, 214);

        public Lightning(float every)
        {
            this.every = every;

            //--- Half a wait the first time, so a short visit still sees one.
            untilNext = Wait() * 0.5f;
        }

        /// <summary>How bright the strike is right now, 0 to 1. Zero between pulses and between strikes.</summary>
        public float Flash
        {
            get
            {
                foreach (Vector3 pulse in Pulses)
                {
                    float t = sinceStrike - pulse.X;

                    if (t >= 0.0f && t < pulse.Y)
                    {
                        return pulse.Z * (1.0f - (t / pulse.Y));
                    }
                }

                return 0.0f;
            }
        }

        public void Update(float seconds, Rectangle view)
        {
            sinceStrike += seconds;
            untilNext -= seconds;

            if (untilNext <= 0.0f)
            {
                Strike(view);
                untilNext = Wait();
            }
        }

        private float Wait()
        {
            return every * (0.5f + (float)Game2x4.rnd.NextDouble());
        }

        /// <summary>A new bolt from above the frame to below the horizon, where the land will cover its foot.</summary>
        private void Strike(Rectangle view)
        {
            sinceStrike = 0.0f;
            strokes.Clear();

            float x = view.Width * (0.12f + (float)Game2x4.rnd.NextDouble() * 0.76f);
            Vector2 from = new Vector2(x, -20.0f);
            Vector2 to = new Vector2(x + Spread(140.0f), view.Height * 0.62f);

            Vector2[] trunk = Jag(from, to, 0.3f, 4);
            strokes.Add(trunk);

            //--- One or two forks off the upper two thirds, much shorter.
            int forks = 1 + Game2x4.rnd.Next(2);

            for (int i = 0; i < forks; i++)
            {
                Vector2 start = trunk[4 + Game2x4.rnd.Next(trunk.Length * 2 / 3 - 4)];
                Vector2 heading = new Vector2(Spread(1.0f), 1.0f);
                heading.Normalize();

                Vector2 end = start + (heading * (70.0f + (float)Game2x4.rnd.NextDouble() * 110.0f));
                strokes.Add(Jag(start, end, 0.35f, 2));
            }

            if (Game2x4.Trace != null)
            {
                Game2x4.Trace.WriteLine("    lightning at screen x " + x.ToString("F0") + " with " + forks + " forks");
            }
        }

        private static float Spread(float range)
        {
            return ((float)Game2x4.rnd.NextDouble() * 2.0f - 1.0f) * range;
        }

        /// <summary>Midpoint displacement: each half bent sideways by a share of its own length, then halved again.</summary>
        private static Vector2[] Jag(Vector2 from, Vector2 to, float rough, int depth)
        {
            List<Vector2> points = new List<Vector2>() { from };
            Bend(points, from, to, rough, depth);

            return points.ToArray();
        }

        private static void Bend(List<Vector2> points, Vector2 a, Vector2 b, float rough, int depth)
        {
            if (depth == 0)
            {
                points.Add(b);
                return;
            }

            Vector2 along = b - a;
            Vector2 side = new Vector2(-along.Y, along.X);
            side.Normalize();

            Vector2 middle = ((a + b) * 0.5f) + (side * Spread(along.Length() * rough));

            Bend(points, a, middle, rough, depth - 1);
            Bend(points, middle, b, rough, depth - 1);
        }

        /// <summary>The sky lit and the bolt in it, drawn behind the nearest land so a strike never lands on the player.</summary>
        public void DrawSky(SpriteBatch spriteBatch, Texture2D flat, Rectangle view)
        {
            float flash = Flash;

            if (flash <= 0.0f)
            {
                return;
            }

            spriteBatch.Draw(flat, view, Paper * (flash * 0.3f));

            //--- Key ink first and wider, then papel down the middle: the key line is what carries it on a pale sky.
            float trunk = 5.0f;

            for (int i = 0; i < strokes.Count; i++)
            {
                Stroke(spriteBatch, flat, strokes[i], (i == 0 ? trunk : trunk * 0.6f) + 4.0f, Key);
            }

            for (int i = 0; i < strokes.Count; i++)
            {
                Stroke(spriteBatch, flat, strokes[i], i == 0 ? trunk : trunk * 0.6f, Paper);
            }
        }

        /// <summary>The rest of the frame, land and player included, catching a little of it.</summary>
        public void DrawFrame(SpriteBatch spriteBatch, Texture2D flat, Rectangle view)
        {
            float flash = Flash;

            if (flash > 0.0f)
            {
                spriteBatch.Draw(flat, view, Paper * (flash * 0.25f));
            }
        }

        private static void Stroke(SpriteBatch spriteBatch, Texture2D flat, Vector2[] points, float width, Color ink)
        {
            for (int i = 1; i < points.Length; i++)
            {
                Vector2 along = points[i] - points[i - 1];
                float angle = (float)Math.Atan2(along.Y, along.X);

                spriteBatch.Draw(flat, points[i - 1], null, ink, angle, new Vector2(0.0f, 0.5f),
                    new Vector2(along.Length(), width), SpriteEffects.None, 0.0f);

                //--- A square at every joint, or the outside of each bend shows a notch.
                spriteBatch.Draw(flat, points[i], null, ink, angle, new Vector2(0.5f, 0.5f),
                    new Vector2(width, width), SpriteEffects.None, 0.0f);
            }
        }
    }
}
