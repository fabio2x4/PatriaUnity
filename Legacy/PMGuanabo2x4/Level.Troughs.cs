using System;
using System.Collections.Generic;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Models;

namespace PMGuanabo2x4
{
    /// <summary>Water that runs between things: the springs, the troughs' streams, what they strike, the splashes and the puddles they leave.</summary>
    public partial class Level
    {
        private sealed class Spring
        {
            public SpringObjectModel Model;
            public WaterStream Stream;
            public bool Running;
            public float Clock;
        }

        private struct Spray
        {
            public Vector2 At;
            public Vector2 Velocity;
            public float Age;
            public float Life;
            public float Size;
            public float Floor;
            public bool Mist;
        }

        private sealed class Puddle
        {
            public float X;
            public float Y;
            public float Volume;
            public float Fed;
        }

        private struct Ring
        {
            public Vector2 At;
            public float Age;
            public float Life;
            public float Size;
        }

        private readonly List<TroughObject> troughs = new List<TroughObject>();
        private readonly List<Spring> springs = new List<Spring>();
        private readonly List<Spray> spray = new List<Spray>();
        private readonly List<Puddle> puddles = new List<Puddle>();
        private readonly List<Ring> rings = new List<Ring>();
        private readonly Random splashes = new Random(1895);
        private Texture2D ringTexture;
        private float streamTick;

        private const int MostSpray = 600;

        private void AddSpring(SpringObjectModel model)
        {
            Spring spring = new Spring { Model = model, Stream = new WaterStream(model.Position.X) { Thickness = model.Thickness > 0.0f ? model.Thickness : 26.0f }, Running = string.IsNullOrWhiteSpace(model.RunsOn) || Events.HasFired(model.RunsOn) };

            if (!string.IsNullOrWhiteSpace(model.RunsOn))
            {
                Events.Subscribe(model.RunsOn, () => spring.Running = true);
            }

            if (!string.IsNullOrWhiteSpace(model.StopsOn))
            {
                Events.Subscribe(model.StopsOn, () => spring.Running = false);
            }

            springs.Add(spring);
        }

        private void ClearTroughs()
        {
            troughs.Clear();
            springs.Clear();
            spray.Clear();
            puddles.Clear();
            rings.Clear();
        }

        /// <summary>After the world objects: the springs let go, every stream moves and strikes, the splashes fall, the puddles soak away.</summary>
        private void UpdateTroughs(float elapsed)
        {
            if (elapsed <= 0.0f || (troughs.Count == 0 && springs.Count == 0))
            {
                return;
            }

            for (int i = 0; i < springs.Count; i++)
            {
                Spring spring = springs[i];
                Vector2 at = new Vector2(spring.Model.Position.X, spring.Model.Position.Y);

                //--- Never quite steady: the jet sways a little and its flow beats, as water from a lip does.
                spring.Clock += elapsed;
                float t = spring.Clock;
                Vector2 sway = new Vector2((9.0f * (float)Math.Sin(t * 0.83f)) + (4.0f * (float)Math.Sin(t * 2.9f)), 0.0f);
                float beat = 1.0f + (0.1f * (float)Math.Sin(t * 5.3f)) + (0.06f * (float)Math.Sin(t * 13.1f));
                spring.Stream.Emit(at, spring.Model.Velocity + sway, spring.Running ? spring.Model.Flow * beat : 0.0f, elapsed, false);
                spring.Stream.Update(elapsed, StreamHits);
            }

            for (int i = 0; i < troughs.Count; i++)
            {
                troughs[i].WestStream.Update(elapsed, StreamHits);
                troughs[i].EastStream.Update(elapsed, StreamHits);
                troughs[i].SpillStream.Update(elapsed, StreamHits);
            }

            UpdateSpray(elapsed);

            if (Game2x4.Trace != null && (streamTick += elapsed) >= 1.0f)
            {
                streamTick = 0.0f;

                for (int i = 0; i < troughs.Count; i++)
                {
                    Game2x4.Trace.WriteLine("    " + (troughs[i].Id ?? "trough") + " at " + troughs[i].Degrees.ToString("0.0") + " degrees, " + (int)troughs[i].Water + " water, pouring "
                        + troughs[i].WestStream.Count + " west, " + troughs[i].EastStream.Count + " east, turned by " + (int)troughs[i].Balance.X + " own and " + (int)troughs[i].Balance.Y + " riders");
                }

                for (int i = 0; i < puddles.Count; i++)
                {
                    Game2x4.Trace.WriteLine("    puddle at " + (int)puddles[i].X + ", " + (int)puddles[i].Volume + " water");
                }
            }
        }

        /// <summary>What a parcel of water in the air has struck this frame, and what that does: into a trough, off him, into a pool, onto the ground.</summary>
        private bool StreamHits(WaterStream stream, ref WaterStream.Parcel p, Vector2 from)
        {
            float speed = p.Velocity.Length();

            for (int i = 0; i < troughs.Count; i++)
            {
                TroughObject trough = troughs[i];

                if (ReferenceEquals(trough, stream.Source) && p.Age < 0.3f)
                {
                    continue;
                }

                if (trough.Catches(from, p.At))
                {
                    stream.Into = trough;
                    trough.Take(p.Volume, p.At, p.Velocity);
                    float surface = trough.SurfaceAt(p.At);
                    Splash(new Vector2(p.At.X, surface), p.Velocity, p.Volume * 0.8f, surface + 2.0f);
                    return true;
                }

                if (trough.Strikes(p.At))
                {
                    Splash(from, p.Velocity, p.Volume, float.MaxValue);
                    return true;
                }
            }

            if (Player != null && !Player.IsDead() && Player.CollisionRectangle.Contains((int)p.At.X, (int)p.At.Y))
            {
                Splash(from, p.Velocity, p.Volume, Player.CollisionRectangle.Bottom);
                return true;
            }

            for (int i = 0; i < StillObjects.Count; i++)
            {
                if (StillObjects[i] is PushableObject crate && !crate.Broken && !crate.Hidden && crate.CollisionRectangle.Contains((int)p.At.X, (int)p.At.Y))
                {
                    Splash(from, p.Velocity, p.Volume, float.MaxValue);
                    return true;
                }
            }

            for (int i = 0; i < waters.Count; i++)
            {
                WaterObject water = waters[i];
                Rectangle pool = water.CollisionRectangle;

                if (!water.Hidden && p.At.X >= pool.Left && p.At.X < pool.Right && p.At.Y >= water.SurfaceAt(p.At.X) && from.Y < pool.Bottom)
                {
                    water.Disturb(p.At.X, 6.0f, Math.Min(2.0f, p.Volume * speed * 0.0006f));
                    water.Churn(p.At.X - 5.0f, p.At.X + 5.0f, 1.0f / 60.0f);
                    Splash(new Vector2(p.At.X, water.SurfaceAt(p.At.X)), p.Velocity, p.Volume * 0.5f, float.MaxValue);
                    return true;
                }
            }

            float ground = GroundBelow(p.At.X, from.Y - 2.0f);

            if (p.At.Y >= ground)
            {
                Splash(new Vector2(p.At.X, ground), p.Velocity, p.Volume, ground + 2.0f);
                Feed(p.At.X, ground, p.Volume);
                return true;
            }

            return p.At.Y > DeathY + 200.0f;
        }

        /// <summary>Water flung up where a stream strikes: drops thrown up and out, more the harder it hits, and now and then a breath of mist.</summary>
        private void Splash(Vector2 at, Vector2 velocity, float amount, float floor)
        {
            float speed = velocity.Length();
            float s = MathHelper.Clamp(speed / 700.0f, 0.25f, 1.5f);
            float count = MathHelper.Clamp(amount * 0.35f * s, 0.3f, 6.0f);
            int drops = (int)count + (splashes.NextDouble() < count - (int)count ? 1 : 0);

            for (int k = 0; k < drops && spray.Count < MostSpray; k++)
            {
                float side = (float)((splashes.NextDouble() * 2.0) - 1.0);
                spray.Add(new Spray
                {
                    At = at + new Vector2(side * 4.0f, -1.0f),
                    Velocity = new Vector2((velocity.X * 0.3f) + (side * 170.0f * s), -(float)(90.0 + (splashes.NextDouble() * 300.0)) * s),
                    Life = 0.5f + (float)(splashes.NextDouble() * 0.5),
                    Size = 1.2f + (float)(splashes.NextDouble() * 1.8),
                    Floor = floor == float.MaxValue ? GroundBelow(at.X, at.Y) : floor,
                });
            }

            if (splashes.NextDouble() < 0.06 * s && spray.Count < MostSpray)
            {
                spray.Add(new Spray
                {
                    At = at + new Vector2((float)((splashes.NextDouble() - 0.5) * 16.0), -4.0f),
                    Velocity = new Vector2((float)((splashes.NextDouble() - 0.5) * 40.0), -(float)(20.0 + (splashes.NextDouble() * 30.0))),
                    Life = 1.0f + (float)splashes.NextDouble(),
                    Size = 8.0f + (float)(splashes.NextDouble() * 8.0),
                    Mist = true,
                });
            }
        }

        /// <summary>A trough hitting its stop shakes a few drops off its end.</summary>
        public void WaterKnock(Vector2 at, float hit)
        {
            Splash(at, new Vector2(0.0f, hit), MathHelper.Clamp(hit * 0.03f, 1.0f, 12.0f), float.MaxValue);
        }

        /// <summary>Water landing on the ground pools there, the puddle spreading as it is fed and soaking away when it is not.</summary>
        private void Feed(float x, float y, float amount)
        {
            Puddle puddle = null;

            for (int i = 0; i < puddles.Count; i++)
            {
                if (Math.Abs(puddles[i].X - x) < 60.0f && Math.Abs(puddles[i].Y - y) < 12.0f)
                {
                    puddle = puddles[i];
                    break;
                }
            }

            if (puddle == null)
            {
                puddle = new Puddle { X = x, Y = y };
                puddles.Add(puddle);
            }

            //--- Its middle walks toward where it is fed.
            puddle.X += (x - puddle.X) * Math.Min(1.0f, amount / Math.Max(1.0f, puddle.Volume + amount));
            puddle.Volume = Math.Min(2600.0f, puddle.Volume + amount);
            puddle.Fed = 0.25f;

            if (splashes.NextDouble() < 0.35)
            {
                rings.Add(new Ring { At = new Vector2(x + (float)((splashes.NextDouble() - 0.5) * 6.0), y - 1.0f), Life = 0.6f + (float)(splashes.NextDouble() * 0.4), Size = 10.0f + (float)(splashes.NextDouble() * 14.0) });
            }
        }

        private void UpdateSpray(float elapsed)
        {
            for (int i = spray.Count - 1; i >= 0; i--)
            {
                Spray d = spray[i];
                d.Age += elapsed;

                if (d.Mist)
                {
                    d.Velocity *= (float)Math.Pow(0.5, elapsed);
                }
                else
                {
                    d.Velocity.Y += 1500.0f * elapsed;
                }

                d.At += d.Velocity * elapsed;

                if (d.Age >= d.Life || (!d.Mist && d.Velocity.Y > 0.0f && d.At.Y >= d.Floor))
                {
                    spray.RemoveAt(i);
                    continue;
                }

                spray[i] = d;
            }

            for (int i = puddles.Count - 1; i >= 0; i--)
            {
                Puddle puddle = puddles[i];
                puddle.Fed = Math.Max(0.0f, puddle.Fed - elapsed);
                puddle.Volume -= (6.0f + (puddle.Volume * 0.06f)) * elapsed;

                if (puddle.Volume <= 0.0f)
                {
                    puddles.RemoveAt(i);
                }
            }

            for (int i = rings.Count - 1; i >= 0; i--)
            {
                Ring ring = rings[i];
                ring.Age += elapsed;

                if (ring.Age >= ring.Life)
                {
                    rings.RemoveAt(i);
                    continue;
                }

                rings[i] = ring;
            }
        }

        private static readonly Color PuddleBody = new Color(40, 98, 94);
        private static readonly Color PuddleEdge = new Color(12, 52, 50);
        private static readonly Color SprayPapel = new Color(239, 231, 214);

        /// <summary>Inside the world batch: puddles on the ground, then every stream, then the spray over them.</summary>
        private void DrawTroughWater(SpriteBatch spriteBatch)
        {
            if (Game2x4.Water == null || (troughs.Count == 0 && springs.Count == 0))
            {
                return;
            }

            Texture2D bar = Game2x4.Water.Bar;
            Texture2D streaks = Game2x4.Water.Streaks;
            Texture2D dot = Game2x4.Water.Dot;
            ringTexture ??= MakeRing(GraphicsDevice);
            Vector2 middle = new Vector2(dot.Width * 0.5f);

            for (int i = 0; i < puddles.Count; i++)
            {
                Puddle puddle = puddles[i];
                float r = Math.Min(120.0f, 8.0f + ((float)Math.Sqrt(puddle.Volume) * 2.4f));
                float flat = Math.Max(3.0f, r * 0.14f);
                Vector2 at = new Vector2(puddle.X, puddle.Y - (flat * 0.45f));
                spriteBatch.Draw(dot, at, null, PuddleEdge * 0.4f, 0.0f, middle, new Vector2((r * 2.0f) + 3.0f, (flat * 2.0f) + 2.0f) / dot.Width, SpriteEffects.None, TroughObject.StandDepth + 0.00002f);
                spriteBatch.Draw(dot, at, null, PuddleBody * 0.55f, 0.0f, middle, new Vector2(r * 2.0f, flat * 2.0f) / dot.Width, SpriteEffects.None, TroughObject.StandDepth + 0.000015f);
                spriteBatch.Draw(dot, at - new Vector2(r * 0.18f, flat * 0.35f), null, SprayPapel * 0.35f, 0.0f, middle, new Vector2(r * 1.1f, flat * 0.5f) / dot.Width, SpriteEffects.None, TroughObject.StandDepth + 0.00001f);
            }

            for (int i = 0; i < rings.Count; i++)
            {
                Ring ring = rings[i];
                float t = ring.Age / ring.Life;
                float r = ring.Size * (0.3f + t);
                Vector2 half = new Vector2(ringTexture.Width * 0.5f);
                spriteBatch.Draw(ringTexture, ring.At, null, SprayPapel * (0.6f * (1.0f - t)), 0.0f, half, new Vector2(r * 2.0f, r * 0.3f) / ringTexture.Width, SpriteEffects.None, TroughObject.StandDepth + 0.000005f);
            }

            for (int i = 0; i < springs.Count; i++)
            {
                springs[i].Stream.Draw(spriteBatch, bar, streaks, dot, StreamDepthOf(springs[i].Stream, null));
            }

            for (int i = 0; i < troughs.Count; i++)
            {
                troughs[i].WestStream.Draw(spriteBatch, bar, streaks, dot, StreamDepthOf(troughs[i].WestStream, troughs[i]));
                troughs[i].EastStream.Draw(spriteBatch, bar, streaks, dot, StreamDepthOf(troughs[i].EastStream, troughs[i]));
                troughs[i].SpillStream.Draw(spriteBatch, bar, streaks, dot, StreamDepthOf(troughs[i].SpillStream, troughs[i]));
            }

            //--- In front of every trough, whichever one it is thrown from.
            float sprayDepth = TroughObject.SprayDepth - (troughs.Count > 0 ? troughs[troughs.Count - 1].Lift : 0.0f);

            for (int i = 0; i < spray.Count; i++)
            {
                Spray d = spray[i];
                float t = d.Age / d.Life;

                if (d.Mist)
                {
                    float r = d.Size * (1.0f + t);
                    spriteBatch.Draw(dot, d.At, null, SprayPapel * (0.22f * (1.0f - t)), 0.0f, middle, r * 2.0f / dot.Width, SpriteEffects.None, sprayDepth);
                    continue;
                }

                float stretch = Math.Min(3.0f, 1.0f + (d.Velocity.Length() / 400.0f));
                float turn = (float)Math.Atan2(d.Velocity.Y, d.Velocity.X) - MathHelper.PiOver2;
                float size = d.Size * 2.0f;
                spriteBatch.Draw(dot, d.At, null, PuddleEdge * (0.45f * (1.0f - (t * t))), turn, middle, new Vector2(size + 1.2f, (size * stretch) + 1.2f) / dot.Width, SpriteEffects.None, sprayDepth);
                spriteBatch.Draw(dot, d.At, null, SprayPapel * (0.95f * (1.0f - (t * t))), turn, middle, new Vector2(size, size * stretch) / dot.Width, SpriteEffects.None, sprayDepth - 0.000001f);
            }
        }

        /// <summary>A stream draws in the trough it falls into, else the one it pours from, else as the first trough's.</summary>
        private static float StreamDepthOf(WaterStream stream, TroughObject from)
        {
            TroughObject trough = stream.Into as TroughObject ?? from;
            return trough != null ? trough.StreamAt : TroughObject.StreamDepth;
        }

        /// <summary>A soft thin ring, for the rings a stream leaves on a puddle.</summary>
        private static Texture2D MakeRing(GraphicsDevice device)
        {
            const int size = 64;
            Color[] pixels = new Color[size * size];

            for (int y = 0; y < size; y++)
            {
                for (int x = 0; x < size; x++)
                {
                    float d = Vector2.Distance(new Vector2(x + 0.5f, y + 0.5f), new Vector2(size / 2.0f)) / (size / 2.0f);
                    float t = MathHelper.Clamp(1.0f - (Math.Abs(d - 0.85f) / 0.12f), 0.0f, 1.0f);
                    pixels[(y * size) + x] = Color.White * (t * t);
                }
            }

            Texture2D texture = new Texture2D(device, size, size);
            texture.SetData(pixels);
            return texture;
        }
    }
}
