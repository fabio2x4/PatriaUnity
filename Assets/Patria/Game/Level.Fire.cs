using System;
using System.Collections.Generic;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Models;
using PMGuanabo2x4.Services;

namespace PMGuanabo2x4
{
    /// <summary>Light with colour and life in it: flames that move, the warm air round a fire, shafts through a gap with dust in them, cocuyos.</summary>
    public partial class Level
    {
        private struct Fire
        {
            public Vector2 Foot;
            public float Height;
            public float Lean;
            public int Seed;
        }

        private struct Wash
        {
            public Vector2 At;
            public float Radius;
            public Color Ink;
        }

        private struct Beam
        {
            public Vector2 From, To;
            public float Width;
            public Color Ink;
            public float Strength;
        }

        /// <summary>A searchlight's beam at its lens, as a share of its width where it lands.</summary>
        public const float BeamNear = 0.12f;

        private readonly List<Beam> beams = new List<Beam>();
        private Texture2D spot;

        private List<LightModel> worldLights = new List<LightModel>();
        private readonly List<Fire> fires = new List<Fire>();
        private readonly List<Wash> washes = new List<Wash>();
        private float lightClock;
        private Texture2D tongue;
        private Texture2D beam;

        /// <summary>Firelight, where a light names no colour of its own.</summary>
        private static readonly Color Firelight = new Color(255, 168, 84);

        /// <summary>A flame from its rim to its heart.</summary>
        private static readonly Color[] FlameInks = { new Color(214, 66, 22), new Color(255, 148, 38), new Color(255, 228, 150) };
        private static readonly float[] FlameShares = { 1.0f, 0.7f, 0.4f };

        /// <summary>Share of a light's reach its colour washes, and how much of it is laid on.</summary>
        private const float WashReach = 0.9f, WashShare = 0.2f;

        private bool LightShown(LightModel light)
        {
            return (string.IsNullOrWhiteSpace(light.ShownAfter) || Events.HasFired(light.ShownAfter))
                && (string.IsNullOrWhiteSpace(light.HiddenAfter) || !Events.HasFired(light.HiddenAfter)) && light.Share > 0.0f;
        }

        /// <summary>A number from 0 to 1 that is always the same for the same two: where a cocuyo or a mote of dust is, with nothing kept.</summary>
        private static float Chance(int i, int k)
        {
            double v = Math.Sin((i * 127.1) + (k * 311.7)) * 43758.5453;
            return (float)(v - Math.Floor(v));
        }

        /// <summary>Where cocuyo i of a light is now, and how bright: each wanders its own loop in the box and comes and goes.</summary>
        private Vector2 Cocuyo(LightModel light, int i, out float bright)
        {
            float t = lightClock;
            float x = light.Position.X + (light.Size.X * (0.5f + (0.46f * (float)Math.Sin((t * (0.11f + (0.13f * Chance(i, 1)))) + (Chance(i, 2) * 6.28f)))));
            float y = light.Position.Y + (light.Size.Y * (0.5f + (0.46f * (float)Math.Sin((t * (0.17f + (0.19f * Chance(i, 3)))) + (Chance(i, 4) * 6.28f)))));
            float wave = (float)Math.Sin((t * (0.9f + (1.3f * Chance(i, 5)))) + (Chance(i, 6) * 6.28f));
            bright = MathHelper.Clamp((wave * 1.6f) - 0.2f, 0.0f, 1.0f);
            return new Vector2(x, y);
        }

        /// <summary>The unit vector a shaft runs along, down from its top.</summary>
        private static Vector2 Along(LightModel light)
        {
            float rake = MathHelper.ToRadians(light.Rake);
            return new Vector2(-(float)Math.Sin(rake), (float)Math.Cos(rake));
        }

        /// <summary>What every light of this frame lifts out of the night, and the fires and washes to draw once the night is laid.</summary>
        private void GatherLights()
        {
            fires.Clear();
            washes.Clear();

            for (int i = 0; i < lamps.Count; i++)
            {
                StillObject still = lamps[i].Still;

                if (!still.ActiveInScreen || !still.Visible || still.Hidden || still.Broken)
                {
                    continue;
                }

                if (lamps[i].Flame > 0.0f)
                {
                    fires.Add(new Fire { Foot = still.Position + lamps[i].FlameAt, Height = lamps[i].Flame * (0.6f + (0.4f * LampStrength(lamps[i]) / Math.Max(0.01f, lamps[i].Strength))), Seed = i });
                }

                if (lamps[i].Ink.HasValue)
                {
                    washes.Add(new Wash { At = still.Position + lamps[i].At, Radius = lamps[i].Radius * WashReach, Ink = lamps[i].Ink.Value * (WashShare * LampStrength(lamps[i])) });
                }
            }

            for (int i = 0; i < stones.Count; i++)
            {
                HeldModel model = Backpack.Hand(stones[i].Kind);

                if (model != null && model.Flame > 0.0f && stones[i].Burns > 0.0f)
                {
                    Rectangle box = StoneBox(stones[i]);
                    fires.Add(new Fire { Foot = new Vector2(box.Center.X, box.Top + 6), Height = model.Flame * 0.8f, Seed = 40 + i });
                    washes.Add(new Wash { At = new Vector2(box.Center.X, box.Top), Radius = model.Glow * WashReach, Ink = InkOf(model.GlowColor) * WashShare });
                }
            }

            HeldModel held = Backpack.Hand(Player?.Held);

            if (held != null && Player.HeldBurns > 0.0f && !Player.LyingDown)
            {
                Vector2 head = Player.HeldHead(out float lean);

                if (held.Flame > 0.0f)
                {
                    //--- The last seconds it gutters, so its going out is seen coming.
                    float left = MathHelper.Clamp(Player.HeldBurns / 6.0f, 0.35f, 1.0f);
                    fires.Add(new Fire { Foot = head, Height = held.Flame * left, Lean = lean, Seed = 99 });
                }

                if (held.Glow > 0.0f)
                {
                    washes.Add(new Wash { At = head, Radius = held.Glow * WashReach, Ink = InkOf(held.GlowColor) * WashShare });
                }
            }

            for (int i = 0; i < worldLights.Count; i++)
            {
                LightModel light = worldLights[i];

                if (!LightShown(light))
                {
                    continue;
                }

                Color ink = InkOf(light.Color);

                if (string.Equals(light.Kind, "Shaft", StringComparison.OrdinalIgnoreCase))
                {
                    //--- The night is lifted down its length, most where it lands.
                    Vector2 along = Along(light);

                    for (int k = 1; k <= 4; k++)
                    {
                        float f = k / 4.0f;
                        AddGlow(light.Position + (along * (light.Size.Y * f * 0.92f)), light.Size.X * (0.7f + (0.5f * f)), light.Lit * (0.35f + (0.5f * f)));
                    }
                }
                else if (string.Equals(light.Kind, "Fireflies", StringComparison.OrdinalIgnoreCase))
                {
                    for (int k = 0; k < light.Count; k++)
                    {
                        Vector2 at = Cocuyo(light, k + (i * 31), out float bright);

                        if (bright > 0.0f)
                        {
                            AddGlow(at, 54.0f, 0.5f * bright * light.Lit);
                        }
                    }
                }
                else
                {
                    AddGlow(light.Position, light.Size.X, light.Lit);
                    washes.Add(new Wash { At = light.Position, Radius = light.Size.X * WashReach, Ink = ink * (WashShare * 1.5f * light.Lit) });
                }
            }
        }

        /// <summary>A searchlight's beam this frame, from its lens to where it lands, that wide there: it lifts the night and is laid over it.</summary>
        public void AddBeam(Vector2 from, Vector2 to, float width, Color ink, float strength)
        {
            beams.Add(new Beam { From = from, To = to, Width = width, Ink = ink, Strength = strength });
        }

        /// <summary>A beam's cone as a turned area: its corner at the lens, as long as the beam and as wide as it lands.</summary>
        private Rectangle BeamArea(Beam b, out float turn)
        {
            Vector2 along = b.To - b.From;
            turn = (float)Math.Atan2(-along.X, along.Y);
            return new Rectangle((int)b.From.X, (int)b.From.Y, (int)b.Width, (int)along.Length());
        }

        private static Rectangle PoolArea(Beam b)
        {
            return new Rectangle((int)(b.To.X - (b.Width * 0.75f)), (int)b.To.Y - 34, (int)(b.Width * 1.5f), 68);
        }

        /// <summary>What each beam lifts out of the night: its cone, and most where it lands.</summary>
        private void AddBeamLights()
        {
            spot ??= MakeSpot(GraphicsDevice);
            glow ??= MakeGlow(GraphicsDevice);

            for (int i = 0; i < beams.Count; i++)
            {
                Rectangle area = BeamArea(beams[i], out float turn);
                AddLight(spot, area, turn, new Vector2(spot.Width / 2.0f, 0.0f), 0.75f * beams[i].Strength);
                AddLight(glow, PoolArea(beams[i]), 0.0f, Vector2.Zero, beams[i].Strength);
            }
        }

        /// <summary>Each beam over the night, soft, its pool on the floor and the glare at its lens.</summary>
        private void DrawBeams(SpriteBatch spriteBatch)
        {
            for (int i = 0; i < beams.Count; i++)
            {
                Beam b = beams[i];
                Rectangle area = BeamArea(b, out float turn);
                spriteBatch.Draw(spot, area, null, b.Ink * (0.42f * b.Strength), turn, new Vector2(spot.Width / 2.0f, 0.0f), SpriteEffects.None, 0.0f);
                spriteBatch.Draw(glow, PoolArea(b), b.Ink * (0.55f * b.Strength));
                spriteBatch.Draw(glow, new Rectangle((int)b.From.X - 26, (int)b.From.Y - 26, 52, 52), b.Ink * (0.9f * b.Strength));
            }

            beams.Clear();
        }

        private static Color InkOf(string colour)
        {
            return string.IsNullOrWhiteSpace(colour) ? Firelight : ParseHaze(colour);
        }

        /// <summary>Over the night: the colour of each light on what it lights, the shafts and their dust, the cocuyos, then the flames.</summary>
        private void DrawLightsOver(SpriteBatch spriteBatch, Matrix cameraTransform)
        {
            if (fires.Count == 0 && washes.Count == 0 && worldLights.Count == 0 && beams.Count == 0)
            {
                return;
            }

            glow ??= MakeGlow(GraphicsDevice);
            beam ??= MakeBeam(GraphicsDevice);
            tongue ??= MakeTongue(GraphicsDevice);
            spot ??= MakeSpot(GraphicsDevice);

            spriteBatch.Begin(SpriteSortMode.Deferred, LightPlate.Add, SamplerState.LinearClamp, null, null, null, cameraTransform);
            DrawBeams(spriteBatch);

            for (int i = 0; i < washes.Count; i++)
            {
                float r = washes[i].Radius;
                spriteBatch.Draw(glow, new Rectangle((int)(washes[i].At.X - r), (int)(washes[i].At.Y - r), (int)(r * 2), (int)(r * 2)), washes[i].Ink);
            }

            for (int i = 0; i < worldLights.Count; i++)
            {
                LightModel light = worldLights[i];

                if (!LightShown(light) || light.Behind)
                {
                    continue;
                }

                Color ink = InkOf(light.Color);

                if (string.Equals(light.Kind, "Shaft", StringComparison.OrdinalIgnoreCase))
                {
                    DrawShaft(spriteBatch, light, ink, i);
                }
                else if (string.Equals(light.Kind, "Fireflies", StringComparison.OrdinalIgnoreCase))
                {
                    for (int k = 0; k < light.Count; k++)
                    {
                        Vector2 at = Cocuyo(light, k + (i * 31), out float bright);

                        if (bright > 0.0f)
                        {
                            spriteBatch.Draw(glow, new Rectangle((int)at.X - 16, (int)at.Y - 16, 32, 32), ink * (0.45f * bright));
                            spriteBatch.Draw(glow, new Rectangle((int)at.X - 4, (int)at.Y - 4, 8, 8), Color.Lerp(ink, Color.White, 0.6f) * bright);
                        }
                    }
                }
            }

            for (int i = 0; i < fires.Count; i++)
            {
                DrawSparks(spriteBatch, fires[i]);
            }

            spriteBatch.End();

            spriteBatch.Begin(SpriteSortMode.Deferred, BlendState.AlphaBlend, SamplerState.LinearClamp, null, null, null, cameraTransform);

            for (int i = 0; i < fires.Count; i++)
            {
                DrawFlame(spriteBatch, fires[i]);
            }

            spriteBatch.End();
        }

        /// <summary>The shafts kept to the backdrop, over its layers and under the world.</summary>
        private void DrawShaftsBehind(SpriteBatch spriteBatch, Matrix cameraTransform)
        {
            bool any = false;

            for (int i = 0; i < worldLights.Count && !any; i++)
            {
                any = worldLights[i].Behind && LightShown(worldLights[i]);
            }

            if (!any)
            {
                return;
            }

            glow ??= MakeGlow(GraphicsDevice);
            beam ??= MakeBeam(GraphicsDevice);
            spriteBatch.Begin(SpriteSortMode.Deferred, LightPlate.Add, SamplerState.LinearClamp, null, null, null, cameraTransform);

            for (int i = 0; i < worldLights.Count; i++)
            {
                if (worldLights[i].Behind && LightShown(worldLights[i]))
                {
                    DrawShaft(spriteBatch, worldLights[i], InkOf(worldLights[i].Color), i);
                }
            }

            spriteBatch.End();
        }

        /// <summary>A shaft of light from its top down its rake, and the dust that drifts and turns in it.</summary>
        private void DrawShaft(SpriteBatch spriteBatch, LightModel light, Color ink, int seed)
        {
            float rake = MathHelper.ToRadians(light.Rake);
            float breathe = 0.88f + (0.12f * (float)Math.Sin((lightClock * 0.35f) + seed));
            Vector2 scale = new Vector2(light.Size.X / (float)beam.Width, light.Size.Y / (float)beam.Height);
            spriteBatch.Draw(beam, light.Position, null, ink * (light.Lit * breathe), rake, new Vector2(beam.Width / 2.0f, 0.0f), scale, SpriteEffects.None, 0.0f);

            Vector2 along = Along(light);
            Vector2 across = new Vector2(along.Y, -along.X);

            for (int k = 0; k < light.Count; k++)
            {
                int id = k + (seed * 53);
                float life = (lightClock * (0.02f + (0.03f * Chance(id, 1)))) + Chance(id, 2);
                life -= (float)Math.Floor(life);
                float side = (Chance(id, 3) - 0.5f + (0.06f * (float)Math.Sin((lightClock * 0.6f) + (id * 1.7f)))) * light.Size.X * 0.7f;
                Vector2 at = light.Position + (along * (light.Size.Y * (0.08f + (0.8f * life)))) + (across * side);
                float bright = (float)Math.Sin(life * Math.PI) * (0.5f + (0.5f * (float)Math.Sin((lightClock * (1.0f + Chance(id, 4))) + id)));
                spriteBatch.Draw(glow, new Rectangle((int)at.X - 3, (int)at.Y - 3, 6, 6), ink * (0.8f * Math.Max(0.0f, bright)));
            }
        }

        /// <summary>Three tongues side by side, each its own height and sway, drawn rim first and heart last.</summary>
        private void DrawFlame(SpriteBatch spriteBatch, Fire fire)
        {
            float t = lightClock;
            float width = fire.Height * 0.52f;
            Vector2 origin = new Vector2(tongue.Width / 2.0f, tongue.Height);

            for (int layer = 0; layer < FlameInks.Length; layer++)
            {
                float share = FlameShares[layer];

                for (int j = 0; j < 3; j++)
                {
                    float wobble = (float)Math.Sin((t * (7.0f + (j * 1.7f))) + fire.Seed + (j * 2.1f));
                    float flick = (float)Math.Sin((t * 19.0f) + (j * 3.0f) + fire.Seed);
                    float height = fire.Height * (j == 1 ? 1.0f : j == 0 ? 0.72f : 0.64f) * (1.0f + (0.14f * wobble) + (0.06f * flick)) * share;
                    float turn = fire.Lean + (0.1f * (float)Math.Sin((t * (5.0f + j)) + (fire.Seed * 1.3f) + j)) + ((j - 1) * 0.12f);
                    Vector2 foot = fire.Foot + new Vector2((j - 1) * width * 0.3f, (1.0f - share) * -fire.Height * 0.04f);
                    Vector2 scale = new Vector2(width * 0.62f * share / tongue.Width, height / tongue.Height);
                    spriteBatch.Draw(tongue, foot, null, FlameInks[layer] * (0.82f + (0.06f * layer)), turn, origin, scale, SpriteEffects.None, 0.0f);
                }
            }
        }

        /// <summary>Sparks going up off a flame and out, each on its own short life.</summary>
        private void DrawSparks(SpriteBatch spriteBatch, Fire fire)
        {
            int count = fire.Height > 50.0f ? 7 : 3;

            for (int k = 0; k < count; k++)
            {
                float life = (lightClock / (1.1f + (0.9f * Chance(fire.Seed + k, 1)))) + Chance(fire.Seed + k, 2);
                life -= (float)Math.Floor(life);
                float x = ((Chance(fire.Seed + k, 3) - 0.5f) * fire.Height * 0.5f) + ((float)Math.Sin((life * 5.0f) + k) * fire.Height * 0.12f) + (fire.Lean * life * fire.Height * 1.6f);
                Vector2 at = fire.Foot + new Vector2(x, -fire.Height * (0.7f + (1.7f * life)));
                float bright = (1.0f - life) * (1.0f - life);
                spriteBatch.Draw(glow, new Rectangle((int)at.X - 3, (int)at.Y - 3, 6, 6), new Color(255, 196, 104) * bright);
            }
        }

        /// <summary>One tongue of flame: round at its foot, widest low, drawn up to a point, soft at its edge.</summary>
        private static Texture2D MakeTongue(GraphicsDevice device)
        {
            const int w = 48, h = 96;
            Color[] pixels = new Color[w * h];

            for (int py = 0; py < h; py++)
            {
                float v = 1.0f - ((py + 0.5f) / h);
                float half = (float)Math.Sin(Math.PI * Math.Pow(v, 0.45));

                for (int px = 0; px < w; px++)
                {
                    float u = Math.Abs((((px + 0.5f) / w) * 2.0f) - 1.0f);
                    float inside = half <= 0.0f ? 0.0f : MathHelper.Clamp(1.0f - ((u / half) * (u / half)), 0.0f, 1.0f);
                    pixels[(py * w) + px] = Color.White * (float)Math.Pow(inside, 0.8);
                }
            }

            Texture2D texture = new Texture2D(device, w, h);
            texture.SetData(pixels);
            return texture;
        }

        /// <summary>A searchlight's cone, narrow at its top and BeamNear of its width there, opening to the full width at its foot, soft-sided and thinning to nothing into its pool.</summary>
        private static Texture2D MakeSpot(GraphicsDevice device)
        {
            const int w = 96, h = 256;
            Color[] pixels = new Color[w * h];

            for (int py = 0; py < h; py++)
            {
                float v = (py + 0.5f) / h;
                float half = (BeamNear + ((1.0f - BeamNear) * v)) * (w / 2.0f);
                float foot = MathHelper.Clamp((1.0f - v) / 0.35f, 0.0f, 1.0f);
                float along = MathHelper.Clamp(v / 0.04f, 0.0f, 1.0f) * (0.6f + (0.4f * (1.0f - v))) * foot * foot * (3.0f - (2.0f * foot));

                for (int px = 0; px < w; px++)
                {
                    float off = Math.Abs(px + 0.5f - (w / 2.0f));
                    float edge = MathHelper.Clamp((half - off) / ((half * 0.4f) + 1.0f), 0.0f, 1.0f);
                    pixels[(py * w) + px] = Color.White * (along * edge * edge * (3.0f - (2.0f * edge)));
                }
            }

            Texture2D texture = new Texture2D(device, w, h);
            texture.SetData(pixels);
            return texture;
        }

        /// <summary>A shaft's beam: brightest down its middle near the top, fading along its length and out to soft sides.</summary>
        private static Texture2D MakeBeam(GraphicsDevice device)
        {
            const int w = 64, h = 240;
            Color[] pixels = new Color[w * h];

            for (int py = 0; py < h; py++)
            {
                float down = (py + 0.5f) / h;
                float along = MathHelper.Clamp(down / 0.06f, 0.0f, 1.0f) * (float)Math.Pow(1.0f - down, 0.8);

                for (int px = 0; px < w; px++)
                {
                    float side = Math.Abs((((px + 0.5f) / w) * 2.0f) - 1.0f);
                    pixels[(py * w) + px] = Color.White * (along * (float)Math.Pow(1.0f - (side * side), 2.2));
                }
            }

            Texture2D texture = new Texture2D(device, w, h);
            texture.SetData(pixels);
            return texture;
        }
    }
}
