using System;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Models;
using PMGuanabo2x4.Sprites;

namespace PMGuanabo2x4.Creatures
{
    /// <summary>The horse he rides (L13's Cerro as Gómez, Fabio 2026-12-02; any chapter, any leader with a seated picture): while he is west
    /// of MountTo (and east of MountFrom, if given, where it waits for him) he is drawn astride it (Horseback) and his walking sprite is not;
    /// past it he is on foot and it stands where he left it.</summary>
    public sealed class Mount : Creature
    {
        private readonly Horseback back;
        private readonly float until;
        private UserControlledSprite by;
        private float ground = float.NaN;
        private float standsAt = float.NaN;

        public Mount(Level level, CreatureModel model)
            : base(level, model)
        {
            back = new Horseback(new HorseRig(model.Mount, Load), new RiderRig(model.Rider, Load), Inks.Player);
            until = model.MountTo;
            from = model.MountFrom;
            comesOn = model.ComesOn;
            comesFrom = model.ComesFrom;
            led = string.IsNullOrWhiteSpace(comesOn) ? float.NaN : comesFrom;
            back.Root = Root;
        }

        //--- Kept back with the column until ComesOn, at ComesFrom; then led up to him at a walk. NaN once he has it, or when never kept back.
        private readonly string comesOn;
        private readonly float comesFrom;
        private float led;

        /// <summary>Led up the line at a brisk walk, a man at its head: quicker than his, so it comes up with him when he walks on.</summary>
        private const float LeadPace = 210.0f;

        /// <summary>Run up at a trot, the man running at its head, while it is behind him past MountFrom (he is walking on without it).</summary>
        private const float TrotPace = 280.0f;

        /// <summary>True once he is on it: whoever led it lets go.</summary>
        public bool Ridden { get { return back.Ridden; } }

        /// <summary>Where its head is along the line, in the world, kept as it moves (its bit is posed only when drawn): where its leader walks.</summary>
        public float Head { get { return back.Root.X + (back.Horse.Way * HeadReach); } }

        /// <summary>From its feet's middle to its muzzle, along the line.</summary>
        private const float HeadReach = 130.0f;

        public int Way { get { return back.Horse.Way; } }

        /// <summary>How fast it is going along the line, px a second.</summary>
        public float Pace { get { return back.Horse.Speed; } }

        /// <summary>The leading man's hand this frame: the rein runs from the bit to it instead of hanging.</summary>
        public void HoldRein(Vector2 hand)
        {
            back.Hand = hand;
        }

        /// <summary>West of this he is on foot and the horse waits for him at it; zero, astride from the start.</summary>
        private readonly float from;

        public override bool Present { get { return true; } }

        public override Rectangle Body { get { return Rectangle.Empty; } }

        public override bool Reached(Rectangle reach) { return false; }

        public override KickResult Kicked(int fromSide) { return KickResult.Missed; }

        public override Rectangle Bounds
        {
            get { return new Rectangle((int)back.Root.X - 300, (int)back.Root.Y - 500, 600, 560); }
        }

        public override void Update(float elapsed, UserControlledSprite player)
        {
            by = player;
            Rectangle body = player.CollisionRectangle;
            if (!float.IsNaN(led))
            {
                Comes(body, elapsed);
                return;
            }

            bool before = from > 0.0f && body.Center.X < from;
            bool riding = !before && body.Center.X <= until;
            float stands = before ? from : until + 40.0f;
            //--- Another horse may carry him: this one unsets Mounted only as he gets off it.
            if (riding != back.Ridden || (riding && !player.Mounted))
            {
                player.Mounted = riding;
                Trace(riding ? "carries him" : "stands at " + (int)stands);
            }
            if (riding)
            {
                back.Ride(body.Center.X, body.Bottom, elapsed);
            }
            else
            {
                if (float.IsNaN(ground) || stands != standsAt)
                {
                    float y = level.TerrainBelow(stands, Root.Y - 400.0f);
                    ground = y < float.MaxValue ? y : Root.Y;
                    standsAt = stands;
                }
                back.Stand(stands, ground, elapsed);
            }
        }

        /// <summary>Kept with the column until its signal, then led up to where he waits for it (never short of MountFrom); he mounts once it is by him.</summary>
        private void Comes(Rectangle body, float elapsed)
        {
            float to = Math.Max(from, body.Center.X);
            float y = level.TerrainBelow(led, Root.Y - 400.0f);
            float feet = y < float.MaxValue ? y : Root.Y;
            if (!level.Events.HasFired(comesOn))
            {
                back.Stand(led, feet, elapsed);
                return;
            }

            //--- By him, past where he may mount: he takes it there, walking or standing.
            if (body.Center.X >= from && Math.Abs(body.Center.X - led) < 60.0f)
            {
                back.Stand(led, feet, elapsed);
                Trace("is led up to him at " + (int)led);
                led = float.NaN;
                return;
            }

            if (led < to - 4.0f)
            {
                led = Math.Min(to, led + ((to - led > 60.0f && body.Center.X >= from ? TrotPace : LeadPace) * elapsed));
                back.Lead(led, feet, elapsed);
                return;
            }

            back.Stand(led, feet, elapsed);
        }

        public override void Draw(SpriteBatch batch)
        {
            if (by != null)
            {
                //--- At his depth, as his own sprite would be drawn.
                back.Draw(batch, by.DrawDepth - Depths.Part);
            }
        }
    }
}
