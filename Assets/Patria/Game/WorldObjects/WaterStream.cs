using System;
using System.Collections.Generic;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;

namespace PMGuanabo2x4
{
    /// <summary>Water in the air: a parcel let go every frame, each falling on its own, so a jet bends, thins and breaks into drops.</summary>
    public sealed class WaterStream
    {
        public struct Parcel
        {
            public Vector2 At;
            public Vector2 Velocity;
            public float Volume;
            public float Rate;
            public float Age;
            public float Breaks;
            public float Along;
            public int Run;
            public int Index;
            public bool Drop;
            public bool Dead;
            public float Seed;
            public float Girth;
        }

        private readonly List<Parcel> parcels = new List<Parcel>();
        private readonly Random random;
        private float along;
        private float saved;
        private int run;
        private int index;
        private bool flowing;

        public WaterStream(int seed = 0)
        {
            random = new Random(seed != 0 ? seed : Environment.TickCount);
        }

        /// <summary>How thick the jet is for its rate: a column falling free is thick, a sheet over a lip seen edge on is thin.</summary>
        public float Thickness { get; set; } = 26.0f;

        /// <summary>The trough it pours from, which its own young water cannot land back in.</summary>
        public object Source { get; set; }

        /// <summary>The trough it last fell into, whose water and near wall it is drawn between.</summary>
        public object Into { get; set; }

        /// <summary>Rate under which it no longer runs as a jet but drips.</summary>
        private const float Trickle = 22.0f;

        /// <summary>Water a drip holds before it lets go.</summary>
        private const float DripVolume = 3.5f;

        private const float Gravity = 1500.0f;

        public int Count { get { return parcels.Count; } }

        /// <summary>Lets go of this frame's water at a mouth. A rate of zero ends the jet, so the next one starts fresh.</summary>
        public void Emit(Vector2 at, Vector2 velocity, float rate, float elapsed, bool loose)
        {
            if (rate <= 0.0f)
            {
                flowing = false;
                return;
            }

            if (rate < Trickle || loose)
            {
                saved += rate * elapsed;
                flowing = false;

                if (saved >= DripVolume)
                {
                    Add(at, velocity, saved, rate, true);
                    saved = 0.0f;
                }

                return;
            }

            if (!flowing)
            {
                run++;
                flowing = true;
            }

            Add(at, velocity, (rate * elapsed) + saved, rate, false);
            saved = 0.0f;
            along += Math.Max(2.5f, velocity.Length() * elapsed * 0.55f);
        }

        private void Add(Vector2 at, Vector2 velocity, float amount, float rate, bool drop)
        {
            parcels.Add(new Parcel
            {
                At = at,
                Velocity = velocity,
                Volume = amount,
                Rate = rate,
                Breaks = MathHelper.Clamp(0.2f + (rate / 420.0f), 0.2f, 1.4f) * (0.85f + ((float)random.NextDouble() * 0.3f)),
                Along = along,
                Run = run,
                Index = index++,
                Drop = drop,
                Seed = (float)random.NextDouble(),
                Girth = Thickness,
            });
        }

        public delegate bool HitTest(WaterStream stream, ref Parcel parcel, Vector2 from);

        /// <summary>Moves every parcel and asks the world what it struck; a parcel that struck something is gone.</summary>
        public void Update(float elapsed, HitTest hits)
        {
            for (int i = 0; i < parcels.Count; i++)
            {
                Parcel p = parcels[i];
                Vector2 from = p.At;
                p.Age += elapsed;

                if (!p.Drop && p.Age > p.Breaks)
                {
                    //--- The jet pinches into drops, each going a little its own way.
                    p.Drop = true;
                    Vector2 across = p.Velocity.LengthSquared() > 1.0f ? Vector2.Normalize(new Vector2(-p.Velocity.Y, p.Velocity.X)) : Vector2.UnitX;
                    p.Velocity += across * (((float)random.NextDouble() - 0.5f) * 70.0f);
                }

                p.Velocity.Y += Gravity * elapsed;
                p.Velocity *= 1.0f - (0.08f * elapsed);
                p.At += p.Velocity * elapsed;

                if (p.Age > 4.0f || hits(this, ref p, from))
                {
                    p.Dead = true;
                }

                parcels[i] = p;
            }

            parcels.RemoveAll(p => p.Dead);
        }

        /// <summary>How wide the jet is at a parcel: a rate spread over its speed, narrowing as it falls.</summary>
        private static float Width(Parcel p)
        {
            float speed = Math.Max(60.0f, p.Velocity.Length());
            float w = p.Girth * (float)Math.Sqrt(p.Rate / speed);
            float pinch = p.Age / Math.Max(0.05f, p.Breaks);

            //--- Beads swelling along it just before it parts.
            w *= 1.0f + (0.3f * pinch * pinch * (float)Math.Sin((p.Index * 1.9f) + (p.Seed * 6.0f)));
            return MathHelper.Clamp(w, 1.5f, 40.0f);
        }

        private static readonly Color Body = new Color(78, 138, 134);
        private static readonly Color Edge = new Color(12, 60, 58);
        private static readonly Color Papel = new Color(239, 231, 214);

        /// <summary>The jet, a segment between each two parcels let go one after the other, and the drops it has broken into.</summary>
        public void Draw(SpriteBatch spriteBatch, Texture2D bar, Texture2D streaks, Texture2D dot, float depth)
        {
            int anchor = -1;

            for (int i = 0; i < parcels.Count; i++)
            {
                Parcel a = parcels[i];

                if (a.Drop)
                {
                    DrawDrop(spriteBatch, dot, a, depth);
                    anchor = -1;
                    continue;
                }

                bool joined = anchor >= 0 && parcels[anchor].Run == a.Run && a.Index == parcels[i - 1].Index + 1 && !parcels[i - 1].Drop;

                if (!joined)
                {
                    anchor = i;
                    continue;
                }

                //--- Parcels let go close together (a slow lip) are drawn as one piece, so a wide jet is not a saw of short boxes.
                bool last = i + 1 >= parcels.Count || parcels[i + 1].Drop || parcels[i + 1].Run != a.Run;
                float apart = Vector2.Distance(parcels[anchor].At, a.At);

                if (!last && apart < Math.Max(3.0f, Width(a) * 0.6f))
                {
                    continue;
                }

                Segment(spriteBatch, bar, streaks, a, parcels[anchor], depth);
                anchor = i;
            }
        }

        /// <summary>Where a parcel is drawn: a little to one side or the other, so the jet's skin moves as water does.</summary>
        private static Vector2 Drawn(Parcel p)
        {
            if (p.Velocity.LengthSquared() < 1.0f)
            {
                return p.At;
            }

            Vector2 across = Vector2.Normalize(new Vector2(-p.Velocity.Y, p.Velocity.X));
            return p.At + (across * ((float)Math.Sin((p.Index * 0.55f) + (p.Seed * 2.0f)) * Width(p) * 0.08f * Math.Min(1.0f, p.Age * 3.0f)));
        }

        /// <summary>One piece of the jet between two parcels: skin, body, core, streaks riding the water, the lit edge; whiter as it takes in air.</summary>
        private static void Segment(SpriteBatch spriteBatch, Texture2D bar, Texture2D streaks, Parcel up, Parcel down, float depth)
        {
            Vector2 from = Drawn(up);
            Vector2 d = Drawn(down) - from;
            float length = d.Length();

            if (length < 0.25f || length > 90.0f)
            {
                return;
            }

            float w = (Width(up) + Width(down)) * 0.5f;
            float turn = (float)Math.Atan2(d.Y, d.X) - MathHelper.PiOver2;
            Vector2 n = new Vector2(-d.Y, d.X) / length;

            //--- The lit side is the one toward the upper left.
            if (n.X + n.Y > 0.0f)
            {
                n = -n;
            }

            float join = length + 0.8f;
            float fade = MathHelper.Clamp(1.2f - (down.Age / Math.Max(0.05f, down.Breaks)), 0.55f, 1.0f);
            float speed = (up.Velocity.Length() + down.Velocity.Length()) * 0.5f;
            float air = MathHelper.Clamp((speed - 450.0f) / 1300.0f, 0.0f, 1.0f);
            float bead = 0.75f + (0.25f * (float)Math.Sin((up.Index * 0.9f) + (up.Seed * 6.0f)));

            if (air > 0.0f)
            {
                Band(spriteBatch, bar, from, turn, w * (1.3f + (air * 0.5f)), join, Papel * (0.2f * air * fade), depth + 0.000001f);
            }

            Band(spriteBatch, bar, from, turn, w + 1.4f, join, Edge * (0.4f * fade * (1.0f - (air * 0.5f))), depth);
            Band(spriteBatch, bar, from, turn, w, join, Body * (0.55f * fade), depth - 0.0000005f);
            Band(spriteBatch, bar, from - (n * w * 0.1f), turn, w * 0.5f, join, Papel * ((0.18f + (0.3f * air)) * fade * bead), depth - 0.000001f);

            if (streaks != null)
            {
                Streak(spriteBatch, streaks, up, down, from, turn, w * 0.92f, join, 0, 1.0f, Papel * ((0.75f + (0.2f * air)) * fade * bead), depth - 0.0000015f);
                Streak(spriteBatch, streaks, up, down, from, turn, w * 0.66f, join, 61, 0.73f, Papel * (0.45f * fade), depth - 0.000002f);
            }

            Band(spriteBatch, bar, from + (n * w * 0.34f), turn, Math.Max(1.2f, w * 0.15f), join, Papel * (0.85f * fade), depth - 0.0000025f);
            Band(spriteBatch, bar, from - (n * w * 0.42f), turn, Math.Max(1.0f, w * 0.1f), join, Edge * (0.45f * fade * (1.0f - (air * 0.6f))), depth - 0.0000025f);
        }

        /// <summary>A soft band along a segment, its middle at the point given.</summary>
        private static void Band(SpriteBatch spriteBatch, Texture2D bar, Vector2 at, float turn, float width, float length, Color ink, float depth)
        {
            spriteBatch.Draw(bar, at, null, ink, turn, new Vector2(bar.Width * 0.5f, 0.0f), new Vector2(width / bar.Width, length / bar.Height), SpriteEffects.None, depth);
        }

        /// <summary>The streaks, stretched along the jet from where each piece of water was let go, so they ride the water and lengthen as it falls.</summary>
        private static void Streak(SpriteBatch spriteBatch, Texture2D streaks, Parcel up, Parcel down, Vector2 from, float turn, float width, float length, int column, float rate, Color ink, float depth)
        {
            int tall = streaks.Height;
            float v0 = -up.Along * rate;
            float v1 = -down.Along * rate;
            float span = v1 - v0;

            if (span <= 0.01f)
            {
                return;
            }

            float start = ((v0 % tall) + tall) % tall;
            int across = Math.Min(28, streaks.Width - column);
            float first = Math.Min(span, tall - start);

            Piece(spriteBatch, streaks, from, turn, width, length * (first / span), new Rectangle(column, (int)start, across, Math.Max(1, (int)Math.Ceiling(first))), ink, depth);

            if (first < span)
            {
                Vector2 dir = new Vector2((float)-Math.Sin(turn), (float)Math.Cos(turn));
                Piece(spriteBatch, streaks, from + (dir * length * (first / span)), turn, width, length * ((span - first) / span),
                    new Rectangle(column, 0, across, Math.Max(1, (int)Math.Ceiling(span - first))), ink, depth);
            }
        }

        private static void Piece(SpriteBatch spriteBatch, Texture2D streaks, Vector2 at, float turn, float width, float length, Rectangle source, Color ink, float depth)
        {
            spriteBatch.Draw(streaks, at, source, ink, turn, new Vector2(source.Width * 0.5f, 0.0f), new Vector2(width / source.Width, length / source.Height), SpriteEffects.None, depth);
        }

        /// <summary>A drop, drawn a little along its own fall so it reads as moving.</summary>
        private static void DrawDrop(SpriteBatch spriteBatch, Texture2D dot, Parcel p, float depth)
        {
            float size = MathHelper.Clamp((float)Math.Sqrt(p.Volume) * 1.25f, 2.0f, 8.0f);
            float speed = p.Velocity.Length();
            float stretch = Math.Min(3.2f, 1.0f + (speed / 450.0f));
            float turn = (float)Math.Atan2(p.Velocity.Y, p.Velocity.X) - MathHelper.PiOver2;
            Vector2 middle = new Vector2(dot.Width * 0.5f);

            spriteBatch.Draw(dot, p.At, null, Edge * 0.55f, turn, middle, new Vector2((size + 1.4f) / dot.Width, ((size * stretch) + 1.4f) / dot.Height), SpriteEffects.None, depth);
            spriteBatch.Draw(dot, p.At, null, Body * 0.8f, turn, middle, new Vector2(size / dot.Width, size * stretch / dot.Height), SpriteEffects.None, depth - 0.0000005f);
            spriteBatch.Draw(dot, p.At - new Vector2(size * 0.18f), null, Papel * 0.85f, turn, middle, new Vector2(size * 0.45f / dot.Width, size * stretch * 0.5f / dot.Height), SpriteEffects.None, depth - 0.000001f);
        }
    }
}
