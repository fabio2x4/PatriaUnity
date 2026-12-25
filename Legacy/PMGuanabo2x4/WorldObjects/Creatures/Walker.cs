using System;
using Microsoft.Xna.Framework;
using PMGuanabo2x4.Models;
using PMGuanabo2x4.Services.Physics;

namespace PMGuanabo2x4.Creatures
{
    /// <summary>
    /// A creature that walks the ground as he does (Fabio, 2026-12-11: "any animal that doesnt fly should collide with the world the same
    /// as the player does"): it stands on whatever he would stand on, steps up no more than his step, is stopped by a face taller than
    /// that, and falls under his gravity when the ground drops away. Root is the ground under its middle. A subclass moves by Stride and
    /// keeps its feet down by Settle, once a frame after its mind has moved it.
    /// </summary>
    public abstract class Walker : Creature
    {
        /// <summary>His own feet's numbers: step, gravity, the fastest fall.</summary>
        private static readonly MovementProfile Feet = MovementProfile.CreatePlayer();

        /// <summary>How far a stride moves before the ground is asked again: a slope is climbed in steps this long.</summary>
        private const float Pace = 4.0f;

        /// <summary>How far under its feet a walk still finds the ground, so going downhill it never leaves it.</summary>
        private const float SnapDown = SurfaceSolver.SnapDownDistance;


        /// <summary>Where else to look when there is no ground at x at all: either side, over a seam between pieces.</summary>
        private static readonly float[] SeamProbe = { 3.0f, -3.0f, 6.0f, -6.0f };

        private float fall;
        private bool placed;
        private bool stopped;

        protected Walker(Level level, CreatureModel model)
            : base(level, model)
        {
        }

        /// <summary>True while its feet are on the ground.</summary>
        public bool Grounded { get; private set; } = true;

        /// <summary>True when its last stride met a face it cannot step up, or a drop with no ground under it at all.</summary>
        protected bool Blocked { get; private set; }

        /// <summary>The most it steps up in one stride: his step.</summary>
        protected virtual float Climb { get { return Feet.StepHeight; } }

        /// <summary>How far over its file's place it first looks for the ground it stands on, and how far under.</summary>
        protected virtual float FirstLook { get { return 80.0f; } }

        /// <summary>How tall its body stands: a face higher than a step and lower than this stops it; anything higher it walks under.</summary>
        protected abstract float Height { get; }

        /// <summary>The ground at x, looked for down from fromY: whatever he stands on. A creature on a plane in depth asks the terrain alone.</summary>
        protected virtual float GroundFrom(float x, float fromY)
        {
            return level.GroundBelow(x, fromY);
        }

        /// <summary>A face is what it walks into: the one-way ledges he walks under never stop it.</summary>
        protected virtual float FaceFrom(float x, float fromY)
        {
            return level.FloorBelow(x, fromY);
        }

        /// <summary>The ground it would stand on at x: from a step over its feet down. float.MaxValue where there is none.</summary>
        protected float GroundNear(float x)
        {
            return GroundFrom(x, Root.Y - Climb);
        }

        /// <summary>Where a foot reaching down at x finds the ground, no further than reach either side of its feet: for drawing legs.</summary>
        protected float FootY(float x, float reach)
        {
            float g = GroundFrom(x, Root.Y - reach);
            return g == float.MaxValue ? Root.Y : Math.Min(g, Root.Y + reach);
        }

        /// <summary>Walks by along x a few pixels at a time, stepping up and down the ground, and stops at a face. Returns how far it went.</summary>
        protected float Stride(float by)
        {
            Place();
            Blocked = false;
            int way = Math.Sign(by);
            float left = Math.Abs(by), went = 0.0f;

            while (left > 0.0f)
            {
                float d = Math.Min(left, Pace);
                float x = Root.X + (way * d);

                if (Stopped(x))
                {
                    if (!Blocked && !stopped)
                    {
                        Trace("is stopped at " + (int)Root.X + ", " + (int)Root.Y + ": the ground at " + (int)x + " is " + (int)FaceFrom(x, Root.Y - Height));
                    }

                    Blocked = true;
                    break;
                }

                Root.X = x;
                left -= d;
                went += d;

                if (Grounded)
                {
                    float g = GroundNear(x);
                    if (g != float.MaxValue && g <= Root.Y + SnapDown)
                    {
                        Root.Y = g;
                    }
                }
            }

            stopped = Blocked;
            return way * went;
        }

        /// <summary>Walks toward x by up to by, kept between lo and hi. Returns how far it went.</summary>
        protected float StrideToward(float x, float by, float lo, float hi)
        {
            float to = MathHelper.Clamp(Root.X + (Math.Sign(x - Root.X) * Math.Min(Math.Abs(x - Root.X), by)), lo, hi);
            return Stride(to - Root.X);
        }

        /// <summary>Its feet to the ground under it: down to it at his gravity if it has dropped away, up a step if it has risen.</summary>
        protected void Settle(float elapsed)
        {
            Place();
            float g = GroundNear(Root.X);

            if (g == float.MaxValue)
            {
                //--- Nothing under it at all: the world's edge, where it stays rather than leave the chapter.
                fall = 0.0f;
                return;
            }

            if (g <= Root.Y + SnapDown && fall >= 0.0f && (Grounded || g <= Root.Y))
            {
                Root.Y = g;
                fall = 0.0f;
                Grounded = true;
                return;
            }

            if (Grounded)
            {
                Trace("loses the ground at " + (int)Root.X + ", " + (int)Root.Y);
            }

            Grounded = false;
            fall = Math.Min(Feet.MaxFallSpeed, fall + (Feet.Gravity * elapsed));
            Root.Y += fall * elapsed;

            if (Root.Y >= g)
            {
                Root.Y = g;
                fall = 0.0f;
                Grounded = true;
                Trace("lands at " + (int)Root.X + ", " + (int)Root.Y);
            }
        }

        /// <summary>True when a stride onto x walks into a face, or off into nothing at all.</summary>
        private bool Stopped(float x)
        {
            float top = FaceFrom(x, Root.Y - Height);

            //--- Two ground pieces meet a few pixels apart; the seam between them is not the world's edge.
            for (int k = 0; top == float.MaxValue && k < SeamProbe.Length; k++)
            {
                top = FaceFrom(x + SeamProbe[k], Root.Y - Height);
            }

            return top == float.MaxValue || top < Root.Y - Climb;
        }

        /// <summary>The first time it moves, its feet go to the ground nearest its file's place, over it or under it.</summary>
        private void Place()
        {
            if (placed)
            {
                return;
            }

            placed = true;
            float g = GroundFrom(Root.X, Root.Y - FirstLook);

            if (g != float.MaxValue && g <= Root.Y + FirstLook)
            {
                Root.Y = g;
            }
        }
    }
}
