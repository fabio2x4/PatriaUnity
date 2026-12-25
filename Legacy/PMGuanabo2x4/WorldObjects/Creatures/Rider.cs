using System;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Models;
using PMGuanabo2x4.Sprites;

namespace PMGuanabo2x4.Creatures
{
    /// <summary>A leader astride his horse who rides off on his own (L11, 17 May: Gómez goes out with forty horse after the Bayamo convoy,
    /// Fabio 2026-12-06): he waits in the saddle, the horse shifting under him; on WakesOn he walks it on, gathers to Pace, follows the
    /// ground east past MaxX and, once out of sight, is gone. With HaltX he comes to meet the player and reins in there (L9, Maceo), and
    /// on TurnsOn (once reined in) rides back the way he came, at Gallop if given, saying FleeSignal. The same Horseback as Mount, driven by itself and not by the player.</summary>
    public sealed class Rider : Creature
    {
        private readonly Horseback back;
        private readonly float pace;
        private float x;
        private float speed;
        private bool going;
        private bool gone;

        /// <summary>How fast he gathers to his pace, px/s².</summary>
        private const float Gather = 90.0f;

        /// <summary>How fast he gathers to a Gallop, px/s².</summary>
        private const float Spur = 520.0f;

        public Rider(Level level, CreatureModel model)
            : base(level, model)
        {
            back = new Horseback(new HorseRig(model.Mount ?? "BP943HORSEB", Load), new RiderRig(model.Rider ?? "SS004GOMEZRIDE", Load), Inks.Leader);
            pace = model.Pace > 0.0f ? model.Pace : 260.0f;
            x = Root.X;
            back.Horse.Way = model.FlipX ? -1 : 1;

            bool turns = !string.IsNullOrWhiteSpace(model.TurnsOn);
            if (!string.IsNullOrWhiteSpace(model.WakesOn))
            {
                if (level.Events.HasFired(model.WakesOn) && (!turns || level.Events.HasFired(model.TurnsOn)))
                {
                    //--- Back at a checkpoint after he left: he is long gone.
                    gone = true;
                }
                else if (level.Events.HasFired(model.WakesOn))
                {
                    //--- Back at a checkpoint after he came: he waits where he reined in.
                    x = model.HaltX;
                    halted = true;
                }
                else
                {
                    level.Events.Subscribe(model.WakesOn, () => { if (!going && !halted) { going = true; Trace("rides out"); } });
                }
            }

            if (turns && !gone)
            {
                level.Events.Subscribe(model.TurnsOn, () =>
                {
                    if (!turned && model.HaltX > 0.0f && !halted)
                    {
                        //--- Called back before he has reined in: he comes on, stands a moment where he is seen, then turns.
                        turnAfter = Hold;
                    }
                    else
                    {
                        TurnBack();
                    }
                });
            }
        }

        private bool halted;
        private bool turned;

        //--- Seconds left to stand before he turns, once reined in; below zero, no turn waiting.
        private float turnAfter = -1.0f;

        /// <summary>How long he stands reined in before turning back, when called back on his way in.</summary>
        private const float Hold = 1.2f;

        private void TurnBack()
        {
            if (!turned)
            {
                turned = true;
                halted = false;
                going = true;
                speed = 0.0f;
                turnAfter = -1.0f;
                back.Horse.Way = -back.Horse.Way;
                Trace("turns and rides back");
                Publish(model.FleeSignal);
            }
        }

        /// <summary>How far before the player he reins in, when they meet short of HaltX.</summary>
        private const float MeetGap = 230.0f;

        /// <summary>How hard he reins in to HaltX, px/s².</summary>
        private const float Rein = 160.0f;

        public override bool Present { get { return !gone; } }

        public override Rectangle Body { get { return Rectangle.Empty; } }

        public override bool Reached(Rectangle reach) { return false; }

        public override KickResult Kicked(int fromSide) { return KickResult.Missed; }

        public override Rectangle Bounds
        {
            get { return new Rectangle((int)x - 320, (int)back.Root.Y - 520, 640, 580); }
        }

        private float Feet(float at)
        {
            float y = level.TerrainBelow(at, back.Root.Y == 0.0f ? Root.Y - 400.0f : back.Root.Y - 200.0f);
            return (y < float.MaxValue ? y : Root.Y) - model.Back;
        }

        public override void Update(float elapsed, UserControlledSprite player)
        {
            if (gone)
            {
                return;
            }

            if (halted && turnAfter >= 0.0f)
            {
                turnAfter -= elapsed;
                if (turnAfter < 0.0f)
                {
                    TurnBack();
                }
            }

            if (going)
            {
                bool gallops = turned && model.Gallop > 0.0f;
                speed = gallops ? Math.Min(model.Gallop, speed + (Spur * elapsed)) : Math.Min(pace, speed + (Gather * elapsed));
                if (model.HaltX > 0.0f && !turned)
                {
                    //--- Coming to meet him: eased down to a walk and a stand at HaltX, or a little before him wherever they meet.
                    float him = player.CollisionRectangle.Center.X;
                    float left = Math.Min((model.HaltX - x) * back.Horse.Way, ((him - x) * back.Horse.Way) - MeetGap);
                    speed = Math.Min(speed, (float)Math.Sqrt(2.0f * Rein * Math.Max(0.0f, left)));
                    if (left <= 1.0f)
                    {
                        x = (model.HaltX - x) * back.Horse.Way <= 1.0f ? model.HaltX : x;
                        speed = 0.0f;
                        going = false;
                        halted = true;
                        Trace("reins in at " + (int)x);
                    }
                }
                x += speed * back.Horse.Way * elapsed;
                Rectangle seen = level.ViewWorld;
                seen.Inflate(360, 0);
                bool past = (back.Horse.Way > 0 && x > model.MaxX) || (back.Horse.Way < 0 && x < model.MinX);
                if (past && (x < seen.Left || x > seen.Right))
                {
                    //--- Only out of sight: never gone in front of the player's eyes.
                    gone = true;
                    Trace("is gone at " + (int)x);
                    return;
                }
            }

            //--- Ridden in place while he waits: the horse at ease under him, his seat on its back.
            back.Ride(x, Feet(x), elapsed);
        }

        public override void Draw(SpriteBatch batch)
        {
            if (!gone)
            {
                //--- On the plane behind the player, in front of the scenery, as the leaders stand (Leader's 0.125).
                back.Draw(batch, 0.124f + (model.Back * 0.000016f) - (Horseback.Span * Depths.Tie));
            }
        }
    }
}
