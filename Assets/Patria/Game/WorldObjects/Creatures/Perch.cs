using System;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Models;
using PMGuanabo2x4.Sprites;

namespace PMGuanabo2x4.Creatures
{
    /// <summary>A tocororo on a branch, a jutía on a trunk, a zunzún at a flower: it keeps its place until he comes within Startle, then is gone for good. Harmless, and out of reach.</summary>
    public sealed class Perch : Creature
    {
        private readonly Texture2D sheet;
        private readonly Texture2D mask;
        private readonly int frames;
        private readonly float depth;

        private bool fleeing;
        private bool gone;
        private float time;
        private readonly float idle;
        private readonly int faces;
        private float fled;
        private int away = 1;
        private Vector2 at;
        private Vector2 dart;

        /// <summary>Seconds it is still drawn once it has taken fright: by then it is out of the picture.</summary>
        private const float FleeSeconds = 3.0f;

        public Perch(Level level, CreatureModel model)
            : base(level, model)
        {
            sheet = Load(model.TextureName);
            mask = level.SilhouetteOf(sheet);
            frames = Math.Max(1, model.Frames);
            depth = model.Depth > 0.0f ? model.Depth : 1.0f;
            at = new Vector2(model.Position.X, model.Position.Y);
            //--- Each keeps its own clock and pace, so a herd never moves as one.
            idle = 2.8f + ((float)Game2x4.rnd.NextDouble() * 1.4f);
            time = (float)Game2x4.rnd.NextDouble() * idle;
            //--- A runner on the ground (a goat, a hen) faces either way; the rest keep the way they were drawn to sit.
            faces = model.Runs && Game2x4.rnd.Next(2) == 0 ? 1 : -1;
        }

        public override bool Present { get { return !gone; } }

        public override Rectangle Body { get { return Rectangle.Empty; } }

        public override bool Reached(Rectangle reach) { return false; }

        public override KickResult Kicked(int fromSide) { return KickResult.Missed; }

        private int FrameWidth { get { return sheet.Width / frames; } }

        public override Rectangle Bounds
        {
            get
            {
                Vector2 p = Apparent();
                int r = (int)(Math.Max(FrameWidth, sheet.Height) * Scale) + 40;
                return new Rectangle((int)p.X - r, (int)p.Y - r, r * 2, r * 2);
            }
        }

        public override void Update(float elapsed, UserControlledSprite player)
        {
            if (gone || elapsed <= 0.0f)
            {
                return;
            }

            time += elapsed;
            Rectangle him = player.CollisionRectangle;

            if (!fleeing && model.Startle >= 0.0f && Math.Abs(him.Center.X - Apparent().X) < (model.Startle > 0.0f ? model.Startle : 220.0f))
            {
                fleeing = true;
                away = him.Center.X < at.X ? 1 : -1;
                Trace("takes fright at " + him.Center.X);
            }

            if (fleeing)
            {
                fled += elapsed;
                float pace = model.Pace > 0.0f ? model.Pace : 260.0f;
                at += model.FleesUp ? new Vector2(0.0f, -pace * elapsed) : model.Runs ? new Vector2(away * pace * elapsed, 0.0f) : new Vector2(away * pace, -pace * 0.55f) * elapsed;
                gone = fled >= FleeSeconds;
                return;
            }

            //--- A hoverer darts about its flower now and then; a sitter only shifts.
            if (model.Hovers)
            {
                if (Game2x4.rnd.NextDouble() < elapsed * 0.8)
                {
                    dart = new Vector2((float)(Game2x4.rnd.NextDouble() - 0.5) * 40.0f, (float)(Game2x4.rnd.NextDouble() - 0.5) * 24.0f);
                }

                at += ((new Vector2(model.Position.X, model.Position.Y) + dart) - at) * Math.Min(1.0f, elapsed * 6.0f);
            }
        }

        /// <summary>Where it is drawn: at its depth, slid as a depth prop is, with a hoverer's bob.</summary>
        private Vector2 Apparent()
        {
            float bob = model.Hovers && !fleeing ? (float)Math.Sin(time * 9.0f) * 2.5f : 0.0f;
            float centre = level.CameraX + (DepthProp.ViewWidth * 0.5f);
            return new Vector2((at.X * depth) + (centre * (1.0f - depth)), at.Y + bob + (level.ParallaxY * (1.0f - depth)));
        }

        public override void Draw(SpriteBatch batch)
        {
            int frame;

            if (fleeing || model.Hovers)
            {
                //--- The last two frames beat: flight, or a hoverer's wings.
                int first = Math.Max(0, frames - 2);
                frame = first + ((int)(time * (model.Beats > 0.0f ? model.Beats : (model.Hovers ? 22.0f : 10.0f))) % Math.Min(2, frames));
            }
            else
            {
                //--- Sitting: the first frame, now and then the second (a tail flick, a turn of the head).
                frame = frames > 2 && (time % idle) > idle - 0.4f ? 1 : 0;
            }

            int w = FrameWidth;
            Rectangle part = new Rectangle(frame * w, 0, w, sheet.Height);
            Vector2 origin = new Vector2(w * 0.5f, sheet.Height);
            SpriteEffects facing = (fleeing ? away : faces) > 0 ? SpriteEffects.None : SpriteEffects.FlipHorizontally;
            float layer = depth < 1.0f ? level.BehindDepth(depth) - 0.0002f - Own : 0.146f - Own;
            Vector2 p = Apparent();

            batch.Draw(sheet, p, part, Color.White, 0.0f, origin, Scale, facing, layer);

            float wash = depth < 1.0f ? MathHelper.Clamp((1.0f - depth) * 1.2f, 0.0f, 0.85f) * level.HazeStrengthNow : 0.0f;

            if (wash > 0.0f)
            {
                batch.Draw(mask, p, part, level.HazeNow * wash, 0.0f, origin, Scale, facing, layer - 0.00001f);
            }
        }
    }
}
