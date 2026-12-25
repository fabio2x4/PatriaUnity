using System;
using System.Collections.Generic;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;

namespace PMGuanabo2x4
{
    /// <summary>A heavy body's landing: a light kick of the view and a little dust off the ground it lands on.</summary>
    public partial class Level
    {
        private struct DustPuff
        {
            public Vector2 At;
            public Vector2 Velocity;
            public float Radius;
            public float Age;
            public float Life;
        }

        private readonly List<DustPuff> dustPuffs = new List<DustPuff>();
        private readonly Random dustRandom = new Random(2105);

        /// <summary>Dry earth, lighter than the road it comes off.</summary>
        private static readonly Color DustInk = new Color(214, 190, 146);

        /// <summary>The shake of a full drop (a ball out of the mill's mouth): under the lightest the chapters use for a blow.</summary>
        private const float ThudShake = 2.0f;

        /// <summary>A drop this high or more gives the full thud.</summary>
        private const float ThudFull = 160.0f;

        /// <summary>A body landing from a drop: the view kicked a little if it is seen, and dust puffed out from under it.</summary>
        public void Thud(Rectangle body, float drop)
        {
            float strength = MathHelper.Clamp(drop / ThudFull, 0.35f, 1.0f);
            Rectangle seen = ViewWorld;
            seen.Inflate(80, 200);

            if (!seen.Intersects(body))
            {
                return;
            }

            ShakeCamera(ThudShake * strength);

            int count = 5 + (int)(5 * strength);
            for (int i = 0; i < count; i++)
            {
                float side = (float)((dustRandom.NextDouble() * 2.0) - 1.0);
                dustPuffs.Add(new DustPuff
                {
                    At = new Vector2(body.Center.X + (side * body.Width * 0.4f), body.Bottom - 2.0f),
                    Velocity = new Vector2((Math.Sign(side) * 25.0f) + (side * 70.0f * strength), -(float)(6.0 + (dustRandom.NextDouble() * 22.0 * strength))),
                    Radius = (12.0f + (float)(dustRandom.NextDouble() * 10.0)) * (0.7f + (0.3f * strength)),
                    Life = 0.8f + (float)(dustRandom.NextDouble() * 0.5),
                });
            }

            Game2x4.Trace?.WriteLine("    thud at " + body.Center.X + "," + body.Bottom + " from " + (int)drop + "px");
        }

        /// <summary>A body broken to pieces: a puff of its dust out from all round it, and a lighter kick of the view.</summary>
        public void Puff(Rectangle body)
        {
            Rectangle seen = ViewWorld;
            seen.Inflate(80, 200);

            if (!seen.Intersects(body))
            {
                return;
            }

            ShakeCamera(ThudShake * 0.6f);

            for (int i = 0; i < 9; i++)
            {
                float a = (float)(dustRandom.NextDouble() * MathHelper.TwoPi);
                Vector2 away = new Vector2((float)Math.Cos(a), (float)Math.Sin(a));
                dustPuffs.Add(new DustPuff
                {
                    At = body.Center.ToVector2() + (away * body.Width * 0.3f),
                    Velocity = (away * (float)(40.0 + (dustRandom.NextDouble() * 60.0))) - new Vector2(0.0f, 15.0f),
                    Radius = 11.0f + (float)(dustRandom.NextDouble() * 9.0),
                    Life = 0.7f + (float)(dustRandom.NextDouble() * 0.5),
                });
            }

            Game2x4.Trace?.WriteLine("    puff at " + body.Center.X + "," + body.Center.Y);
        }

        /// <summary>A packet of dust the wind lifts off the ground and carries downwind, thinning (L6's loma).</summary>
        public void Blow(Vector2 at, float wind)
        {
            Rectangle seen = ViewWorld;
            seen.Inflate(80, 200);

            if (!seen.Contains(at.ToPoint()))
            {
                return;
            }

            for (int i = 0; i < 5; i++)
            {
                dustPuffs.Add(new DustPuff
                {
                    At = at + new Vector2((float)(dustRandom.NextDouble() * 30.0) - 15.0f, -2.0f - (float)(dustRandom.NextDouble() * 6.0)),
                    Velocity = new Vector2(wind * (0.7f + (float)(dustRandom.NextDouble() * 0.6)), -(float)(10.0 + (dustRandom.NextDouble() * 30.0))),
                    Radius = 8.0f + (float)(dustRandom.NextDouble() * 10.0),
                    Life = 1.2f + (float)(dustRandom.NextDouble() * 0.9),
                });
            }
        }

        private void UpdateDust(float elapsed)
        {
            for (int i = dustPuffs.Count - 1; i >= 0; i--)
            {
                DustPuff puff = dustPuffs[i];
                puff.Age += elapsed;

                if (puff.Age >= puff.Life)
                {
                    dustPuffs.RemoveAt(i);
                    continue;
                }

                puff.At += puff.Velocity * elapsed;
                puff.Velocity *= (float)Math.Exp(-3.5f * elapsed);
                dustPuffs[i] = puff;
            }
        }

        /// <summary>Each puff a soft flat cloud that swells as it thins.</summary>
        private void DrawDust(SpriteBatch spriteBatch)
        {
            Texture2D dot = Game2x4.Water?.Dot;

            if (dot == null)
            {
                return;
            }

            for (int i = 0; i < dustPuffs.Count; i++)
            {
                DustPuff puff = dustPuffs[i];
                float t = puff.Age / puff.Life;
                float r = puff.Radius * (0.8f + (t * 1.1f));
                float alpha = (1.0f - t) * 0.75f;
                spriteBatch.Draw(dot, new Rectangle((int)(puff.At.X - r), (int)(puff.At.Y - (r * 0.55f)), (int)(r * 2.0f), (int)(r * 1.1f)), null, DustInk * alpha, 0.0f, Vector2.Zero, SpriteEffects.None, Depths.Link(0.047f, i));
            }
        }
    }
}
