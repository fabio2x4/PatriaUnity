using System;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;

namespace PMGuanabo2x4
{
    /// <summary>Sand and spray blown through a storm: hard specks at three depths, gusting with one wind. Inks only, no soft edge.</summary>
    public class StormDust
    {
        /// <summary>Behind the nearest land, in front of the world, and over the foreground.</summary>
        public const int Far = 0;
        public const int Near = 1;
        public const int Front = 2;

        private struct Mote
        {
            public Vector2 At;
            public float Pace;
            public float Lift;
            public float Flutter;
            public float Phase;
            public float Angle;
            public float Spin;
            public Point Size;
            public bool Pale;
        }

        private readonly Mote[][] layers;

        /// <summary>How much of the camera's move each depth takes: far drifts behind, front rushes past.</summary>
        private static readonly float[] Parallax = { 0.45f, 1.0f, 1.4f };

        /// <summary>How much of the wind each depth feels, which is what sells the distance.</summary>
        private static readonly float[] Carry = { 0.45f, 1.0f, 1.6f };

        /// <summary>Pixels a second the near specks run at in a lull. The rain rakes the same way, downwind to the right.</summary>
        private const float BaseWind = 240.0f;

        private const int Margin = 40;

        private float time;
        private float flutterTime;
        private float fadeTarget = 1.0f;
        private float fadeRate;
        private float lastCameraX = float.NaN;
        private float lastCameraY;

        private static readonly Color Key = new Color(20, 17, 14);
        private static readonly Color Paper = new Color(239, 231, 214);
        private static readonly Color Turquesa = new Color(22, 112, 106);

        public StormDust(float amount, Rectangle view)
        {
            amount = MathHelper.Clamp(amount, 0.0f, 1.0f);

            layers = new Mote[3][];
            layers[Far] = Scatter((int)(150 * amount), view, Far);
            layers[Near] = Scatter((int)(130 * amount), view, Near);
            layers[Front] = Scatter((int)(16 * amount), view, Front);
        }

        /// <summary>How much of the dust is blowing, 0 to 1: a share of the specks, so it thins and thickens rather than going pale.</summary>
        public float Strength { get; private set; } = 1.0f;

        /// <summary>0 is the storm; 1 is still air, where the specks hang and drift as motes in the light, in papel.</summary>
        public float Calm { get; set; }

        /// <summary>The least share shown whatever the strength, for motes a stretch of the chapter asks for.</summary>
        public float Floor { get; set; }

        private float Shown { get { return Math.Max(Strength, Floor); } }

        /// <summary>Thins or thickens to the given strength over the given seconds; zero seconds is at once.</summary>
        public void FadeTo(float strength, float seconds)
        {
            fadeTarget = MathHelper.Clamp(strength, 0.0f, 1.0f);
            fadeRate = seconds > 0.0f ? Math.Abs(fadeTarget - Strength) / seconds : float.MaxValue;
            if (seconds <= 0.0f)
            {
                Strength = fadeTarget;
            }
        }

        /// <summary>The wind right now, as a share of the base: two slow swells and a quick shiver, never quite still.</summary>
        public float Gust
        {
            get
            {
                float swell = (float)(Math.Sin(time * 0.55) + (0.6 * Math.Sin((time * 1.7) + 1.3)) + (0.25 * Math.Sin((time * 5.1) + 0.4)));
                return MathHelper.Clamp(1.0f + (0.45f * swell), 0.25f, 2.2f);
            }
        }

        private static Mote[] Scatter(int count, Rectangle view, int depth)
        {
            Mote[] motes = new Mote[count];

            for (int i = 0; i < count; i++)
            {
                motes[i] = Spawn(view, depth, anywhere: true);
            }

            return motes;
        }

        private static Mote Spawn(Rectangle view, int depth, bool anywhere)
        {
            Random rnd = Game2x4.rnd;
            Mote m = new Mote();

            float x = anywhere ? rnd.Next(-Margin, view.Width + Margin) : -Margin + rnd.Next(Margin / 2);
            m.At = new Vector2(x, rnd.Next(-Margin, view.Height + Margin));
            m.Pace = 0.7f + ((float)rnd.NextDouble() * 0.6f);
            m.Lift = -40.0f + ((float)rnd.NextDouble() * 90.0f);
            m.Flutter = 15.0f + ((float)rnd.NextDouble() * 45.0f);
            m.Phase = (float)rnd.NextDouble() * MathHelper.TwoPi;
            m.Angle = (float)rnd.NextDouble() * MathHelper.TwoPi;

            switch (depth)
            {
                case Far:
                    m.Size = new Point(1, 1);
                    break;

                case Near:
                    m.Size = new Point(2 + rnd.Next(2), 1 + rnd.Next(2));
                    m.Pale = rnd.Next(10) < 3;
                    m.Angle = ((float)rnd.NextDouble() - 0.5f) * 0.5f;
                    break;

                default:
                    m.Size = new Point(4 + rnd.Next(4), 2 + rnd.Next(2));
                    m.Spin = ((float)rnd.NextDouble() - 0.5f) * 10.0f;
                    break;
            }

            return m;
        }

        public void Update(float seconds, Rectangle view, float cameraX, float cameraY)
        {
            time += seconds;

            if (Strength != fadeTarget)
            {
                float step = fadeRate * seconds;
                Strength = Math.Abs(fadeTarget - Strength) <= step ? fadeTarget : Strength + (Math.Sign(fadeTarget - Strength) * step);
            }

            float movedX = float.IsNaN(lastCameraX) ? 0.0f : cameraX - lastCameraX;
            float movedY = float.IsNaN(lastCameraX) ? 0.0f : cameraY - lastCameraY;
            lastCameraX = cameraX;
            lastCameraY = cameraY;

            float wind = BaseWind * Gust * MathHelper.Lerp(1.0f, 0.05f, Calm);
            float rise = MathHelper.Lerp(1.0f, 0.25f, Calm);
            flutterTime += seconds * MathHelper.Lerp(3.0f, 0.7f, Calm);

            for (int depth = 0; depth < layers.Length; depth++)
            {
                Mote[] motes = layers[depth];

                for (int i = 0; i < motes.Length; i++)
                {
                    Mote m = motes[i];

                    float flutter = (float)Math.Sin(flutterTime + m.Phase) * m.Flutter;
                    m.At.X += (wind * Carry[depth] * m.Pace * seconds) - (movedX * Parallax[depth]);
                    m.At.Y += ((m.Lift + flutter) * rise * Carry[depth] * seconds) - (movedY * Parallax[depth]);
                    m.Angle += m.Spin * seconds * Gust;

                    //--- Blown off one side, a new one comes in on the windward side; a camera running against the wind wraps it back.
                    if (m.At.X > view.Width + Margin)
                    {
                        m = Spawn(view, depth, anywhere: false);
                    }
                    else if (m.At.X < -Margin * 2)
                    {
                        m.At.X += view.Width + (Margin * 3);
                    }

                    if (m.At.Y > view.Height + Margin)
                    {
                        m.At.Y -= view.Height + (Margin * 2);
                    }
                    else if (m.At.Y < -Margin)
                    {
                        m.At.Y += view.Height + (Margin * 2);
                    }

                    motes[i] = m;
                }
            }
        }

        /// <summary>One depth, in screen space. A near speck inside a shaft of the light plate prints in papel: dust caught in the light.</summary>
        public void Draw(SpriteBatch spriteBatch, Texture2D flat, int depth, LightPlate light)
        {
            Mote[] motes = layers[depth];

            //--- They were scattered at random, so the first share of them is an even thinning of the whole.
            int count = (int)Math.Round(motes.Length * Shown * (depth == Front ? 1.0f - (0.7f * Calm) : 1.0f));

            for (int i = 0; i < count; i++)
            {
                Mote m = motes[i];
                Color ink = Color.Lerp(depth == Far ? Turquesa : m.Pale ? Paper : Key, Paper, Calm);
                Vector2 size = new Vector2(m.Size.X, m.Size.Y);

                //--- A near speck is drawn out along the wind as it gusts, so it reads as blown rather than hanging.
                if (depth == Near)
                {
                    size.X *= MathHelper.Lerp(0.6f + (0.6f * Gust), 1.0f, Calm);
                }

                if (depth == Near && light != null && light.Lights(m.At))
                {
                    ink = Paper;
                }

                //--- Far specks stay upright: at a pixel a turn only blurs them.
                float angle = depth == Far ? 0.0f : m.Angle;

                spriteBatch.Draw(flat, new Vector2((float)Math.Round(m.At.X), (float)Math.Round(m.At.Y)), null, ink, angle,
                    new Vector2(0.5f, 0.5f), size, SpriteEffects.None, 0.0f);
            }
        }
    }
}
