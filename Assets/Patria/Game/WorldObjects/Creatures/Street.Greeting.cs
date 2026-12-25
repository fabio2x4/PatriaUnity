using System;
using System.Collections.Generic;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;

namespace PMGuanabo2x4.Creatures
{
    /// <summary>How Havana greeted him, from the 1899 accounts (2026-12-04): the band playing, the hands held out to his, the man reciting
    /// verses on a chair, and the flowers thrown from the balconies.</summary>
    public sealed partial class Street
    {
        /// <summary>Flowers in the air, thrown from a balcony: where they are, how they go, and where they come down.</summary>
        private sealed class Thrown
        {
            public Texture2D Picture;
            public Vector2 At, Speed;
            public float Angle, Spin, Land, Lying;
            public string Signal;
            public bool Down;
        }

        private readonly List<Thrown> thrown = new List<Thrown>();

        //--- How fast a bouquet falls, px/s²; how long one lies on the stones after; the band's beat, a quick march.
        private const float Fall = 900.0f;
        private const float LiesFor = 5.0f;
        private const float March = 1.9f;

        /// <summary>Its arms, head and mouth for one of the greetings, true when it is one; the other poses are Pose's.</summary>
        private bool Greets(Person p, ref float upper, ref float fore, ref float farUpper, ref float farFore, ref float head, ref float lean, ref float hz, ref bool shout)
        {
            float dx = Math.Abs(hx - p.X);
            bool near = dx < Sees;
            if (p.Instrument != null)
            {
                //--- In time with the rest of the band, all on the street's clock; harder and with the body in it while he is by.
                float beat = time * March * MathHelper.TwoPi;
                float hard = near ? 1.0f : 0.55f;
                switch (p.PlayKind)
                {
                    case "drum":
                        upper = -0.55f + (0.3f * hard * Math.Max(0.0f, (float)Math.Sin(beat)));
                        fore = -1.1f - (0.55f * hard * Math.Max(0.0f, (float)Math.Sin(beat)));
                        farUpper = -0.5f + (0.3f * hard * Math.Max(0.0f, (float)Math.Sin(beat + MathHelper.Pi)));
                        farFore = -1.1f - (0.55f * hard * Math.Max(0.0f, (float)Math.Sin(beat + MathHelper.Pi)));
                        break;
                    case "guiro":
                        upper = -0.55f + (0.16f * hard * (float)Math.Sin(beat * 2.0f));
                        fore = -1.05f + (0.22f * hard * (float)Math.Sin(beat * 2.0f));
                        farUpper = -0.75f;
                        farFore = -1.2f;
                        break;
                    default:
                        //--- A horn at the lips, both hands on it, the bell lifted on the strong beats.
                        upper = -1.05f - (0.05f * hard * (float)Math.Sin(beat * 0.5f));
                        fore = -1.8f;
                        farUpper = -0.95f;
                        farFore = -1.75f;
                        break;
                }
                head = p.PlayKind == "horn" ? -0.06f - (0.04f * hard * (float)Math.Sin(beat * 0.5f)) : 0.05f * (float)Math.Sin(beat);
                lean = 0.02f * hard * (float)Math.Sin(beat * 0.5f);
                hz = 6.0f;
                return true;
            }

            if (p.Offers && dx < 240.0f)
            {
                //--- A hand out to his as he comes along the kerb; shaken when he is level with it.
                upper = -1.3f;
                fore = -0.18f + (dx < 70.0f ? 0.16f * (float)Math.Sin(time * 14.0f + p.Slot) : 0.0f);
                farUpper = -0.2f;
                farFore = -0.6f;
                head = -0.04f;
                lean = 0.08f;
                hz = 4.0f;
                shout = (p.Beat * 1.2f + p.Slot) % 2.0f < 0.7f;
                return true;
            }

            if (p.Raise > 0.0f)
            {
                //--- Reciting: one arm sweeping up and out as the verse goes, the other at the breast; to him, both arms open.
                float verse = (time * 0.9f) + p.Slot;
                upper = near ? -1.85f : -1.55f - (0.55f * (float)Math.Sin(verse));
                fore = near ? -0.25f : -0.35f - (0.25f * (float)Math.Sin(verse * 1.7f));
                farUpper = near ? -1.7f : -0.45f;
                farFore = near ? -0.3f : -1.65f;
                head = -0.1f;
                lean = -0.03f;
                hz = 2.2f;
                shout = Math.Sin(time * 2.3f + p.Slot) > -0.2 && (time + p.Slot) % 5.0f < 4.0f;
                return true;
            }

            if (p.Sits > 0.0f && dx < 320.0f)
            {
                //--- Sitting, a veteran lifts his hat to his general and calls out to him.
                upper = -2.3f;
                fore = -0.5f + (0.35f * (float)Math.Sin(p.Beat * 6.0f));
                head = -0.08f;
                hz = 3.0f;
                shout = (p.Beat * 1.3f + p.Slot) % 2.0f < 0.6f;
                return true;
            }

            if (p.Throwing > 0.0f)
            {
                //--- The arm back over the head and over at him.
                float k = 1.0f - MathHelper.Clamp(p.Throwing / 0.45f, 0.0f, 1.0f);
                upper = MathHelper.Lerp(-2.7f, -1.1f, k);
                fore = -0.3f;
                head = -0.08f;
                lean = 0.06f * k;
                hz = 8.0f;
                shout = true;
                return true;
            }
            return false;
        }

        /// <summary>One on a balcony with flowers: thrown at him as he passes under, again now and then; the one with ThrowsAt throws once, to land there.</summary>
        private void Throw(Person p, float dx, float elapsed)
        {
            p.Throwing = Math.Max(0.0f, p.Throwing - elapsed);
            p.ThrowWait -= elapsed;
            if (p.ThrowsAt > 0.0f)
            {
                if (p.Thrown || Math.Abs(hx - p.ThrowsAt) > 260.0f)
                {
                    return;
                }
                p.Thrown = true;
                Toss(p, p.ThrowsAt, p.ThrowSignal);
                return;
            }
            if (Math.Abs(dx) < 300.0f && p.ThrowWait <= 0.0f)
            {
                p.ThrowWait = Range(4.0f, 9.0f);
                Toss(p, hx + (heading * Range(30.0f, 160.0f)), null);
            }
        }

        /// <summary>Flowers from its hand to land at x on his line, a little up first and over.</summary>
        private void Toss(Person p, float x, string signal)
        {
            p.Throwing = 0.45f;
            p.Facing = x > p.X ? 1 : -1;
            Vector2 from = new Vector2(p.X + (p.Facing * 20.0f * p.S / 0.5f), Ground(p.X) - p.Back - p.Raise - (150.0f * p.S / 0.5f));
            float land = level.TerrainBelow(x, from.Y + 40.0f);
            land = land < float.MaxValue ? land : Root.Y;
            float up = -220.0f;
            float drop = land - from.Y;
            float t = (-up + (float)Math.Sqrt((up * up) + (2.0f * Fall * Math.Max(0.0f, drop)))) / Fall;
            thrown.Add(new Thrown { Picture = p.ThrowPicture, At = from, Speed = new Vector2((x - from.X) / Math.Max(0.3f, t), up), Spin = Range(-6.0f, 6.0f), Land = land, Signal = signal });
            Trace("throws flowers to " + (int)x + (signal != null ? ", " + signal : string.Empty));
        }

        /// <summary>The flowers in the air coming down; on the stones they lie a while and fade, or, the one he may take, give way to it.</summary>
        private void Fly(float elapsed)
        {
            for (int i = thrown.Count - 1; i >= 0; i--)
            {
                Thrown b = thrown[i];
                if (b.Down)
                {
                    b.Lying += elapsed;
                    if (b.Lying > LiesFor || (b.Signal != null && b.Lying > 0.05f))
                    {
                        thrown.RemoveAt(i);
                    }
                    continue;
                }
                b.Speed.Y += Fall * elapsed;
                b.At += b.Speed * elapsed;
                b.Angle += b.Spin * elapsed;
                if (b.At.Y >= b.Land - 4.0f && b.Speed.Y > 0.0f)
                {
                    b.At.Y = b.Land - 4.0f;
                    b.Down = true;
                    b.Angle = MathHelper.PiOver2 * Math.Sign(b.Spin) * 0.9f;
                    if (b.Signal != null)
                    {
                        level.Events.Publish(b.Signal);
                    }
                }
            }
        }

        private void DrawThrown(SpriteBatch batch)
        {
            int n = 0;
            foreach (Thrown b in thrown)
            {
                float fade = b.Down ? MathHelper.Clamp((LiesFor - b.Lying) / 1.0f, 0.0f, 1.0f) : 1.0f;
                batch.Draw(b.Picture, b.At, null, Color.White * fade, b.Angle, new Vector2(b.Picture.Width * 0.5f, b.Picture.Height * 0.5f), Scale, SpriteEffects.None, Depths.Link(0.451f, n++));
            }
        }
    }
}
