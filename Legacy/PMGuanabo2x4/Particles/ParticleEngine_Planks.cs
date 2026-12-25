using System;
using System.Collections.Generic;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;

namespace PMGuanabo2x4.Particles
{
    /// <summary>Old wood coming apart: its own picture cut into a few big boards, flung, spinning, landing on the real ground and fading where they lie.</summary>
    public class ParticleEngine_Planks : ParticleEngineBase
    {
        private sealed class Board
        {
            public Rectangle Source;
            public Vector2 Centre;
            public Vector2 Velocity;
            public float Rotation;
            public float Spin;
            public float Life;
            public float Age;
            public bool Landed;
            public float Depth;
        }

        private readonly Texture2D wood;
        private readonly float scale;
        private readonly Func<float, float, float> groundBelow;
        private readonly List<Board> boards = new List<Board>();

        private const float Gravity = 1700.0f;

        /// <summary>Fraction of its fall a board keeps on striking the ground, upward, once.</summary>
        private const float Bounce = 0.28f;

        private const float FadeSeconds = 0.5f;

        /// <summary>In front of crates (about 0.099), behind sprites and their shadows; one step apart so no two boards swap.</summary>
        private const float FrontDepth = 0.090f;

        /// <param name="groundBelow">World Y of the ground under an x, looking down from a y; float.MaxValue where there is none.</param>
        public ParticleEngine_Planks(Texture2D wood, Rectangle body, Func<float, float, float> groundBelow)
            : base(new List<Texture2D>() { CommonTextures.EmptyTexture4Line })
        {
            this.wood = wood;
            this.groundBelow = groundBelow;
            this.scale = body.Width / (float)Math.Max(1, wood.Width);
            Area = body;
            EngineType = ParticleEngineType.ObjectExplosion;

            Random rnd = Game2x4.rnd;

            //--- Boards run along the long side, as a crate's do; each board then splits once where it tore.
            bool tall = wood.Height > wood.Width;
            int bands = Math.Max(2, Math.Min(4, (int)Math.Round((tall ? wood.Height : wood.Width) / (float)Math.Max(1, tall ? wood.Width : wood.Height) * 2.0f)));
            int across = tall ? wood.Height : wood.Width;
            int along = tall ? wood.Width : wood.Height;

            int start = 0;
            for (int b = 0; b < bands; b++)
            {
                int end = b == bands - 1 ? across : start + (across / bands) + rnd.Next(-across / (bands * 5), across / (bands * 5) + 1);
                int tear = (int)(along * Range(rnd, 0.3f, 0.7f));

                AddBoard(rnd, body, tall ? new Rectangle(0, start, tear, end - start) : new Rectangle(start, 0, end - start, tear));
                AddBoard(rnd, body, tall ? new Rectangle(tear, start, along - tear, end - start) : new Rectangle(start, tear, end - start, along - tear));
                start = end;
            }
        }

        private void AddBoard(Random rnd, Rectangle body, Rectangle source)
        {
            if (source.Width <= 0 || source.Height <= 0)
            {
                return;
            }

            Vector2 centre = new Vector2(body.Left + ((source.Center.X) * scale), body.Top + ((source.Center.Y) * scale));

            //--- Outward from the middle of what broke, and the top flies higher than the foot.
            float side = (centre.X - body.Center.X) / Math.Max(1.0f, body.Width * 0.5f);
            float high = 1.0f - ((centre.Y - body.Top) / Math.Max(1.0f, body.Height));

            boards.Add(new Board
            {
                Source = source,
                Centre = centre,
                Velocity = new Vector2((side * Range(rnd, 90.0f, 220.0f)) + Range(rnd, -40.0f, 40.0f), -Range(rnd, 160.0f, 300.0f) - (high * Range(rnd, 60.0f, 180.0f))),
                Spin = Range(rnd, 3.0f, 8.0f) * (side < 0.0f ? -1.0f : 1.0f),
                Life = Range(rnd, 1.6f, 2.3f),
                Depth = FrontDepth + (boards.Count * 0.0004f),
            });
        }

        public override bool IsDead { get { return boards.Count == 0; } }

        public override void Update(GameTime gameTime)
        {
            float elapsed = (float)gameTime.ElapsedGameTime.TotalSeconds;

            for (int i = boards.Count - 1; i >= 0; i--)
            {
                Board board = boards[i];
                board.Age += elapsed;

                if (board.Age >= board.Life)
                {
                    boards.RemoveAt(i);
                    continue;
                }

                float rest = Math.Min(board.Source.Width, board.Source.Height) * scale * 0.5f;

                if (!board.Landed)
                {
                    board.Velocity.Y += Gravity * elapsed;
                    board.Centre += board.Velocity * elapsed;
                    board.Rotation += board.Spin * elapsed;

                    float ground = groundBelow(board.Centre.X, board.Centre.Y - rest);

                    if (board.Velocity.Y > 0.0f && board.Centre.Y + rest >= ground)
                    {
                        board.Centre.Y = ground - rest;

                        //--- One dull bounce, then it lies there.
                        if (board.Velocity.Y > 220.0f)
                        {
                            board.Velocity = new Vector2(board.Velocity.X * 0.45f, -board.Velocity.Y * Bounce);
                            board.Spin *= 0.4f;
                        }
                        else
                        {
                            board.Landed = true;
                            board.Velocity = Vector2.Zero;
                        }
                    }
                }
                else
                {
                    //--- A board lies on its broad face: ease it flat rather than leave it balanced on an edge.
                    float flat = board.Source.Width >= board.Source.Height ? 0.0f : MathHelper.PiOver2;
                    float target = flat + ((float)Math.Round((board.Rotation - flat) / MathHelper.Pi) * MathHelper.Pi);
                    board.Rotation = MathHelper.Lerp(board.Rotation, target, Math.Min(1.0f, elapsed * 14.0f));
                }
            }
        }

        public override void Draw(SpriteBatch spriteBatch)
        {
            for (int i = 0; i < boards.Count; i++)
            {
                Board board = boards[i];
                float alpha = MathHelper.Clamp((board.Life - board.Age) / FadeSeconds, 0.0f, 1.0f);
                Vector2 origin = new Vector2(board.Source.Width * 0.5f, board.Source.Height * 0.5f);

                spriteBatch.Draw(wood, new Vector2((float)Math.Round(board.Centre.X), (float)Math.Round(board.Centre.Y)), board.Source,
                    Color.White * alpha, board.Rotation, origin, scale, SpriteEffects.None, board.Depth);
            }
        }

        private static float Range(Random rnd, float min, float max)
        {
            return min + ((float)rnd.NextDouble() * (max - min));
        }
    }
}
