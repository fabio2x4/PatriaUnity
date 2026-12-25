using System;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;

namespace PMGuanabo2x4.Creatures
{
    /// <summary>A body coming round an upright axis, head first (Fabio, 2026-12-10: turns looked like wooden horses).</summary>
    /// <remarks>
    /// Spin is 0 facing east, pi facing west. A point is placed by u, its place along the body: -1 the tail, 0 the middle, 1 the head.
    /// The head starts round first and the tail last, each eased in and out, so the body bends through the turn instead of
    /// spinning rigid; a turn caught half way goes back the way it came.
    /// </remarks>
    internal sealed class Turning
    {
        /// <summary>Seconds the middle of the body takes to come round.</summary>
        public float Seconds;

        /// <summary>How much of the turn the head is ahead of the tail.</summary>
        public float Lead;

        /// <summary>The way it is turning to, or faces once round.</summary>
        public int Facing { get; private set; }

        /// <summary>Round by its front (1, its face toward the view) or its back (-1).</summary>
        public int Through { get; private set; } = 1;

        private int from;
        private float t = 1.0f;
        private int turns;
        private readonly int seed;

        public Turning(int facing, float seconds, float lead = 0.35f, int seed = 0)
        {
            Facing = facing >= 0 ? 1 : -1;
            from = Facing;
            Seconds = seconds;
            Lead = lead;
            this.seed = seed;
        }

        public bool Busy { get { return t < 1.0f; } }

        /// <summary>How far through the turn, 0 to 1; 1 at rest.</summary>
        public float Progress { get { return t; } }

        /// <summary>Turns to face that way, by its front seven times in ten; mid-turn, back the way it came.</summary>
        public void Face(int way)
        {
            way = way >= 0 ? 1 : -1;
            if (way == Facing)
            {
                return;
            }

            if (Busy)
            {
                from = Facing;
                t = 1.0f - t;
            }
            else
            {
                from = Facing;
                t = 0.0f;
                turns++;
                Through = ((seed * 7) + (turns * 3)) % 10 < 7 ? 1 : -1;
            }
            Facing = way;
        }

        /// <summary>Faces that way at once, with no turn.</summary>
        public void Snap(int way)
        {
            Facing = way >= 0 ? 1 : -1;
            from = Facing;
            t = 1.0f;
        }

        public void Step(float elapsed)
        {
            if (Busy && Seconds > 0.0f)
            {
                t = Math.Min(1.0f, t + (elapsed / (Seconds * (1.0f + Lead))));
            }
            else
            {
                t = 1.0f;
            }
        }

        /// <summary>How far round the point at u is, 0 to 1, eased in and out.</summary>
        public float Share(float u)
        {
            if (!Busy)
            {
                return 1.0f;
            }

            float lag = Lead * (1.0f - MathHelper.Clamp(u, -1.0f, 1.0f)) * 0.5f;
            float k = MathHelper.Clamp((t * (1.0f + Lead)) - lag, 0.0f, 1.0f);
            return k * k * (3.0f - (2.0f * k));
        }

        /// <summary>The spin of the point at u.</summary>
        public float Spin(float u)
        {
            float a = from > 0 ? 0.0f : MathHelper.Pi;
            float b = Facing > 0 ? 0.0f : MathHelper.Pi;
            return a + ((b - a) * Share(u));
        }

        /// <summary>How far the point at u faces east: 1 east, -1 west.</summary>
        public float East(float u)
        {
            return (float)Math.Cos(Spin(u));
        }

        /// <summary>How far the point at u faces the view: 1 square on, -1 its back to the view.</summary>
        public float Toward(float u)
        {
            return (float)Math.Sin(Spin(u)) * Through;
        }

        /// <summary>The way the point at u is drawn facing.</summary>
        public int Shown(float u)
        {
            return East(u) >= 0.0f ? 1 : -1;
        }

        /// <summary>Where a point a along the body from its middle (half its half-length) falls across the screen, the body bent by the turn.</summary>
        public float Along(float a, float half)
        {
            if (!Busy)
            {
                return a * Facing;
            }

            const int Steps = 6;
            float sum = 0.0f;
            for (int i = 0; i < Steps; i++)
            {
                float s = a * (i + 0.5f) / Steps;
                sum += East(s / half);
            }
            return sum * a / Steps;
        }

        /// <summary>How far toward the view the point a along the body stands, as Along.</summary>
        public float Depth(float a, float half)
        {
            if (!Busy)
            {
                return 0.0f;
            }

            const int Steps = 6;
            float sum = 0.0f;
            for (int i = 0; i < Steps; i++)
            {
                float s = a * (i + 0.5f) / Steps;
                sum += Toward(s / half);
            }
            return sum * a / Steps;
        }

        /// <summary>A length lying along the body at u seen turned: never thinner than its thickness (a share of its length) square on.</summary>
        public float Foreshorten(float u, float thickness)
        {
            float e = East(u), f = Toward(u);
            return (float)Math.Sqrt((e * e) + (thickness * thickness * f * f));
        }

        /// <summary>How much of a front or back picture shows over the rig: none until its middle is well round, all square on.</summary>
        public float Square(float from = 0.74f, float to = 0.84f)
        {
            if (!Busy)
            {
                return 0.0f;
            }

            float k = MathHelper.Clamp((Math.Abs(Toward(0.0f)) - from) / (to - from), 0.0f, 1.0f);
            return k * k * (3.0f - (2.0f * k));
        }

        /// <summary>How much its legs step in place while it comes round: most half way.</summary>
        public float Stepping
        {
            get { return Busy ? (float)Math.Sin(MathHelper.Pi * t) : 0.0f; }
        }
    }

    /// <summary>A flat picture bent round as a Turning has it: drawn in upright strips, each turned by its place along the body.</summary>
    internal static class TurnedPicture
    {
        private const int Strips = 18;

        /// <summary>Draws cell of texture with its middle at centre (its pixels) on at; faces is the way its head points in its pixels.</summary>
        public static void Draw(SpriteBatch batch, Texture2D texture, Rectangle cell, Vector2 centre, int faces, Turning turn, Vector2 at, float scale,
                                float rotation, Color ink, float layer, float spread = 0.00004f)
        {
            if (!turn.Busy)
            {
                bool flip = turn.Facing != faces;
                Vector2 origin = flip ? new Vector2(cell.Width - centre.X, centre.Y) : centre;
                batch.Draw(texture, at, cell, ink, rotation * turn.Facing, origin, scale, flip ? SpriteEffects.FlipHorizontally : SpriteEffects.None, layer);
                return;
            }

            float half = Math.Max(centre.X, cell.Width - centre.X);
            float r = rotation * turn.Shown(0.0f);
            float c = (float)Math.Cos(r), s = (float)Math.Sin(r);
            float w = cell.Width / (float)Strips;
            for (int k = 0; k < Strips; k++)
            {
                //--- The strip's ends along the body, toward the head positive.
                float x0 = k * w, x1 = (k + 1) * w;
                float a0 = (x0 - centre.X) * faces, a1 = (x1 - centre.X) * faces;
                float p0 = turn.Along(a0, half), p1 = turn.Along(a1, half);
                float width = Math.Abs(p1 - p0);
                if (width < 0.05f)
                {
                    continue;
                }

                float mid = (a0 + a1) * 0.5f;
                float z = turn.Depth(mid, half) / half;
                bool flip = p1 < p0;
                float left = Math.Min(p0, p1) * scale;
                Vector2 offset = new Vector2(left * c, left * s);
                Rectangle part = new Rectangle(cell.X + (int)Math.Floor(x0), cell.Y, Math.Max(1, (int)Math.Ceiling(x1) - (int)Math.Floor(x0)), cell.Height);
                float sx = ((width * scale) + 0.6f) / part.Width;
                batch.Draw(texture, at + offset, part, ink, r, new Vector2(0.0f, centre.Y), new Vector2(sx, scale),
                           flip ? SpriteEffects.FlipHorizontally : SpriteEffects.None, layer - (z * spread));
            }
        }
    }
}
