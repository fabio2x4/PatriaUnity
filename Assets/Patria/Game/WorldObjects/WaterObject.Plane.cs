using System;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Models;

namespace PMGuanabo2x4
{
    /// <summary>Water that fills a tank as its sluice is opened, and the "Plane" look: its surface seen from above at a slant through the church's camera (Lens), as Inside's flooded rooms are.</summary>
    public partial class WaterObject
    {
        //--- Rising: the surface's y when full, how fast, the bed it rises from, and the sluice's mouth in the lens's (s, v, t).
        private float risesTo = float.NaN;
        private float riseSpeed;
        private float floorY;
        private Vector3? pourFrom;
        private Vector3[] pourPath;
        private bool rising;

        private const float DefaultRiseSpeed = 34.0f;

        /// <summary>Under this depth rising water is waded, its bed under his feet; past it he floats.</summary>
        private const int WadeUnder = 96;

        /// <summary>The model's own Wade, which rising water keeps once it is deep.</summary>
        private bool wadesAlways;

        //--- The plane: its camera, its far and near edges, and its span along his way in the lens's t.
        private Lens lens;
        private float sFar, sNear, t0, t1;

        /// <summary>A sloped west bank in world points, top to bed: the surface starts where it meets it.</summary>
        private Vector2[] bank;

        /// <summary>Drawn as a surface at a slant and a near face, through Lens.</summary>
        public bool Plane { get; private set; }

        //--- Rings round him as he swims: when each was born and where, in t.
        private readonly float[] ringBorn = { -9f, -9f, -9f, -9f, -9f, -9f };
        private readonly float[] ringAt = new float[6];
        private int nextRing;
        private float ringClock;

        private const float RingSeconds = 1.7f;
        private const float RingEvery = 0.45f;
        private const float RingReach = 90.0f;

        private static readonly Color PlaneShine = new Color(226, 230, 220);

        //--- The water's own colours near and far down: a tank's grey green unless the level gives Shallow and Deep (rain in sand, mud).
        private Color PlaneSurface = new Color(64, 84, 82);
        private Color PlaneDeep = new Color(30, 44, 44);

        private void BuildRise(WaterObjectModel model)
        {
            floorY = position.Y + depth;

            if (!model.RisesTo.HasValue)
            {
                return;
            }

            risesTo = model.RisesTo.Value;
            wadesAlways = Wade;
            riseSpeed = model.RiseSpeed > 0.0f ? model.RiseSpeed : DefaultRiseSpeed;
            pourFrom = model.PourFrom != null && model.PourFrom.Length == 3 ? new Vector3(model.PourFrom[0], model.PourFrom[1], model.PourFrom[2]) : (Vector3?)null;

            if (model.PourPath != null && model.PourPath.Length >= 2)
            {
                pourPath = new Vector3[model.PourPath.Length];
                for (int i = 0; i < pourPath.Length; i++)
                {
                    pourPath[i] = new Vector3(model.PourPath[i][0], model.PourPath[i][1], model.PourPath[i][2]);
                }
            }

            //--- Opened before the last checkpoint: full already.
            if (level != null && !string.IsNullOrWhiteSpace(model.HiddenUntil) && level.Events.HasFired(model.HiddenUntil))
            {
                position.Y = risesTo;
                depth = (int)Math.Round(floorY - position.Y);
            }
        }

        /// <summary>Up toward full while it shows, the bed staying where it is.</summary>
        private void Rise(float elapsed)
        {
            bool was = rising;
            rising = !float.IsNaN(risesTo) && !Hidden && position.Y > risesTo;

            if (Plane)
            {
                UpdateRings(elapsed);
            }

            if (rising)
            {
                position.Y = Math.Max(risesTo, position.Y - (riseSpeed * elapsed));
                depth = Math.Max(1, (int)Math.Round(floorY - position.Y));
            }

            if (!float.IsNaN(risesTo))
            {
                Wade = wadesAlways || depth < WadeUnder;
            }

            if (was != rising && Game2x4.Trace != null)
            {
                Game2x4.Trace.WriteLine("    " + (Id ?? "water") + (rising ? " starts rising" : " is full") + " at " + (int)position.Y);
            }
        }

        private void BuildPlane(WaterObjectModel model)
        {
            if (model.Lens == null || model.Lens.Length != 5 || model.Across == null || model.Across.Length != 2)
            {
                return;
            }

            Plane = true;
            lens = new Lens(model.Lens);
            PlaneSurface = new Color(ParseInk(model.Shallow, PlaneSurface.ToVector3()));
            PlaneDeep = new Color(ParseInk(model.Deep, PlaneDeep.ToVector3()));
            sFar = model.Across[0];
            sNear = model.Across[1];
            t0 = model.Position.X - lens.X0;
            t1 = t0 + width;

            if (model.Bank != null && model.Bank.Length >= 2)
            {
                bank = new Vector2[model.Bank.Length];
                for (int i = 0; i < bank.Length; i++)
                {
                    bank[i] = new Vector2(model.Bank[i][0], model.Bank[i][1]);
                }
            }
        }

        /// <summary>Where a level at height v starts along his way: the bank's x at that height, or the tank's west wall.</summary>
        private float WestT(float v)
        {
            if (bank == null)
            {
                return t0;
            }

            float y = lens.Ground - v;
            if (y <= bank[0].Y)
            {
                return Math.Max(t0, bank[0].X - lens.X0);
            }

            for (int i = 1; i < bank.Length; i++)
            {
                if (y <= bank[i].Y)
                {
                    float k = (y - bank[i - 1].Y) / Math.Max(0.001f, bank[i].Y - bank[i - 1].Y);
                    return Math.Max(t0, MathHelper.Lerp(bank[i - 1].X, bank[i].X, k) - lens.X0);
                }
            }

            return Math.Max(t0, bank[bank.Length - 1].X - lens.X0);
        }

        /// <summary>The height a point of the near face at world y stands at.</summary>
        private float NearV(float y)
        {
            return lens.Eye - ((y - lens.Ground + lens.Eye) * (lens.F - sNear) / lens.F);
        }

        /// <summary>The surface's height over the ground the lens stands on.</summary>
        private float PlaneV { get { return lens.Ground - position.Y; } }

        /// <summary>The surface behind his line, and the sluice pouring into it: drawn in the world, under him.</summary>
        private void DrawPlaneBehind(SpriteBatch spriteBatch)
        {
            Texture2D flat = CommonTextures.EmptyTexture4Line;

            if (flat == null)
            {
                return;
            }

            //--- Inside its own slot, so it lies over the hole drawn before it in the file (at +0.003 it fell behind the pit).
            Surface(spriteBatch, flat, sFar, 0.0f, DrawDepth);
            Streaks(spriteBatch, flat, sFar, 0.0f, DrawDepth - (0.4f * Depths.Part));
            Rings(spriteBatch, flat, sFar, 0.0f, DrawDepth - (0.6f * Depths.Part));
            Pour(spriteBatch, flat, DrawDepth - (0.8f * Depths.Part));
        }

        /// <summary>The surface in front of his line and the water's near face, over him: what he is seen through.</summary>
        public void DrawPlaneFront(SpriteBatch spriteBatch)
        {
            Texture2D flat = CommonTextures.EmptyTexture4Line;

            if (!Plane || flat == null || Hidden || depth <= 1)
            {
                return;
            }

            Surface(spriteBatch, flat, 0.0f, sNear, 0.0f);
            Streaks(spriteBatch, flat, 0.0f, sNear, 0.0f);
            Rings(spriteBatch, flat, 0.0f, sNear, 0.0f);

            //--- The near face: a flat rectangle at the near edge from the surface to the bed, darker as it goes down.
            float v = PlaneV;
            int left = (int)Math.Round(lens.World(sNear, v, WestT(v)).X);
            int right = (int)Math.Round(lens.World(sNear, v, t1).X);
            int top = (int)Math.Round(lens.Y(sNear, v));
            int bottom = (int)Math.Round(lens.Y(sNear, lens.Ground - floorY));

            for (int y = top; y < bottom; y += 3)
            {
                float k = (y - top) / (float)Math.Max(1, bottom - top);
                Color c = Color.Lerp(PlaneSurface, PlaneDeep, (float)Math.Sqrt(k)) * MathHelper.Lerp(0.62f, 0.88f, k);
                float rowV = NearV(y + 1.5f);
                int rowLeft = (int)Math.Round(lens.World(sNear, rowV, WestT(rowV)).X);
                spriteBatch.Draw(flat, new Rectangle(rowLeft, y, right - rowLeft, Math.Min(3, bottom - y)), c);
            }

            //--- Its lip catching the light, and a slow band of light moving down through it.
            spriteBatch.Draw(flat, new Rectangle(left, top, right - left, 2), PlaneShine * 0.75f);
            float band = (clock * 0.11f) % 1.0f;
            int by = top + 6 + (int)(band * Math.Max(1, bottom - top - 12));
            spriteBatch.Draw(flat, new Rectangle(left, by, right - left, 2), PlaneShine * (0.12f * (1.0f - band)));
        }

        /// <summary>The surface between two depths, row by row: each row of a level face seen at a slant is one depth, its ends on the tank's walls.</summary>
        private void Surface(SpriteBatch spriteBatch, Texture2D flat, float from, float to, float layer)
        {
            float v = PlaneV;
            int top = (int)Math.Floor(lens.Y(from, v));
            int bottom = (int)Math.Ceiling(lens.Y(to, v));

            for (int y = top; y < bottom; y += 2)
            {
                float s = lens.DepthAt(y + 1.0f, v);
                float k = (s - sFar) / (sNear - sFar);
                int left = (int)Math.Round(lens.World(s, v, WestT(v)).X);
                int right = (int)Math.Round(lens.World(s, v, t1).X);

                //--- Far off it mirrors the dark wall over it; near it is seen into, and lighter.
                Color c = Color.Lerp(PlaneDeep, PlaneSurface, MathHelper.Clamp(k * 1.3f, 0.0f, 1.0f)) * MathHelper.Lerp(0.9f, 0.66f, k);
                spriteBatch.Draw(flat, new Rectangle(left, y, right - left, Math.Min(2, bottom - y)), null, c, 0.0f, Vector2.Zero, SpriteEffects.None, layer);
            }

            //--- Where it meets the back wall, a thin wet line.
            if (from <= sFar)
            {
                Vector2 a = lens.World(sFar, v, WestT(v));
                Vector2 b = lens.World(sFar, v, t1);
                spriteBatch.Draw(flat, new Rectangle((int)a.X, (int)a.Y, (int)(b.X - a.X), 2), null, PlaneShine * 0.45f, 0.0f, Vector2.Zero, SpriteEffects.None, layer - (0.2f * Depths.Part));
            }
        }

        /// <summary>Light lying on the ripples: short streaks along his way that drift and shimmer, fixed in the water's own (s, t).</summary>
        private void Streaks(SpriteBatch spriteBatch, Texture2D flat, float from, float to, float layer)
        {
            float v = PlaneV;
            float span = t1 - t0;
            float west = WestT(v);

            for (int i = 0; i < 46; i++)
            {
                float s = sFar + ((sNear - sFar) * Hash(i, 3));

                if (s < from || s >= to)
                {
                    continue;
                }

                float drift = (Hash(i, 5) - 0.5f) * 14.0f;
                float t = t0 + ((Hash(i, 7) * span) + (clock * drift)) % span;
                t = t < t0 ? t + span : t;

                if (t < west)
                {
                    continue;
                }

                float length = 14.0f + (Hash(i, 11) * 46.0f);
                float shimmer = 0.5f + (0.5f * (float)Math.Sin((clock * (1.2f + Hash(i, 13) * 2.0f)) + (i * 1.7f)));
                Vector2 a = lens.World(s, v, t);
                Vector2 b = lens.World(s, v, Math.Min(t1 - 4.0f, t + length));

                if (b.X - a.X < 2.0f)
                {
                    continue;
                }

                spriteBatch.Draw(flat, new Rectangle((int)a.X, (int)Math.Round(a.Y), (int)(b.X - a.X), 1), null, PlaneShine * (0.16f + (0.3f * shimmer)),
                    0.0f, Vector2.Zero, SpriteEffects.None, layer);
            }
        }

        /// <summary>The sluice pouring while it rises: a falling sheet from the mouth to the surface, and the churn where it lands.</summary>
        private void Pour(SpriteBatch spriteBatch, Texture2D flat, float layer)
        {
            if (rising && pourPath != null)
            {
                Stream(spriteBatch, flat, layer);
                return;
            }

            if (!rising || pourFrom == null)
            {
                return;
            }

            Vector3 m = pourFrom.Value;
            float v = PlaneV;

            if (v >= m.Y)
            {
                return;
            }

            Vector2 mouth = lens.World(m.X, m.Y, m.Z);
            float landY = lens.Y(m.X, v);
            int w = 10;

            for (int y = (int)mouth.Y; y < landY; y += 4)
            {
                float phase = ((y - (clock * 420.0f)) % 22.0f + 22.0f) % 22.0f;
                float a = phase < 11.0f ? 0.75f : 0.5f;
                spriteBatch.Draw(flat, new Rectangle((int)mouth.X - (w / 2), y, w, 4), null, PlaneShine * a, 0.0f, Vector2.Zero, SpriteEffects.None, layer);
            }

            //--- The churn: foam spreading on the surface round where it lands.
            for (int k = 0; k < 14; k++)
            {
                float age = ((clock * 1.3f) + Hash(k, 17)) % 1.0f;
                float dt = (Hash(k, 19) - 0.5f) * 70.0f * (0.3f + age);
                float ds = (Hash(k, 23) - 0.5f) * 40.0f * (0.3f + age);
                Vector2 p = lens.World(m.X + ds, v, m.Z + dt);
                int size = 2 + (int)(3 * (1.0f - age));
                spriteBatch.Draw(flat, new Rectangle((int)p.X, (int)p.Y - 1, size + 2, size), null, PlaneShine * (0.8f * (1.0f - age)), 0.0f, Vector2.Zero, SpriteEffects.None, layer);
            }
        }

        /// <summary>A stream along PourPath: spilling wide off the breach, then down the wall along its bends, wavering, split by a strand, dripping.</summary>
        private void Stream(SpriteBatch spriteBatch, Texture2D flat, float layer)
        {
            float v = PlaneV;
            int n = pourPath.Length;

            if (v >= pourPath[0].Y)
            {
                return;
            }

            Vector2[] at = new Vector2[n];
            for (int i = 0; i < n; i++)
            {
                at[i] = lens.World(pourPath[i].X, pourPath[i].Y, pourPath[i].Z);
            }

            //--- Where the course meets the surface, and the whole course's height, which the shape is measured on so it holds as the water rises.
            Vector3 land = pourPath[n - 1];
            float landY = at[n - 1].Y;
            for (int i = 1; i < n; i++)
            {
                if (pourPath[i].Y <= v)
                {
                    float k = (pourPath[i - 1].Y - v) / Math.Max(0.001f, pourPath[i - 1].Y - pourPath[i].Y);
                    land = Vector3.Lerp(pourPath[i - 1], pourPath[i], k);
                    landY = MathHelper.Lerp(at[i - 1].Y, at[i].Y, k);
                    break;
                }
            }

            float top = at[0].Y;
            float course = Math.Max(1.0f, at[n - 1].Y - top);
            Color body = Color.Lerp(PlaneSurface, PlaneShine, 0.22f) * 0.8f;
            Color edge = PlaneDeep * 0.35f;
            int seg = 0;

            //--- In half-pixel rows at sub-pixel places: the frame is drawn at window size, so whole world pixels show as steps.
            for (float y = top; y < landY; y += 0.5f)
            {
                while (seg < n - 2 && at[seg + 1].Y <= y)
                {
                    seg++;
                }

                float f = (y - at[seg].Y) / Math.Max(0.001f, at[seg + 1].Y - at[seg].Y);
                float x = MathHelper.Lerp(at[seg].X, at[seg + 1].X, MathHelper.Clamp(f, 0.0f, 1.0f));
                float k = (y - top) / course;
                float spill = 1.0f - MathHelper.SmoothStep(0.0f, 1.0f, MathHelper.Clamp(k / 0.12f, 0.0f, 1.0f));
                float wob = (1.4f * (float)Math.Sin((y * 0.11f) - (clock * 7.0f)) + 0.7f * (float)Math.Sin((y * 0.29f) + (clock * 11.0f))) * (1.0f - spill);
                float w = Math.Max(4.0f, 9.0f + (18.0f * spill) + (2.0f * (float)Math.Sin((y * 0.07f) + (clock * 4.0f))) - (3.0f * k));
                w *= MathHelper.SmoothStep(0.5f, 1.0f, MathHelper.Clamp((y - top) / 4.0f, 0.0f, 1.0f));
                float left = x - (w / 2.0f) + wob;

                Bar(spriteBatch, flat, left, y, w, 0.5f, body, layer);
                Bar(spriteBatch, flat, left, y, 0.7f, 0.5f, edge, layer);
                Bar(spriteBatch, flat, left + w - 0.7f, y, 0.7f, 0.5f, edge, layer);

                //--- Light running down it in lanes, each at its own pace.
                for (int c = 0; c < 3; c++)
                {
                    float phase = (((y - (clock * (330.0f + (Hash(c, 41) * 120.0f))) + (Hash(c, 29) * 60.0f)) % 24.0f) + 24.0f) % 24.0f;
                    if (phase < 8.0f)
                    {
                        float glint = (float)Math.Sin(Math.PI * phase / 8.0f);
                        Bar(spriteBatch, flat, left + (w * (0.25f + (0.25f * c))), y, 0.9f, 0.5f, PlaneShine * (glint * (0.55f + (0.3f * Hash(c, 43)))), layer);
                    }
                }

                //--- A strand that leaves it under the stone and comes back.
                if (k > 0.3f && k < 0.62f)
                {
                    float u = (k - 0.3f) / 0.32f;
                    float off = (float)Math.Sin(Math.PI * u) * ((w * 0.5f) + 6.0f);
                    Bar(spriteBatch, flat, x + off + (wob * 1.5f), y, 1.6f, 0.5f, PlaneShine * (0.45f * (float)Math.Sin(Math.PI * u)), layer);
                }
            }

            //--- Drops thrown off it, falling away to either side.
            for (int d = 0; d < 12; d++)
            {
                float life = ((clock * 0.9f) + Hash(d, 31)) % 1.0f;
                float y = top + ((0.15f + (0.6f * Hash(d, 37)) + (life * 0.22f)) * course);

                if (y >= landY)
                {
                    continue;
                }

                int i = 0;
                while (i < n - 2 && at[i + 1].Y <= y)
                {
                    i++;
                }

                float f = MathHelper.Clamp((y - at[i].Y) / Math.Max(0.001f, at[i + 1].Y - at[i].Y), 0.0f, 1.0f);
                float side = (Hash(d, 47) < 0.5f ? -1.0f : 1.0f) * (4.0f + (16.0f * life));
                float x = MathHelper.Lerp(at[i].X, at[i + 1].X, f) + side;
                Bar(spriteBatch, flat, x, y, 1.2f, 1.6f, PlaneShine * (0.6f * (1.0f - life)), layer);
            }

            //--- The churn where it lands: small flecks of foam spreading and fading on the surface.
            for (int k = 0; k < 22; k++)
            {
                float age = ((clock * 1.3f) + Hash(k, 17)) % 1.0f;
                float dt = (Hash(k, 19) - 0.5f) * 60.0f * (0.3f + age);
                float ds = Hash(k, 23) * 36.0f * (0.3f + age);
                Vector2 p = lens.World(land.X + ds, v, land.Z + dt);
                float size = 0.8f + (1.6f * (1.0f - age));
                Bar(spriteBatch, flat, p.X - size, p.Y - (size * 0.3f), size * 2.0f, size * 0.6f, PlaneShine * (0.7f * (1.0f - age)), layer);
            }
        }

        /// <summary>A flat bar at a sub-pixel place and size, so it does not snap to whole world pixels.</summary>
        private static void Bar(SpriteBatch spriteBatch, Texture2D flat, float x, float y, float w, float h, Color color, float layer)
        {
            spriteBatch.Draw(flat, new Vector2(x, y), null, color, 0.0f, Vector2.Zero, new Vector2(w, h), SpriteEffects.None, layer);
        }

        /// <summary>Starts a ring where he is while he swims in it and moves.</summary>
        private void UpdateRings(float elapsed)
        {
            ringClock += elapsed;

            if (Player == null || !Player.InWater || !Holds(Player.CollisionRectangle) || ringClock < RingEvery)
            {
                return;
            }

            ringClock = 0.0f;
            ringBorn[nextRing] = clock;
            ringAt[nextRing] = Player.CollisionRectangle.Center.X - lens.X0;
            nextRing = (nextRing + 1) % ringBorn.Length;
        }

        /// <summary>The rings between two depths, as dots on ellipses in the water's plane, flattened by the slant.</summary>
        private void Rings(SpriteBatch spriteBatch, Texture2D flat, float from, float to, float layer)
        {
            float v = PlaneV;
            float west = WestT(v);

            for (int r = 0; r < ringBorn.Length; r++)
            {
                float age = (clock - ringBorn[r]) / RingSeconds;

                if (age < 0.0f || age >= 1.0f)
                {
                    continue;
                }

                float reach = 12.0f + (RingReach * (float)Math.Sqrt(age));

                for (int k = 0; k < 40; k++)
                {
                    float a = k * MathHelper.TwoPi / 40.0f;
                    float t = ringAt[r] + (reach * (float)Math.Cos(a));
                    float s = reach * 0.8f * (float)Math.Sin(a);

                    if (t < west + 2.0f || t > t1 - 2.0f || s < from || s >= to)
                    {
                        continue;
                    }

                    Vector2 p = lens.World(s, v, t);
                    spriteBatch.Draw(flat, new Rectangle((int)p.X, (int)p.Y, 3, 1), null, PlaneShine * (0.55f * (1.0f - age)), 0.0f, Vector2.Zero, SpriteEffects.None, layer);
                }
            }
        }
    }
}
