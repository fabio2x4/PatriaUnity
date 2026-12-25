using System;
using System.Collections.Generic;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Models;

namespace PMGuanabo2x4
{
    /// <summary>Leaves coming down over a stretch: they flutter as they fall, lie a moment where they land, and on water ride its current until they fade.</summary>
    public class LeafFall
    {
        private struct Leaf
        {
            public Vector2 At;
            public float Fall;
            public float Phase;
            public float Spin;
            public float Turn;
            public float Age;
            public float Lying;
            public int Picture;
            public WaterObject On;
            public bool Flip;
        }

        private readonly Rectangle area;
        private readonly float rate;
        private readonly Texture2D[] pictures;
        private readonly List<Leaf> leaves = new List<Leaf>();
        private float owed;

        /// <summary>The most in the air or lying at once, whatever the rate: the cañada is the busiest scene, and this is its share.</summary>
        private const int Cap = 36;

        private const float LieSeconds = 3.0f;
        private const float RideSeconds = 9.0f;

        public LeafFall(LeavesObjectModel model, Texture2D[] pictures)
        {
            area = new Rectangle(model.Position.X, model.Position.Y, Math.Max(1, model.Size.X), Math.Max(1, model.Size.Y));
            rate = model.Rate;
            this.pictures = pictures;
        }

        /// <summary>Only while the view is near: leaves nobody can see are not worth a thought.</summary>
        public void Update(float elapsed, Level level, Rectangle view)
        {
            Rectangle near = view;
            near.Inflate(300, 0);

            if (!near.Intersects(area) || pictures.Length == 0)
            {
                leaves.Clear();
                return;
            }

            Random rnd = Game2x4.rnd;
            owed += rate * elapsed;

            while (owed >= 1.0f)
            {
                owed -= 1.0f;

                if (leaves.Count < Cap)
                {
                    leaves.Add(new Leaf
                    {
                        At = new Vector2(area.Left + (float)(rnd.NextDouble() * area.Width), area.Top),
                        Fall = 32.0f + (float)(rnd.NextDouble() * 30.0),
                        Phase = (float)(rnd.NextDouble() * MathHelper.TwoPi),
                        Spin = 1.5f + (float)(rnd.NextDouble() * 2.0),
                        Picture = rnd.Next(pictures.Length),
                        Flip = rnd.Next(2) == 0,
                    });
                }
            }

            for (int i = leaves.Count - 1; i >= 0; i--)
            {
                Leaf l = leaves[i];
                l.Age += elapsed;

                if (l.On != null)
                {
                    //--- Riding: carried by the current and the swell, a little nod with the ripples.
                    l.Lying += elapsed;
                    l.At.X += (l.On.Current + (6.0f * (float)Math.Sin(l.Age * 0.7f + l.Phase))) * elapsed;
                    l.At.Y = l.On.SurfaceAt(l.At.X) - 1.0f;
                    l.Turn = 0.12f * (float)Math.Sin(l.Age * 1.6f + l.Phase);
                    Rectangle pool = l.On.CollisionRectangle;

                    if (l.Lying > RideSeconds || l.At.X < pool.Left || l.At.X > pool.Right)
                    {
                        leaves.RemoveAt(i);
                        continue;
                    }
                }
                else if (l.Lying > 0.0f)
                {
                    l.Lying += elapsed;

                    if (l.Lying > LieSeconds)
                    {
                        leaves.RemoveAt(i);
                        continue;
                    }
                }
                else
                {
                    //--- Falling: side to side as a leaf does, turning with each swing.
                    float swing = (float)Math.Sin((l.Age * l.Spin) + l.Phase);
                    l.At += new Vector2(swing * 34.0f * DepthProp.Wind, l.Fall) * elapsed;
                    l.Turn = swing * 0.9f;
                    WaterObject water = level.WaterAt(new Rectangle((int)l.At.X, (int)l.At.Y, 2, 2));

                    if (water != null && l.At.Y >= water.SurfaceAt(l.At.X) - 1.0f)
                    {
                        l.On = water;
                        water.Disturb(l.At.X, 4.0f, 0.4f);
                    }
                    else if (l.At.Y > area.Bottom)
                    {
                        l.Lying = 0.001f;
                        l.Turn = 0.0f;
                    }
                }

                leaves[i] = l;
            }
        }

        public void Draw(SpriteBatch batch, float depth)
        {
            for (int i = 0; i < leaves.Count; i++)
            {
                Leaf l = leaves[i];
                Texture2D p = pictures[l.Picture];
                float fade = l.On != null ? 1.0f - MathHelper.Clamp((l.Lying - (RideSeconds - 1.5f)) / 1.5f, 0.0f, 1.0f)
                    : l.Lying > 0.0f ? 1.0f - MathHelper.Clamp((l.Lying - (LieSeconds - 1.0f)) / 1.0f, 0.0f, 1.0f) : 1.0f;
                batch.Draw(p, l.At, null, Color.White * fade, l.Turn, new Vector2(p.Width * 0.5f, p.Height * 0.5f), 1.0f,
                    l.Flip ? SpriteEffects.FlipHorizontally : SpriteEffects.None, Depths.Link(depth, i));
            }
        }
    }
}
