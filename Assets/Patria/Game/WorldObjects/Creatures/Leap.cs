using System;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Models;
using PMGuanabo2x4.Sprites;

namespace PMGuanabo2x4.Creatures
{
    /// <summary>Biajacas in a pool: now and then one leaps out between MinX and MaxX, arcs, and falls back with a splash. Only the leap is ever seen.</summary>
    public sealed class Leap : Creature
    {
        private struct Fish
        {
            public Vector2 At;
            public Vector2 Velocity;
            public float Wait;
            public bool Out;
        }

        private readonly Texture2D picture;
        private readonly Fish[] fish;

        private const float Gravity = 900.0f;

        public Leap(Level level, CreatureModel model)
            : base(level, model)
        {
            picture = Load(model.TextureName);
            fish = new Fish[Math.Max(1, model.Count)];

            for (int i = 0; i < fish.Length; i++)
            {
                fish[i].Wait = 1.0f + ((float)Game2x4.rnd.NextDouble() * 5.0f);
            }
        }

        public override bool Present { get { return true; } }

        public override Rectangle Body { get { return Rectangle.Empty; } }

        public override bool Reached(Rectangle reach) { return false; }

        public override KickResult Kicked(int fromSide) { return KickResult.Missed; }

        public override Rectangle Bounds
        {
            get { return new Rectangle((int)model.MinX - 60, model.Position.Y - 260, (int)(model.MaxX - model.MinX) + 120, 320); }
        }

        public override void Update(float elapsed, UserControlledSprite player)
        {
            if (elapsed <= 0.0f)
            {
                return;
            }

            for (int i = 0; i < fish.Length; i++)
            {
                Fish f = fish[i];

                if (!f.Out)
                {
                    f.Wait -= elapsed;

                    if (f.Wait <= 0.0f)
                    {
                        float x = model.MinX + ((float)Game2x4.rnd.NextDouble() * (model.MaxX - model.MinX));
                        WaterObject water = level.WaterAt(new Rectangle((int)x, model.Position.Y, 2, 2));

                        if (water != null)
                        {
                            int side = Game2x4.rnd.Next(2) == 0 ? -1 : 1;
                            f.At = new Vector2(x, water.SurfaceAt(x) + 4.0f);
                            f.Velocity = new Vector2(side * (50.0f + ((float)Game2x4.rnd.NextDouble() * 70.0f)), -(260.0f + ((float)Game2x4.rnd.NextDouble() * 140.0f)));
                            f.Out = true;
                            water.SplashAt(x, 10, 160.0f);
                        }
                        else
                        {
                            f.Wait = 1.0f;
                        }
                    }
                }
                else
                {
                    f.Velocity.Y += Gravity * elapsed;
                    f.At += f.Velocity * elapsed;
                    WaterObject water = level.WaterAt(new Rectangle((int)f.At.X, (int)f.At.Y, 2, 2));

                    //--- Back in once it is falling and under the surface again, or away if it leapt out of the pool.
                    if (f.Velocity.Y > 0.0f && (water != null ? f.At.Y > water.SurfaceAt(f.At.X) + 6.0f : f.At.Y > model.Position.Y + 60))
                    {
                        water?.SplashAt(f.At.X, 12, 220.0f);
                        f.Out = false;
                        f.Wait = 2.5f + ((float)Game2x4.rnd.NextDouble() * 5.0f);
                    }
                }

                fish[i] = f;
            }
        }

        public override void Draw(SpriteBatch batch)
        {
            Vector2 origin = new Vector2(picture.Width * 0.5f, picture.Height * 0.5f);

            for (int i = 0; i < fish.Length; i++)
            {
                if (!fish[i].Out)
                {
                    continue;
                }

                //--- Nose along its flight; the picture faces right.
                Vector2 v = fish[i].Velocity;
                bool left = v.X < 0.0f;
                float turn = (float)Math.Atan2(v.Y, Math.Abs(v.X)) * (left ? -1.0f : 1.0f);
                batch.Draw(picture, fish[i].At, null, Color.White, turn, origin, Scale, left ? SpriteEffects.FlipHorizontally : SpriteEffects.None, 0.146f);
            }
        }
    }
}
