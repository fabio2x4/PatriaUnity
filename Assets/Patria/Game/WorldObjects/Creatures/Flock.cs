using System;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Models;
using PMGuanabo2x4.Sprites;

namespace PMGuanabo2x4.Creatures
{
    /// <summary>Birds crossing far off, once: from MinX to MaxX at a depth of their own once he passes WakesAtX or WakesOn fires, wings beating, gone at the end; or people walking, a procession with candles. Harmless, and out of reach.</summary>
    public sealed class Flock : Creature
    {
        private readonly Texture2D sheet;
        private readonly Texture2D mask;
        private readonly int frames;
        private readonly float depth;
        private readonly int count;
        private readonly int heading;
        private readonly float[] lag;
        private readonly float[] beat;

        private bool flying;
        private bool gone;
        private float travelled;
        private float time;

        private static readonly Color Negro = new Color(20, 17, 14);

        //--- A flock on the line is in a cave, lit from below by the fire.
        private static readonly Color FireLit = new Color(255, 196, 128);

        public Flock(Level level, CreatureModel model)
            : base(level, model)
        {
            sheet = Load(model.TextureName);
            mask = level.SilhouetteOf(sheet);
            frames = Math.Max(1, model.Frames);
            depth = model.Depth > 0.0f ? model.Depth : 0.5f;
            count = Math.Max(1, model.Count);
            heading = model.MaxX >= model.MinX ? 1 : -1;
            lag = new float[count];
            beat = new float[count];

            for (int i = 0; i < count; i++)
            {
                //--- Walkers keep one behind the other, a body and a half apart; birds bunch.
                lag[i] = model.Walks ? i * ((FrameWidth * Scale * 1.6f) + Game2x4.rnd.Next(24)) : i == 0 ? 0.0f : (40.0f * ((i + 1) / 2)) + Game2x4.rnd.Next(12);
                beat[i] = (float)Game2x4.rnd.NextDouble();
            }

            if (!string.IsNullOrWhiteSpace(model.WakesOn))
            {
                gone = level.Events.HasFired(model.WakesOn);
                level.Events.Subscribe(model.WakesOn, SetOff);
            }
        }

        private void SetOff()
        {
            if (!flying && !gone)
            {
                flying = true;
                Trace("sets off at " + model.WakesOn);
            }
        }

        public override bool Present { get { return flying && !gone; } }

        public override Rectangle Body { get { return Rectangle.Empty; } }

        public override bool Reached(Rectangle reach) { return false; }

        public override KickResult Kicked(int fromSide) { return KickResult.Missed; }

        private float Pace { get { return model.Pace > 0.0f ? model.Pace : 110.0f; } }

        private int FrameWidth { get { return sheet.Width / frames; } }

        public override Rectangle Bounds
        {
            get
            {
                Vector2 lead = Apparent(0);
                int reach = (int)(((lag.Length > 0 ? lag[lag.Length - 1] : 0.0f) * depth) + (FrameWidth * Scale)) + 40;
                return new Rectangle((int)lead.X - reach, (int)lead.Y - reach, reach * 2, reach * 2);
            }
        }

        public override void Update(float elapsed, UserControlledSprite player)
        {
            if (gone)
            {
                return;
            }

            if (!flying && level.Events.HasFired(model.Until))
            {
                gone = true;
                return;
            }

            if (!flying && string.IsNullOrWhiteSpace(model.WakesOn) && player.CollisionRectangle.Center.X >= model.WakesAtX)
            {
                flying = true;
                Trace("sets off at " + player.CollisionRectangle.Center.X);
            }

            if (!flying)
            {
                return;
            }

            time += elapsed;
            travelled += Pace * elapsed;

            if (travelled - (lag.Length > 0 ? lag[lag.Length - 1] : 0.0f) > Math.Abs(model.MaxX - model.MinX))
            {
                gone = true;
                Trace("is gone");
            }
        }

        /// <summary>Where one bird is on screen, in world pixels: along its path at its depth, slid as a depth prop is.</summary>
        private Vector2 Apparent(int i)
        {
            float x = model.MinX + (heading * (travelled - lag[i]));
            float y = model.Walks ? model.Position.Y + (float)(Math.Abs(Math.Sin((time * 3.0f) + (i * 1.7f))) * -1.5f)
                : model.Position.Y + ((i % 2 == 0 ? 1 : -1) * lag[i] * 0.35f) + (float)(Math.Sin((time * 0.7f) + (i * 1.3f)) * 10.0f);
            float centre = level.CameraX + (DepthProp.ViewWidth * 0.5f);
            return new Vector2((x * depth) + (centre * (1.0f - depth)), y + (level.ParallaxY * (1.0f - depth)));
        }

        public override void Draw(SpriteBatch batch)
        {
            float wash = MathHelper.Clamp((1.0f - depth) * 1.2f, 0.0f, 0.85f) * level.HazeStrengthNow;
            Color ink = Color.Lerp(Negro, level.HazeNow, wash);
            //--- On the line, as bats in a cave: in front of the scenery they fly through, behind him.
            float layer = (depth >= 1.0f ? 0.125f : level.BehindDepth(depth) - 0.0002f) - (Serial % 8 * 0.00001f);
            int w = FrameWidth;

            for (int i = 0; i < count; i++)
            {
                if (travelled < lag[i])
                {
                    continue;
                }

                int frame = (int)((time * (model.Beats > 0.0f ? model.Beats : 2.5f) * frames) + (beat[i] * frames)) % frames;
                Vector2 p = Apparent(i);
                batch.Draw(depth >= 1.0f ? sheet : mask, p, new Rectangle(frame * w, 0, w, sheet.Height), depth >= 1.0f ? FireLit : ink, 0.0f, new Vector2(w * 0.5f, sheet.Height * 0.5f),
                    Scale, heading < 0 ? SpriteEffects.FlipHorizontally : SpriteEffects.None, Depths.Link(layer, i));

                //--- Each one's candle, wavering on its own.
                if (model.Glow > 0.0f && model.GlowAt.HasValue)
                {
                    float gx = (heading < 0 ? w - model.GlowAt.Value.X : model.GlowAt.Value.X) - (w * 0.5f);
                    float flame = 0.75f + (0.1f * (float)Math.Sin((time * 9.0f) + (i * 2.3f)));
                    level.AddGlow(p + (new Vector2(gx, model.GlowAt.Value.Y - (sheet.Height * 0.5f)) * Scale), model.Glow, flame);
                }
            }
        }
    }
}
