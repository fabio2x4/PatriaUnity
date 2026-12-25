using System;
using Microsoft.Xna.Framework;
using PMGuanabo2x4.Sprites;

namespace PMGuanabo2x4.Creatures
{
    /// <summary>The bee-cat's moves and the mind that queues them. A move steers it each frame (Steer, Look) until it says it is done.</summary>
    public sealed partial class BeeCat
    {
        /// <summary>One thing it does in the air.</summary>
        public abstract class Move
        {
            /// <summary>Seconds since it began.</summary>
            protected float Clock;

            public string Name { get { return GetType().Name; } }

            public virtual void Begin(BeeCat bee, UserControlledSprite player) { }

            /// <summary>Steers it for one frame; true once the move is over.</summary>
            public bool Step(BeeCat bee, float elapsed, UserControlledSprite player)
            {
                Clock += elapsed;
                return Run(bee, player.CollisionRectangle, player);
            }

            protected abstract bool Run(BeeCat bee, Rectangle him, UserControlledSprite player);

            /// <summary>-1 if it is west of him, 1 if east.</summary>
            protected static int SideOf(BeeCat bee, Rectangle him) { return bee.At.X < him.Center.X ? -1 : 1; }
        }

        private int rounds;

        /// <summary>Queues what it does next, once the last plan has run out.</summary>
        private void Plan(Rectangle him)
        {
            bool near = him.Center.X > model.MinX - 600.0f && him.Center.X < model.MaxX + 600.0f;
            if (!near)
            {
                plan.Enqueue(new Hover(2.0f, new Vector2((model.MinX + model.MaxX) * 0.5f, Root.Y)));
                return;
            }

            rounds++;
            if (Harmless)
            {
                plan.Enqueue(new Pass(320.0f));
                plan.Enqueue(new Hover(1.5f + (float)Game2x4.rnd.NextDouble() * 1.5f));
                return;
            }

            //--- A fly-by every third round; otherwise it eyes him from the side, comes down at him, rests low and climbs again.
            if (rounds % 3 == 0)
            {
                plan.Enqueue(new Pass(200.0f));
            }

            plan.Enqueue(new Hover(1.4f + (float)Game2x4.rnd.NextDouble() * 1.2f));
            plan.Enqueue(new Swoop());
            plan.Enqueue(new Rest());
            plan.Enqueue(new Climb());
        }

        /// <summary>Hangs in the air a while, drifting: beside him and over his head, facing him, or at a point when given one.</summary>
        private sealed class Hover : Move
        {
            private const float Beside = 380.0f;
            private const float Above = 230.0f;
            private readonly float seconds;
            private readonly Vector2? point;
            private int side;

            public Hover(float seconds, Vector2? point = null)
            {
                this.seconds = seconds;
                this.point = point;
            }

            public override void Begin(BeeCat bee, UserControlledSprite player) { side = SideOf(bee, player.CollisionRectangle); }

            protected override bool Run(BeeCat bee, Rectangle him, UserControlledSprite player)
            {
                Vector2 anchor = point ?? new Vector2(him.Center.X + (side * Beside), him.Top - Above);
                Vector2 drift = new Vector2((float)Math.Sin(Clock * 1.1f) * 50.0f, (float)Math.Sin(Clock * 2.3f) * 22.0f);
                bee.Steer(anchor + drift, bee.Pace * 0.8f);
                if (point == null)
                {
                    bee.Look(him.Center.X);
                }
                //--- Not over till it has come to its place, or it would swoop from wherever it was still flying.
                return Clock >= seconds && (Vector2.Distance(bee.At, anchor) < 120.0f || Clock > seconds + 3.0f);
            }
        }

        /// <summary>Flies across over him to the far side, surging and easing as it goes, flat out in the middle of the way.</summary>
        private sealed class Pass : Move
        {
            private readonly float height;
            private float fromX, toX, y;

            public Pass(float height) { this.height = height; }

            public override void Begin(BeeCat bee, UserControlledSprite player)
            {
                Rectangle him = player.CollisionRectangle;
                int dir = -SideOf(bee, him);
                fromX = bee.At.X;
                toX = him.Center.X + (dir * 900.0f);
                y = him.Top - height;
            }

            protected override bool Run(BeeCat bee, Rectangle him, UserControlledSprite player)
            {
                float way = MathHelper.Clamp((bee.At.X - fromX) / (toX - fromX), 0.0f, 1.0f);
                float surge = 1.0f + (0.45f * (float)Math.Sin(Clock * 2.1f));
                float dash = way > 0.3f && way < 0.65f ? Swoop.Dash * 0.8f : 1.0f;
                bee.Steer(new Vector2(toX, y + ((float)Math.Sin(Clock * 3.0f) * 30.0f)), bee.Pace * Math.Max(surge, dash), Accel * 0.7f);
                return Math.Abs(bee.At.X - toX) < 60.0f || Clock > 8.0f;
            }
        }

        /// <summary>Rears back and up, then dives through where his head was, biting him if its body meets his, and runs on past him.</summary>
        public sealed class Swoop : Move
        {
            /// <summary>Its top speed, in Paces.</summary>
            public const float Dash = 2.6f;
            private const float Windup = 0.6f;
            private const float Through = 420.0f;
            private int dir;
            private Vector2 back, target;
            private bool diving, bit;

            public override void Begin(BeeCat bee, UserControlledSprite player)
            {
                dir = -SideOf(bee, player.CollisionRectangle);
                back = bee.At + new Vector2(-dir * 140.0f, -110.0f);
            }

            protected override bool Run(BeeCat bee, Rectangle him, UserControlledSprite player)
            {
                if (Clock < Windup)
                {
                    bee.Steer(back, bee.Pace * 0.6f);
                    bee.Look(him.Center.X);
                    return false;
                }

                if (!diving)
                {
                    diving = true;
                    target = new Vector2(him.Center.X, him.Top + 20.0f);
                }

                bee.Steer(target + new Vector2(dir * Through, 0.0f), bee.Pace * Dash, Accel * 2.4f);
                bee.Look(target.X + (dir * Through));
                if (!bit && bee.Bite(player, dir))
                {
                    bit = true;
                }

                return (bee.At.X - target.X) * dir > 200.0f || Clock > Windup + 1.8f;
            }
        }

        /// <summary>Hangs low where the swoop left it, facing him, its beat slowed: the moment he can reach it.</summary>
        private sealed class Rest : Move
        {
            private Vector2 spot;

            public override void Begin(BeeCat bee, UserControlledSprite player) { spot = new Vector2(bee.At.X, bee.Floor(bee.At.X)); }

            protected override bool Run(BeeCat bee, Rectangle him, UserControlledSprite player)
            {
                bee.Steer(spot, bee.Pace * 0.4f);
                bee.Look(him.Center.X);
                return Clock >= 1.6f;
            }
        }

        /// <summary>Climbs up and on, back out of his reach.</summary>
        private sealed class Climb : Move
        {
            private Vector2 to;

            public override void Begin(BeeCat bee, UserControlledSprite player)
            {
                Rectangle him = player.CollisionRectangle;
                to = new Vector2(bee.At.X + (bee.Facing * 260.0f), Math.Min(bee.At.Y - 300.0f, him.Top - 260.0f));
            }

            protected override bool Run(BeeCat bee, Rectangle him, UserControlledSprite player)
            {
                bee.Steer(to, bee.Pace * 1.2f);
                return Vector2.Distance(bee.At, to) < 40.0f || Clock > 1.6f;
            }
        }

        /// <summary>Knocked back by a blow, shedding the speed it was given, wings fluttering.</summary>
        private sealed class Reel : Move
        {
            protected override bool Run(BeeCat bee, Rectangle him, UserControlledSprite player)
            {
                bee.Steer(bee.At, 0.0f);
                return Clock >= 0.6f;
            }
        }

        /// <summary>Beaten, it flies off up and away from him and is gone once out of the view.</summary>
        private sealed class Leave : Move
        {
            private readonly int side;
            private Vector2 to;

            public Leave(int side) { this.side = side; }

            public override void Begin(BeeCat bee, UserControlledSprite player) { to = bee.At + new Vector2(side * 1600.0f, -900.0f); }

            protected override bool Run(BeeCat bee, Rectangle him, UserControlledSprite player)
            {
                bee.Steer(to, bee.Pace * 1.8f);
                return (Clock > 1.0f && !bee.Bounds.Intersects(bee.level.ViewWorld)) || Clock > 6.0f;
            }
        }
    }
}
