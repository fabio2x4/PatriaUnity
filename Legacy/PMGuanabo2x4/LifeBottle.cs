using System;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;

namespace PMGuanabo2x4
{
    /// <summary>
    /// His life as blood in the bottle (Fabio, 2026-12-15, after Defiance's orb): the cone drains from its tip first, then
    /// the belly's level falls; it sloshes as he moves and when life changes. The HUD's and the pause book's are the same
    /// glass, each with its own blood: the book draws it bigger (zoom) and still, under the same slow sway.
    /// </summary>
    public sealed class LifeBottle
    {
        //--- The glass and its inside as a mask (tools/ballpen/hud.py), printed at twice the bar's size.
        private readonly Texture2D bottle, inside;
        private const float PrintScale = 0.5f;

        //--- From hud.py, in bar pixels: the lip where the neck opens into the cone (NECK1), the cone's tip, the belly's top and bottom rows.
        private const float Lip = 100.0f, Tip = 229.0f, BellyTop = 14.0f, BellyBottom = 88.0f;

        /// <summary>The share of life the cone holds: it drains first, from its tip; the belly holds the rest.</summary>
        private const float ConeShare = 0.4f;

        //--- The belly's middle, about which its blood tilts, and the air left over it when full, so it always has a surface to slosh.
        private const float BellyMiddle = 44.0f, BellyHalf = 38.0f, Headroom = 10.0f;

        //--- The surface is seen from a little above: its near edge, and its far one this much higher at the middle of the belly, closing at the glass.
        private const float FaceTall = 9.0f, NeckFace = 2.0f;

        private readonly BloodLook look = BloodLook.Named(Game2x4.BloodOnBoot);

        /// <summary>The longest step the springs take at once, so a slow frame cannot throw them.</summary>
        private const float SpringStep = 1.0f / 120.0f;

        private float tilt, tiltSpeed, heave, heaveSpeed, chop, clock;
        private Vector2 lastAt, lastSpeed;
        private bool felt;
        private float lastLife = -1.0f;

        /// <summary>The bottle's size at zoom 1, in screen pixels: the bar's.</summary>
        public Vector2 Size => new Vector2(bottle.Width, bottle.Height) * PrintScale;

        public LifeBottle(Texture2D bottle, Texture2D inside)
        {
            this.bottle = bottle;
            this.inside = inside;
        }

        /// <summary>His body's place each frame: a start, a stop or a landing sends the blood against the glass.</summary>
        public void Feel(Vector2 at, float elapsed)
        {
            if (elapsed <= 0.0f)
            {
                return;
            }

            Vector2 speed = (at - lastAt) / elapsed;
            if (!felt || speed.LengthSquared() > 4000.0f * 4000.0f)
            {
                //--- The first frame, or a put back across the world: no push from it.
                felt = true;
                lastAt = at;
                lastSpeed = Vector2.Zero;
                return;
            }

            Vector2 push = Vector2.Clamp((speed - lastSpeed) / elapsed, new Vector2(-6000.0f), new Vector2(6000.0f));
            lastAt = at;
            lastSpeed = speed;

            Settle(elapsed, look.SloshPush * push.X, look.HeavePush * push.Y);

            //--- A hard stop or a landing breaks the surface into short waves that die away.
            chop = Math.Min(1.0f, chop + (Math.Max(0.0f, push.Length() - 900.0f) * 0.00012f));
        }

        /// <summary>Steps the slosh and the heave as damped springs, pushed by pushX and pushY.</summary>
        private void Settle(float elapsed, float pushX, float pushY)
        {
            for (float left = Math.Min(elapsed, 0.1f); left > 0.0f; left -= SpringStep)
            {
                float step = Math.Min(left, SpringStep);
                Swing(ref tilt, ref tiltSpeed, look.SloshHz, look.SloshDamping, pushX, look.MostTilt, step);
                Swing(ref heave, ref heaveSpeed, look.HeaveHz, look.HeaveDamping, pushY, look.MostHeave, step);
            }
        }

        /// <summary>One damped swing, easing into its limit rather than stopping dead against it.</summary>
        private static void Swing(ref float at, ref float speed, float hz, float damping, float push, float most, float step)
        {
            float w = MathHelper.TwoPi * hz;
            float over = at / most;
            speed += ((-w * w * at * (1.0f + (over * over))) - (2.0f * damping * w * speed) + push) * step;
            at = MathHelper.Clamp(at + (speed * step), -most * 1.25f, most * 1.25f);
        }

        /// <summary>
        /// The surface's height off its level at x, in bar pixels, on a line across it that far back (0 near, 1 far): the slosh
        /// from side to side, the middle heaving against the sides, a slow swell, and the short waves of a hard stop.
        /// </summary>
        private float Surface(float x, float back)
        {
            float u = MathHelper.Clamp((x - BellyMiddle) / BellyHalf, -1.3f, 1.5f);
            float t = clock * look.SwellSpeed;
            float k = MathHelper.TwoPi / look.SwellLength;
            float lean = tilt + (look.RestLean * (float)Math.Sin((t * 1.4f) + (back * 0.5f)));

            //--- Up one side and down the other, steepest across the middle, as a first slosh stands in a bowl.
            float side = lean * BellyHalf * (float)Math.Sin(MathHelper.Clamp(u, -1.0f, 1.0f) * MathHelper.PiOver2);
            float middle = heave * (float)Math.Cos(MathHelper.Clamp(u, -1.0f, 1.0f) * MathHelper.Pi);
            float swell = look.Swell * ((0.65f * (float)Math.Sin((x * k) + (t * 2.1f) + (back * 1.1f))) + (0.35f * (float)Math.Sin((x * k * 1.7f) - (t * 1.6f) + 1.3f + (back * 1.6f))));
            float broken = chop * look.Chop * ((1.6f * (float)Math.Sin((x * 0.21f) - (clock * 7.0f) + back)) + (0.9f * (float)Math.Sin((x * 0.34f) + (clock * 9.0f) + (back * 2.0f))));
            return side + middle + swell + broken;
        }

        /// <summary>
        /// The blood at life (0 to 1) and the glass over it, its top left at, zoom times the bar's size. A change of life
        /// since the last draw stirs it; elapsed steps its sway and lets the ripples die.
        /// </summary>
        public void Draw(SpriteBatch spriteBatch, Vector2 at, float zoom, float life, float elapsed)
        {
            life = MathHelper.Clamp(life, 0.0f, 1.0f);
            clock += elapsed;

            if (lastLife >= 0.0f && Math.Abs(lastLife - life) > 0.0001f)
            {
                chop = Math.Min(1.0f, chop + 0.25f);
                tiltSpeed += (lastLife > life ? 1.4f : -0.9f) * look.MostTilt * look.SloshHz;
            }

            lastLife = life;
            chop *= (float)Math.Pow(0.3, elapsed);

            //--- Off the HUD (the book, paused) nothing pushes it: the springs still settle what was there.
            if (!felt)
            {
                Settle(elapsed, 0.0f, 0.0f);
            }

            float cone = MathHelper.Clamp((life - (1.0f - ConeShare)) / ConeShare, 0.0f, 1.0f);
            float belly = MathHelper.Clamp(life / (1.0f - ConeShare), 0.0f, 1.0f);
            float coneEnd = Lip + ((Tip - Lip) * cone);
            float level = BellyBottom - ((BellyBottom - BellyTop - Headroom) * belly);

            //--- Low, the blood beats brighter, as a warning.
            float beat = life < 0.25f ? 0.5f + (0.5f * (float)Math.Sin(clock * 7.0f)) : 0.0f;
            Color blood = Color.Lerp(new Color(150, 28, 24), new Color(214, 52, 40), beat);
            Color deep = Color.Lerp(new Color(78, 10, 12), new Color(120, 22, 20), beat);
            //--- The surface is the same blood, thinner to the light near the back of the glass, its near edge a dark line under a thin gleam.
            Color far = Color.Lerp(new Color(112, 18, 17), new Color(168, 34, 28), beat), near = Color.Lerp(new Color(182, 40, 33), new Color(236, 66, 50), beat);
            Color gleam = new Color(255, 226, 214);
            int height = inside.Height;
            float scale = PrintScale * zoom;

            //--- Finer columns than the bar's own pixels, so the surface's edge is a curve and not steps.
            int sourceWide = Math.Max(1, (int)Math.Round(2.0f / zoom));

            for (int sx = 0; sx < inside.Width; sx += sourceWide)
            {
                float x = sx * PrintScale;
                float top;
                float back = 0.0f;
                bool open = x < Lip;
                //--- The neck shares the belly's level: blood runs on under the collar to the cone's lip.
                if (open)
                {
                    if (belly <= 0.0f)
                    {
                        continue;
                    }

                    top = MathHelper.Clamp(level + Surface(x, 0.0f), 0.0f, BellyBottom);

                    //--- The far edge, up at the back of the round glass; in the neck only a sliver.
                    float half = BellyHalf * (float)Math.Sqrt(Math.Max(0.0f, 1.0f - (float)Math.Pow((level - ((BellyTop + BellyBottom) / 2.0f)) / ((BellyBottom - BellyTop) / 2.0f), 2.0)));
                    float across = half > 1.0f ? (x - BellyMiddle) / half : 2.0f;
                    float face = Math.Max(FaceTall * (float)Math.Sqrt(Math.Max(0.0f, 1.0f - (across * across))), x > BellyMiddle ? NeckFace : 0.0f);
                    back = MathHelper.Clamp(level + Surface(x, 1.0f) - face, 0.0f, top);
                }
                else if (x < coneEnd)
                {
                    top = 0.0f;
                }
                else
                {
                    continue;
                }

                //--- Round: darker toward the glass at either side of the belly.
                //--- On whole rows of the mask, the row its edge falls in laid over by its share, so the edge is smooth however it lies.
                int sy = (int)Math.Ceiling(top / PrintScale);
                float share = sy - (top / PrintScale);
                top = sy * PrintScale;

                //--- The face of the surface, from its far edge to its near one, lighter as it comes near.
                if (open && top - back > 0.25f)
                {
                    int by = Math.Min(sy, (int)Math.Ceiling(back / PrintScale));
                    int rows = Math.Max(1, sy - by);
                    if (by > 0)
                    {
                        spriteBatch.Draw(inside, at + (new Vector2(x, (by - 1) * PrintScale) * zoom), new Rectangle(sx, by - 1, Math.Min(sourceWide, inside.Width - sx), 1), far * (by - (back / PrintScale)), 0.0f, Vector2.Zero, scale, SpriteEffects.None, 0.0f);
                    }

                    const int Steps = 4;
                    for (int b = 0; b < Steps; b++)
                    {
                        int y0 = by + (rows * b / Steps), y1 = by + (rows * (b + 1) / Steps);
                        if (y1 > y0)
                        {
                            Rectangle strip = new Rectangle(sx, y0, Math.Min(sourceWide, inside.Width - sx), y1 - y0);
                            spriteBatch.Draw(inside, at + (new Vector2(x, y0 * PrintScale) * zoom), strip, Color.Lerp(far, near, (b + 0.5f) / Steps), 0.0f, Vector2.Zero, scale, SpriteEffects.None, 0.0f);
                        }
                    }

                    //--- A gleam lying on it where it tips toward the light at the upper left, sliding as it moves.
                    float slope = Surface(x + 1.0f, 0.4f) - Surface(x - 1.0f, 0.4f);
                    float lit = MathHelper.Clamp((slope * 1.6f) + 0.42f, 0.0f, 1.0f) * MathHelper.Clamp((top - back) / 5.0f, 0.0f, 1.0f)
                        * (float)Math.Exp(-Math.Pow((x - BellyMiddle + 12.0f) / 17.0f, 2.0));
                    int gy = by + (int)(rows * 0.42f), high = Math.Max(1, (int)(rows * 0.2f));
                    spriteBatch.Draw(inside, at + (new Vector2(x, gy * PrintScale) * zoom), new Rectangle(sx, gy, Math.Min(sourceWide, inside.Width - sx), high), gleam * (lit * 0.42f), 0.0f, Vector2.Zero, scale, SpriteEffects.None, 0.0f);
                }

                Color body = Color.Lerp(deep, blood, open ? 0.72f + (0.28f * (float)Math.Sin(MathHelper.Pi * MathHelper.Clamp(x / 92.0f, 0.0f, 1.0f))) : 0.85f);
                Color edge = Color.Lerp(near, gleam, 0.22f);
                if (open && sy > 0)
                {
                    spriteBatch.Draw(inside, at + (new Vector2(x, top - PrintScale) * zoom), new Rectangle(sx, sy - 1, Math.Min(sourceWide, inside.Width - sx), 1), edge * share, 0.0f, Vector2.Zero, scale, SpriteEffects.None, 0.0f);
                }

                Rectangle source = new Rectangle(sx, sy, Math.Min(sourceWide, inside.Width - sx), height - sy);
                Vector2 column = at + (new Vector2(x, top) * zoom);
                spriteBatch.Draw(inside, column, source, body, 0.0f, Vector2.Zero, scale, SpriteEffects.None, 0.0f);

                //--- Deeper down, darker, in soft steps from under the surface to the floor of the belly.
                if (open)
                {
                    for (int band = 1; band <= 5; band++)
                    {
                        float floor = top + 4.0f + ((BellyBottom - top) * band / 6.0f);
                        int fy = (int)(floor / PrintScale);
                        if (fy < height)
                        {
                            Rectangle low = new Rectangle(source.X, fy, source.Width, height - fy);
                            spriteBatch.Draw(inside, at + (new Vector2(x, floor) * zoom), low, deep * 0.14f, 0.0f, Vector2.Zero, scale, SpriteEffects.None, 0.0f);
                        }
                    }
                }

                //--- Where it meets the front of the glass: a thin lit edge, and the shade just under it.
                if (open && sy + 4 < height)
                {
                    int wideNow = source.Width;
                    spriteBatch.Draw(inside, column, new Rectangle(sx, sy, wideNow, 1), Color.Lerp(edge, body, share), 0.0f, Vector2.Zero, scale, SpriteEffects.None, 0.0f);
                    spriteBatch.Draw(inside, column + new Vector2(0.0f, PrintScale * zoom), new Rectangle(sx, sy + 1, wideNow, 3), deep * 0.4f, 0.0f, Vector2.Zero, scale, SpriteEffects.None, 0.0f);
                }
            }

            spriteBatch.Draw(bottle, at, null, Color.White, 0.0f, Vector2.Zero, scale, SpriteEffects.None, 0.0f);
        }
    }
}
