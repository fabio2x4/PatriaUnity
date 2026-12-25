using System;
using System.Collections.Generic;
using System.Text.Json;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;

namespace PMGuanabo2x4.Creatures
{
    /// <summary>Miel de purga poured from a machine's open mouth to his line, where it heaps, pools, holds his feet and dries (Fabio, 2026-11-25).</summary>
    public sealed partial class Machine : IHoldsFeet
    {
        private sealed class Drop
        {
            public Vector2 At;
            public Vector2 Speed;
            public float Radius;
            public int Pour;
        }

        private Vector2 pourAt;
        private float pourEvery, keep, jumpKeep, minHalf, spread, maxHalf, dries, streamWidth, lipWidth;
        private bool molasses;
        private readonly List<Drop> drops = new List<Drop>();
        private readonly Random pourRandom = new Random(1895);
        private float pourClock;
        private int pour;
        private bool pouring;
        private float flow;
        private float pool;
        private float poolX;
        private float heap;
        private float heapX;
        private float mielClock;

        /// <summary>The last pour whose rope has come down to his line.</summary>
        private int landedPour;

        private static Texture2D disc;

        private static readonly Color Miel = new Color(36, 19, 7);
        private static readonly Color Amber = new Color(86, 44, 12);
        private static readonly Color Shine = new Color(222, 160, 88);

        /// <summary>On his plane whatever depth the machine stands at: the pool over the tread, the pour over the machine, both behind him.</summary>
        private const float PoolLayer = 0.1461f;
        private const float DropLayer = 0.1460f;
        private const float Step = 0.00001f;

        /// <summary>Between two blobs or bands of one layer, the later drawn the nearer; a layer holds three hundred.</summary>
        private const float Fine = 0.00000003f;
        private int laid;

        /// <summary>A thick rope gathers pace slowly; the most it falls; the pace it leaves the lips at.</summary>
        private const float MielGravity = 900.0f;
        private const float MielFastest = 620.0f;
        private const float LeavesAt = 30.0f;

        /// <summary>The flow builds this fast as the mouth opens and dies this fast as it shuts, a second's share.</summary>
        private const float FlowRise = 2.0f;
        private const float FlowFall = 1.4f;

        /// <summary>The whole rope sways this far at most, its lips held still, once it is this far down.</summary>
        private const float Sway = 2.5f;
        private const float SwayDepth = 160.0f;

        /// <summary>The pool's half width now, from what it holds.</summary>
        private float PoolHalf { get { return Math.Min(maxHalf, minHalf + (spread * pool)); } }

        private void ReadMolasses(JsonElement root)
        {
            if (!root.TryGetProperty("Molasses", out JsonElement m))
            {
                return;
            }

            molasses = true;
            pourAt = Point2(m.GetProperty("At"));
            pourEvery = Math.Max(0.01f, m.GetProperty("Every").GetSingle());
            keep = m.GetProperty("Keep").GetSingle();
            jumpKeep = m.TryGetProperty("Jump", out JsonElement j) ? j.GetSingle() : 1.0f;
            minHalf = m.GetProperty("MinHalf").GetSingle();
            spread = m.GetProperty("Spread").GetSingle();
            maxHalf = m.GetProperty("MaxHalf").GetSingle();
            dries = m.GetProperty("Dries").GetSingle();
            streamWidth = m.TryGetProperty("Width", out JsonElement w) ? w.GetSingle() : 12.0f;
            lipWidth = m.TryGetProperty("Lip", out JsonElement l) ? l.GetSingle() : streamWidth;
            level.AddHold(this);
        }

        /// <summary>The lips where they are seen: for a machine behind his line, slid with the view, so the pour leaves the drawn mouth.</summary>
        private Vector2 Mouth { get { return Seen + pourAt; } }

        private void UpdateMolasses(float elapsed)
        {
            if (!molasses)
            {
                return;
            }

            mielClock += elapsed;
            float wanted = jaw > 0.55f ? 1.0f : 0.0f;
            flow = wanted > flow ? Math.Min(wanted, flow + (FlowRise * elapsed)) : Math.Max(wanted, flow - (FlowFall * elapsed));

            bool now = flow > 0.04f;
            if (now && !pouring)
            {
                pour++;
                pourClock = pourEvery;
                Trace("opens its mouth: miel de purga pours");
            }
            else if (!now && pouring)
            {
                Trace("shuts its mouth: the pour stops, the pool holds " + (int)pool);
            }

            pouring = now;
            if (pouring)
            {
                pourClock += elapsed;
                while (pourClock >= pourEvery)
                {
                    pourClock -= pourEvery;
                    drops.Add(new Drop
                    {
                        At = Mouth + new Vector2((float)(pourRandom.NextDouble() - 0.5) * 1.5f, 0.0f),
                        Speed = new Vector2((float)(pourRandom.NextDouble() - 0.5) * 4.0f, LeavesAt),
                        //--- What the lips let go now: the rope thins to a thread as the flow dies, so the tail tapers.
                        Radius = streamWidth * 0.5f * (float)Math.Sqrt(flow),
                        Pour = pour,
                    });
                }
            }

            for (int i = drops.Count - 1; i >= 0; i--)
            {
                Drop d = drops[i];
                d.Speed.Y = Math.Min(MielFastest, d.Speed.Y + (MielGravity * elapsed));
                d.Speed.X *= Math.Max(0.0f, 1.0f - (2.0f * elapsed));
                d.At += d.Speed * elapsed;
                float ground = level.TerrainBelow(d.At.X, Mouth.Y);
                if (d.At.Y >= ground - 2.0f || d.At.Y > Mouth.Y + 2000.0f)
                {
                    //--- Into the heap where the rope lands, and from it into the pool: a full rope's drop is one drop's worth.
                    float worth = (d.Radius * d.Radius) / Math.Max(1.0f, streamWidth * streamWidth * 0.25f);
                    if (pool <= 0.0f)
                    {
                        poolX = d.At.X;
                    }

                    pool += worth;
                    poolX += (d.At.X - poolX) * worth / Math.Max(1.0f, pool);
                    heapX = heap <= 0.0f ? d.At.X : heapX + ((d.At.X - heapX) * 0.2f);
                    heap = Math.Min(14.0f, heap + (worth * 0.35f));
                    if (d.Pour == pour && landedPour != pour)
                    {
                        landedPour = pour;
                        Trace("the miel reaches the ground");
                    }

                    drops.RemoveAt(i);
                }
            }

            //--- The heap slumps into the pool as fast as a rope piles it.
            heap = Math.Max(0.0f, heap - (5.0f * elapsed));

            if (pool > 0.0f)
            {
                //--- It creeps down a slope, slowly, the further the steeper; and dries.
                float half = PoolHalf;
                float west = level.TerrainBelow(poolX - half, Mouth.Y);
                float east = level.TerrainBelow(poolX + half, Mouth.Y);
                if (west < float.MaxValue && east < float.MaxValue)
                {
                    poolX += MathHelper.Clamp((east - west) / (2.0f * half), -0.5f, 0.5f) * 60.0f * elapsed;
                }

                pool = Math.Max(0.0f, pool - (dries * elapsed));
            }
        }

        /// <summary>The share of his pace these feet keep: held in the pool, and under the pour while it falls.</summary>
        public float KeepAt(Rectangle feet)
        {
            if (!molasses)
            {
                return 1.0f;
            }

            float held = 1.0f;
            if (pool > 0.0f)
            {
                float half = PoolHalf;
                float ground = level.TerrainBelow(feet.Center.X, Mouth.Y);
                bool on = feet.Right > poolX - half && feet.Left < poolX + half && Math.Abs(feet.Top + 2 - ground) < 16.0f;
                if (on)
                {
                    held = MathHelper.Lerp(1.0f, keep, MathHelper.Clamp(pool / 15.0f, 0.0f, 1.0f));
                }
            }

            //--- Under the pour only once the rope has come down to his feet (Fabio, 2026-12-21: not while the mouth is still opening).
            if (pouring && feet.Right > Mouth.X - 10.0f && feet.Left < Mouth.X + 10.0f && landedPour == pour)
            {
                held = Math.Min(held, keep);
            }

            return held;
        }

        /// <summary>The share of his jump these feet keep.</summary>
        public float JumpAt(Rectangle feet)
        {
            return KeepAt(feet) < 1.0f ? jumpKeep : 1.0f;
        }

        /// <summary>Where a point of the rope is drawn: swayed, the lips held, the sway running down it.</summary>
        private Vector2 Swayed(Vector2 at)
        {
            float down = at.Y - Mouth.Y;
            float reach = MathHelper.Clamp(down / SwayDepth, 0.0f, 1.0f);
            return at + new Vector2(Sway * reach * (float)Math.Sin((mielClock * 2.1f) - (down * 0.012f)), 0.0f);
        }

        /// <summary>The rope's width at a drop: it thins as it speeds up, and spreads into a sheet over the lip just under the mouth.</summary>
        private float WidthAt(Drop d)
        {
            float thin = (float)Math.Pow(LeavesAt / Math.Max(LeavesAt, d.Speed.Length()), 0.25);
            float down = d.At.Y - Mouth.Y;
            //--- Slow swells running down the rope, as a thick pour beads.
            float swell = 1.0f + (0.14f * MathHelper.Clamp(down / 40.0f, 0.0f, 1.0f) * (float)Math.Sin((down * 0.07f) - (mielClock * 9.0f)));
            return Math.Max(1.2f, 2.0f * d.Radius * thin * swell * Lip(down));
        }

        private float Lip(float down)
        {
            return 1.0f + (((lipWidth / Math.Max(1.0f, streamWidth)) - 1.0f) * (float)Math.Exp(-Math.Max(0.0f, down) / 10.0f));
        }

        private static Texture2D Disc(GraphicsDevice device)
        {
            if (disc != null && !disc.IsDisposed)
            {
                return disc;
            }

            //--- A round with a pixel-soft rim, premultiplied, so a rope's joints and drops have a clean edge at any size.
            const int size = 64;
            Color[] pixels = new Color[size * size];
            for (int y = 0; y < size; y++)
            {
                for (int x = 0; x < size; x++)
                {
                    float d = Vector2.Distance(new Vector2(x + 0.5f, y + 0.5f), new Vector2(size / 2.0f));
                    pixels[(y * size) + x] = Color.White * MathHelper.Clamp((size / 2.0f) - d, 0.0f, 1.0f);
                }
            }

            disc = new Texture2D(device, size, size);
            disc.SetData(pixels);
            return disc;
        }

        private void Blob(SpriteBatch batch, Texture2D round, Vector2 centre, float width, float height, Color colour, float layer)
        {
            batch.Draw(round, new Vector2(centre.X - (width * 0.5f), centre.Y - (height * 0.5f)), null, colour, 0.0f, Vector2.Zero,
                new Vector2(width / round.Width, height / round.Height), SpriteEffects.None, layer - (++laid * Fine));
        }

        private void Band(SpriteBatch batch, Texture2D line, Vector2 from, Vector2 to, float width, Color colour, float layer)
        {
            Vector2 along = to - from;
            batch.Draw(line, from, null, colour, (float)Math.Atan2(along.Y, along.X), new Vector2(0.0f, 0.5f), new Vector2(along.Length(), width),
                SpriteEffects.None, layer - (++laid * Fine));
        }

        private void DrawMolasses(SpriteBatch batch, float layer)
        {
            Texture2D line = CommonTextures.EmptyTexture4Line;
            if (!molasses || line == null)
            {
                return;
            }

            laid = 0;
            Texture2D round = Disc(batch.GraphicsDevice);
            DrawPool(batch, line, round);

            //--- The rope, back to front: the amber rim, the dark body over it, the shine down its west side over both.
            Drop last = null;
            for (int i = 0; i < drops.Count; i++)
            {
                Drop d = drops[i];
                Vector2 at = Swayed(d.At);
                float w = WidthAt(d);
                bool joined = last != null && last.Pour == d.Pour && Vector2.Distance(last.At, d.At) < 60.0f;
                if (joined)
                {
                    Vector2 from = Swayed(last.At);
                    float lw = WidthAt(last);
                    float mw = (w + lw) * 0.5f;
                    Band(batch, line, from, at, mw + 2.0f, Amber * 0.85f, DropLayer + (2 * Step));
                    Band(batch, line, from, at, mw, Miel, DropLayer + Step);
                    if (mw > 3.0f)
                    {
                        //--- Glints carried down with it: the shine comes and goes along the rope, so it is seen to run.
                        float down = d.At.Y - Mouth.Y;
                        float glint = 0.18f + (0.42f * Math.Max(0.0f, (float)Math.Sin((down * 0.045f) - (mielClock * 11.0f))));
                        Vector2 off = new Vector2(-mw * 0.22f, 0.0f);
                        Band(batch, line, from + off, at + off, Math.Max(1.0f, mw * 0.16f), Shine * (glint * MathHelper.Clamp(down / 30.0f, 0.0f, 1.0f)), DropLayer);
                    }
                }

                //--- The head of a pour, the oldest drop of it still falling, is a bulb the rope hangs from.
                bool head = last == null || last.Pour != d.Pour;
                float bw = head ? (w * 1.35f) + 2.0f : w;
                //--- A joint no taller than its drop is below the lips, so nothing rises over the lip and the sheet there stays a sheet.
                float bh = head ? bw * 1.25f : Math.Min(w, Math.Max(2.0f, (d.At.Y - Mouth.Y) * 0.8f));
                Blob(batch, round, at, bw + 2.0f, bh + 2.0f, Amber * 0.85f, DropLayer + (2 * Step));
                Blob(batch, round, at, bw, bh, Miel, DropLayer + Step);
                if (head && bw > 4.0f)
                {
                    Blob(batch, round, at + new Vector2(-bw * 0.2f, -bh * 0.15f), bw * 0.25f, bh * 0.3f, Shine * 0.55f, DropLayer);
                }

                last = d;
            }

            //--- From the lips to the newest drop while it pours: the sheet over the lip, necking into the rope.
            if (pouring && drops.Count > 0 && drops[drops.Count - 1].Pour == pour)
            {
                Drop newest = drops[drops.Count - 1];
                Vector2 to = Swayed(newest.At);
                float w = streamWidth * (float)Math.Sqrt(flow);
                float lw = w * Lip(0.0f);
                float mw = (lw + WidthAt(newest)) * 0.5f;
                Band(batch, line, Mouth, to, mw + 2.0f, Amber * 0.85f, DropLayer + (2 * Step));
                Band(batch, line, Mouth, to, mw, Miel, DropLayer + Step);
                Blob(batch, round, Mouth + new Vector2(0.0f, 1.0f), lw + 2.0f, 6.0f, Amber * 0.85f, DropLayer + (2 * Step));
                Blob(batch, round, Mouth + new Vector2(0.0f, 1.0f), lw, 4.0f, Miel, DropLayer + Step);
            }
        }

        private void DrawPool(SpriteBatch batch, Texture2D line, Texture2D round)
        {
            //--- The pool: a low dark lens on his line, amber where it thins at its ends, a lick of shine along its top.
            if (pool > 0.0f)
            {
                float half = PoolHalf;
                float thick = Math.Min(9.0f, 3.0f + (pool * 0.06f));
                for (float x = poolX - half; x < poolX + half; x += 2.0f)
                {
                    float ground = level.TerrainBelow(x + 1.0f, Mouth.Y);
                    if (ground >= float.MaxValue)
                    {
                        continue;
                    }

                    float u = (x + 1.0f - poolX) / half;
                    float t = thick * (float)Math.Sqrt(Math.Max(0.0f, 1.0f - (u * u)));
                    Color body = Color.Lerp(Miel, Amber, MathHelper.Clamp((Math.Abs(u) - 0.75f) * 4.0f, 0.0f, 1.0f));
                    batch.Draw(line, new Rectangle((int)x, (int)(ground - t - 2.0f), 2, (int)Math.Ceiling(t + 4.0f)), null, body, 0.0f, Vector2.Zero, SpriteEffects.None, PoolLayer);
                    if (Math.Abs(u) < 0.8f && t > 2.0f)
                    {
                        batch.Draw(line, new Rectangle((int)x, (int)(ground - t - 1.0f), 2, 1), null, Shine * (0.55f * (1.0f - Math.Abs(u))), 0.0f, Vector2.Zero, SpriteEffects.None, PoolLayer - Step);
                    }
                }

                //--- Folds running out from where the rope lands, slow as molasses, fading as they go.
                if (heap > 0.5f)
                {
                    for (int k = 0; k < 2; k++)
                    {
                        float r = ((mielClock * 0.6f) + (k * 0.5f)) % 1.0f;
                        float fade = (1.0f - r) * MathHelper.Clamp(heap / 4.0f, 0.0f, 1.0f) * 0.5f;
                        for (float side = -1.0f; side <= 1.0f; side += 2.0f)
                        {
                            float x = heapX + (side * (6.0f + (r * (half - 6.0f))));
                            float ground = level.TerrainBelow(x, Mouth.Y);
                            if (ground < float.MaxValue && Math.Abs(x - poolX) < half * 0.9f)
                            {
                                batch.Draw(line, new Rectangle((int)x - 2, (int)(ground - thick * 0.8f), 4, 1), null, Shine * fade, 0.0f, Vector2.Zero, SpriteEffects.None, PoolLayer - (2 * Step));
                            }
                        }
                    }
                }
            }

            //--- Where the rope lands it coils on itself and heaps before it slumps into the pool.
            if (heap > 0.3f)
            {
                float ground = level.TerrainBelow(heapX, Mouth.Y);
                if (ground < float.MaxValue)
                {
                    float hh = 2.0f + heap;
                    float hw = 8.0f + (heap * 1.6f);
                    Blob(batch, round, new Vector2(heapX, ground - (hh * 0.45f)), (hw * 2.0f) + 2.0f, hh + 2.0f, Amber * 0.85f, DropLayer + (4 * Step));
                    Blob(batch, round, new Vector2(heapX, ground - (hh * 0.45f)), hw * 2.0f, hh, Miel, DropLayer + (3 * Step));
                    for (int k = 0; k < 2; k++)
                    {
                        float a = (mielClock * 4.5f) + (k * MathHelper.Pi);
                        Vector2 c = new Vector2(heapX + ((float)Math.Cos(a) * hw * 0.45f), ground - (hh * 0.75f) + ((float)Math.Sin(a) * 1.2f));
                        Blob(batch, round, c, hw * 0.7f, hh * 0.55f, Miel, DropLayer + (3 * Step));
                        Blob(batch, round, c + new Vector2(-hw * 0.12f, -hh * 0.15f), hw * 0.2f, 1.5f, Shine * 0.45f, DropLayer + (2 * Step));
                    }
                }
            }
        }
    }

    /// <summary>Something on the ground that holds his feet: the share of his pace and of his jump it leaves him.</summary>
    public interface IHoldsFeet
    {
        float KeepAt(Rectangle feet);

        float JumpAt(Rectangle feet);
    }
}
