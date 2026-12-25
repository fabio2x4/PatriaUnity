using System;
using System.Collections.Generic;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Sprites;

namespace PMGuanabo2x4
{
    /// <summary>Boards nailed across a way: held with the reach key and pulled away from, with strain, a plank gives each time; the last leaves a gap at its foot to crawl under.</summary>
    public class BoardsObject : StillObject
    {
        private const float DefaultPullSeconds = 1.2f;

        /// <summary>How far his front may be from its face and still have hold of it: walking into it he stops 12 short of its body.</summary>
        private const int Reach = 18;

        private readonly BoardsObjectModel model;
        private readonly Level level;
        private readonly List<Texture2D> stages;
        /// <summary>How far back a plank's throw may leave him and still have him step in again with A held.</summary>
        private const int StepInReach = 90;

        private int stage;
        private float strain;

        /// <summary>True from a plank giving until he lets go of A: up again, he steps back in to pull the next.</summary>
        private bool kept;

        public BoardsObject(Texture2D whole, List<Texture2D> stages, BoardsObjectModel model, UserControlledSprite player, Level level)
            : base(whole, new Vector2(model.Position.X, model.Position.Y), model.Scale > 0.0f ? model.Scale : 1.0f, player, Intent.Boards)
        {
            this.model = model;
            this.level = level;
            this.stages = stages;

            //--- Opened before the last checkpoint: open again, the planks it lost already down.
            if (!string.IsNullOrWhiteSpace(model.Opens) && level.Events.HasFired(model.Opens) && stages.Count > 0)
            {
                stage = stages.Count;
                textureImage = stages[stage - 1];
            }
        }

        /// <summary>True once every plank that comes off has.</summary>
        public bool Open { get { return stage >= stages.Count; } }

        public override Rectangle CollisionRectangle
        {
            get
            {
                int[] b = model.Body;
                Rectangle box = b != null && b.Length == 4
                    ? new Rectangle((int)(position.X + (b[0] * scale)), (int)(position.Y + (b[1] * scale)), (int)(b[2] * scale), (int)(b[3] * scale))
                    : base.CollisionRectangle;

                if (Open)
                {
                    box.Height -= (int)(model.Gap * scale);
                }

                return box;
            }
        }

        public override void Update(GameTime gameTime)
        {
            float elapsed = (float)gameTime.ElapsedGameTime.TotalSeconds;

            if (Open || Player == null)
            {
                return;
            }

            Rectangle box = CollisionRectangle;
            Rectangle body = Player.CollisionRectangle;
            int side = body.Center.X < box.Center.X ? 1 : -1;
            bool atFace = side > 0 ? Math.Abs(body.Right - box.Left) <= Reach : Math.Abs(box.Right - body.Left) <= Reach;
            bool level = body.Bottom > box.Top && body.Top < box.Bottom;
            bool pulling = atFace && level && Player.OnGround && Player.IsReachingOut && Controls.Held(side > 0 ? Act.Left : Act.Right) && Player.FreeToPry;
            kept &= Player.IsReachingOut;

            if (!pulling)
            {
                if (ReferenceEquals(Player.PryingAt, this))
                {
                    Player.StopPrying();
                }

                int gap = side > 0 ? box.Left - body.Right : body.Left - box.Right;

                if (kept && !atFace && level && gap <= StepInReach && Player.OnGround && Player.FreeToPry)
                {
                    Player.StepBackIn(side);
                }

                strain = Math.Max(0.0f, strain - elapsed * 2.0f);
                return;
            }

            Player.Pry(this, side);
            strain += elapsed;

            if (strain >= PullFor(stage))
            {
                Tear(side);
            }
        }

        /// <summary>Seconds of pulling plank n takes.</summary>
        private float PullFor(int n)
        {
            if (model.Pulls != null && n < model.Pulls.Count && model.Pulls[n] > 0.0f)
            {
                return model.Pulls[n];
            }

            return model.PullSeconds > 0.0f ? model.PullSeconds : DefaultPullSeconds;
        }

        /// <summary>A plank gives: the next picture, splinters off where it was, and he goes back on his seat.</summary>
        private void Tear(int side)
        {
            strain = 0.0f;
            Rectangle before = CollisionRectangle;
            Texture2D was = textureImage;
            stage++;
            textureImage = stages[stage - 1];
            Jolt();

            //--- The splinters fly from the pixels the plank was drawn in, in its own wood, toward him.
            if (!Gone(was, textureImage, before.Bottom - 6, -side))
            {
                int[] band = model.Planks != null && stage - 1 < model.Planks.Count ? model.Planks[stage - 1] : null;
                Rectangle plank = band == null ? before : new Rectangle(before.X, (int)(position.Y + band[0] * scale), before.Width, (int)((band[1] - band[0]) * scale));
                level.BurstSplinters(textureImage, plank);
            }

            Game2x4.Trace?.WriteLine("    " + (Id ?? "boards") + " gives a plank, " + stage + " of " + stages.Count);
            Player.SitBack(side);
            kept = true;
            level.Events.Publish(model.Torn);

            if (Open)
            {
                level.SolidsChanged();
                level.Events.Publish(model.Opens);
            }
        }

        /// <summary>Splinters from what one picture has and the next lost; false if they are not the same size or nothing went.</summary>
        private bool Gone(Texture2D was, Texture2D now, float ground, float toward)
        {
            if (was == null || now == null || was.Width != now.Width || was.Height != now.Height)
            {
                return false;
            }

            Color[] a = new Color[was.Width * was.Height];
            Color[] b = new Color[a.Length];
            was.GetData(a);
            now.GetData(b);

            List<Vector2> points = new List<Vector2>();
            List<Color> colours = new List<Color>();

            //--- Every third pixel of the plank is plenty; its ink lines are kept for the few shards that are dark.
            for (int i = 0; i < a.Length; i += 3)
            {
                Color p = a[i], q = b[i];

                if (p.A < 160 || (q.A > 160 && Math.Abs(p.R - q.R) + Math.Abs(p.G - q.G) + Math.Abs(p.B - q.B) < 24))
                {
                    continue;
                }

                if (p.R + p.G + p.B < 150)
                {
                    continue;
                }

                points.Add(position + (new Vector2(i % was.Width, i / was.Width) * scale));
                colours.Add(p);
            }

            if (points.Count == 0)
            {
                return false;
            }

            level.BurstSplinters(points, colours, ground, toward, Math.Clamp(points.Count / 40, 40, 90));
            return true;
        }
    }
}
