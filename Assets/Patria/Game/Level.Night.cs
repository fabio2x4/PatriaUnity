using System.Collections.Generic;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Services.Presentation;

namespace PMGuanabo2x4
{
    /// <summary>Night over the dark spans of a chapter, and the lights that open it: a watcher's lantern, the farol in his hand.</summary>
    public partial class Level
    {
        private struct Light
        {
            public Texture2D Texture;
            public Rectangle Area;
            public Rectangle? Part;
            public SpriteEffects Flip;
            public float Strength;
            public float Rotation;
            public Vector2 Origin;
        }

        private List<float[]> darks = new List<float[]>();
        private readonly List<Light> lights = new List<Light>();
        private RenderTarget2D nightTarget;
        private Texture2D glow;
        private Texture2D fade;

        /// <summary>How far into a dark span it takes to fall, unless the span says, and how far above its top a hold's dark begins.</summary>
        private const float DarkEdge = 240.0f;
        private const float TopFade = 120.0f;

        /// <summary>The farol's pool round him, and how much of the night it takes away at its middle.</summary>
        private const float FarolReach = 300.0f;
        private const float FarolStrength = 0.95f;

        /// <summary>The night's ink: negro with a little blue in it.</summary>
        private static readonly Color Night = new Color(18, 20, 30);

        /// <summary>A light takes away that share of the night under it; two lights on one spot take away more.</summary>
        private static readonly BlendState Unlight = new BlendState
        {
            ColorSourceBlend = Blend.Zero,
            AlphaSourceBlend = Blend.Zero,
            ColorDestinationBlend = Blend.InverseSourceAlpha,
            AlphaDestinationBlend = Blend.InverseSourceAlpha,
        };

        /// <summary>A light in the world this frame, drawn in white: where it is bright the night is lifted.</summary>
        public void AddLight(Texture2D texture, Rectangle area, Rectangle? part, SpriteEffects flip, float strength)
        {
            lights.Add(new Light { Texture = texture, Area = area, Part = part, Flip = flip, Strength = strength });
        }

        /// <summary>A light turned about origin (its texture's pixels), which stands at the area's corner: a searchlight's beam.</summary>
        public void AddLight(Texture2D texture, Rectangle area, float rotation, Vector2 origin, float strength)
        {
            lights.Add(new Light { Texture = texture, Area = area, Strength = strength, Rotation = rotation, Origin = origin });
        }

        /// <summary>A lit thing among the world's own objects: where on it the light is, how far it reaches and how much.</summary>
        private struct Lamp
        {
            public StillObject Still;
            public Vector2 At;
            public float Radius;
            public float Strength;
            public string DimsOn;
            public float DimTo;

            /// <summary>The colour its light lays on what it lights, or none; and flames this tall at FlameAt, moving.</summary>
            public Color? Ink;
            public float Flame;
            public Vector2 FlameAt;
        }

        /// <summary>A lamp's strength now: all of it, or what is left once its DimsOn has fired.</summary>
        private float LampStrength(Lamp lamp)
        {
            return string.IsNullOrWhiteSpace(lamp.DimsOn) || !Events.HasFired(lamp.DimsOn) ? lamp.Strength : lamp.Strength * MathHelper.Clamp(lamp.DimTo, 0.0f, 1.0f);
        }

        private readonly List<Lamp> lamps = new List<Lamp>();

        /// <summary>The warm air round each lamp on the line, so it reads as alight and not only as a hole in the night.</summary>
        private void DrawLampHalos(SpriteBatch spriteBatch)
        {
            glow ??= MakeGlow(GraphicsDevice);

            for (int i = 0; i < lamps.Count; i++)
            {
                StillObject still = lamps[i].Still;

                if (still.ActiveInScreen && still.Visible && !still.Broken)
                {
                    float r = lamps[i].Radius * 0.45f;
                    Vector2 at = still.Position + lamps[i].At;
                    spriteBatch.Draw(glow, new Rectangle((int)(at.X - r), (int)(at.Y - r), (int)(r * 2), (int)(r * 2)), null, new Color(255, 214, 140) * (0.45f * LampStrength(lamps[i])), 0.0f, Vector2.Zero, SpriteEffects.None, Depths.Link(0.012f, i));
                }
            }
        }

        /// <summary>A soft round light about a point: a lamp, the farol.</summary>
        public void AddGlow(Vector2 at, float radius, float strength)
        {
            glow ??= MakeGlow(GraphicsDevice);
            AddLight(glow, new Rectangle((int)(at.X - radius), (int)(at.Y - radius), (int)(radius * 2), (int)(radius * 2)), null, SpriteEffects.None, strength);
        }

        /// <summary>How dark it is at that x, 0 to 1, overhead; and below a span's top, how dark, from what y and down to what y, or NaN.</summary>
        private float DarknessAt(float x, out float below, out float top, out float bottom)
        {
            float dark = 0.0f;
            below = 0.0f;
            top = float.NaN;
            bottom = float.NaN;

            for (int i = 0; i < darks.Count; i++)
            {
                if (darks[i].Length < 2)
                {
                    continue;
                }

                //--- [from, to, how dark, how far it takes to fall, top, bottom]: a long fall is dusk coming on along a road; a top keeps a hold's dark
                //--- under its deck, a bottom keeps a tunnel's off the earth under its floor.
                float inside = System.Math.Min(x - darks[i][0], darks[i][1] - x);
                float strength = darks[i].Length > 2 ? darks[i][2] : 0.6f;
                float edge = darks[i].Length > 3 && darks[i][3] > 0.0f ? darks[i][3] : DarkEdge;
                float here = MathHelper.Clamp(inside / edge, 0.0f, 1.0f) * strength;

                if (darks[i].Length > 4)
                {
                    if (here > below)
                    {
                        below = here;
                        top = darks[i][4];
                        bottom = darks[i].Length > 5 ? darks[i][5] : float.NaN;
                    }
                }
                else
                {
                    dark = System.Math.Max(dark, here);
                }
            }

            //--- A room is dark only while he is in it: from the signal that he went in to the one that he came out.
            for (int i = 0; i < rooms.Count; i++)
            {
                RoomModel room = rooms[i];

                //--- A lit room is dark by its light map instead (DrawLightMap).
                if (!RoomOn(room) || !string.IsNullOrWhiteSpace(room.Ambient) || (room.Inside != null && !InsideAt(room.Inside, x)))
                {
                    continue;
                }

                float level = RoomShare(room, x) * room.Dark;

                //--- A room with a roof is dark only under it, the day over it: Inside's cut-away.
                if (room.Top.HasValue)
                {
                    if (level > below)
                    {
                        below = level;
                        top = room.Top.Value + TopFade;
                        bottom = float.NaN;
                    }

                    continue;
                }

                dark = System.Math.Max(dark, level);
            }

            return dark;
        }

        /// <summary>Rooms he goes into, dark while he is there.</summary>
        private List<RoomModel> rooms = new List<RoomModel>();

        private RenderTarget2D lightTarget;

        /// <summary>The scene times the light map: white leaves it as drawn, the ambient darkens it and keeps the ink black.</summary>
        private static readonly BlendState Multiply = new BlendState
        {
            ColorSourceBlend = Blend.DestinationColor,
            ColorDestinationBlend = Blend.Zero,
            AlphaSourceBlend = Blend.Zero,
            AlphaDestinationBlend = Blend.One,
        };

        /// <summary>True between the signal that he went in and the one that he came out.</summary>
        private bool RoomOn(RoomModel room)
        {
            return !((!string.IsNullOrWhiteSpace(room.ShownAfter) && !Events.HasFired(room.ShownAfter)) || (!string.IsNullOrWhiteSpace(room.HiddenAfter) && Events.HasFired(room.HiddenAfter)));
        }

        /// <summary>How far into the room x is, 0 outside to 1 past its Fall.</summary>
        private static float RoomShare(RoomModel room, float x)
        {
            float inside = System.Math.Min(x - room.From, room.To - x);
            return MathHelper.Clamp(inside / (room.Fall > 0.0f ? room.Fall : DarkEdge), 0.0f, 1.0f);
        }

        /// <summary>The lit room at x and how far into it, or null.</summary>
        private RoomModel LitRoomAt(float x, out float share)
        {
            share = 0.0f;
            RoomModel best = null;

            for (int i = 0; i < rooms.Count; i++)
            {
                if (string.IsNullOrWhiteSpace(rooms[i].Ambient) || !RoomOn(rooms[i]))
                {
                    continue;
                }

                float here = RoomShare(rooms[i], x);

                if (here > share)
                {
                    share = here;
                    best = rooms[i];
                }
            }

            return best;
        }

        /// <summary>The light left in a lit room at that depth of the view: its vault's high up, its ambient lower down.</summary>
        private void DrawLightStrip(SpriteBatch spriteBatch, int x, int width)
        {
            RoomModel room = LitRoomAt(WorldX(x + (width / 2.0f)), out float share);

            if (room == null)
            {
                return;
            }

            Color ambient = Color.Lerp(Color.White, ParseHaze(room.Ambient), share);
            spriteBatch.Draw(CommonTextures.EmptyTexture4Line, new Rectangle(x, 0, width, viewport.Height), ambient);

            if (string.IsNullOrWhiteSpace(room.Vault) || room.VaultTo <= room.VaultFrom)
            {
                return;
            }

            Color vault = Color.Lerp(Color.White, ParseHaze(room.Vault), share);
            int from = (int)ScreenY(room.VaultFrom);
            int to = (int)ScreenY(room.VaultTo);

            if (from > 0)
            {
                spriteBatch.Draw(CommonTextures.EmptyTexture4Line, new Rectangle(x, 0, width, from), vault);
            }

            spriteBatch.Draw(fade, new Rectangle(x, from, width, System.Math.Max(1, to - from)), null, vault, 0.0f, Vector2.Zero, SpriteEffects.FlipVertically, 0.0f);
        }

        /// <summary>A lit room's light map, laid over the scene by Multiply: its ambient, and every light added into it - the lamps, the farol, and
        /// the shafts falling on what is behind them and pooling where they land - so the dark keeps the drawing's contrast and the lit places
        /// show it in its own colours, instead of a grey wash over everything.</summary>
        private void DrawLightMap(SpriteBatch spriteBatch, Matrix cameraTransform)
        {
            const int Strip = 8;
            RoomModel room = null;

            for (int x = 0; x <= viewport.Width && room == null; x += Strip)
            {
                room = LitRoomAt(WorldX(x), out _);
            }

            if (room == null)
            {
                return;
            }

            lightTarget = FrameSized(lightTarget);
            fade ??= MakeFade(GraphicsDevice);
            glow ??= MakeGlow(GraphicsDevice);
            beam ??= MakeBeam(GraphicsDevice);
            RenderTargetBinding[] previous = GraphicsDevice.GetRenderTargets();
            GraphicsDevice.SetRenderTarget(lightTarget);
            GraphicsDevice.Clear(Color.White);

            spriteBatch.Begin(SpriteSortMode.Deferred, BlendState.AlphaBlend, SamplerState.LinearClamp, null, null, null, VirtualScreen.Frame);

            for (int x = 0; x < viewport.Width; x += Strip)
            {
                DrawLightStrip(spriteBatch, x, Strip);
            }

            spriteBatch.End();

            Color ambient = ParseHaze(room.Ambient);
            Color lift = new Color(255 - ambient.R, 255 - ambient.G, 255 - ambient.B);
            spriteBatch.Begin(SpriteSortMode.Deferred, BlendState.Additive, SamplerState.LinearClamp, null, null, null, cameraTransform);

            //--- A light at strength 1 gives back all the room took.
            for (int i = 0; i < lights.Count; i++)
            {
                Light light = lights[i];
                spriteBatch.Draw(light.Texture, light.Area, light.Part, lift * light.Strength, light.Rotation, light.Origin, light.Flip, 0.0f);
            }

            for (int i = 0; i < worldLights.Count; i++)
            {
                LightModel light = worldLights[i];

                if (!LightShown(light) || !string.Equals(light.Kind, "Shaft", System.StringComparison.OrdinalIgnoreCase))
                {
                    continue;
                }

                //--- The shaft lights the wall and the things it passes in front of, and pools on the floor where it lands, spilling a little round it.
                Color ink = InkOf(light.Color);
                float rake = MathHelper.ToRadians(light.Rake);
                Vector2 scale = new Vector2(light.Size.X * 1.15f / beam.Width, light.Size.Y / (float)beam.Height);
                spriteBatch.Draw(beam, light.Position, null, ink * (light.Lit * room.ShaftReveal), rake, new Vector2(beam.Width / 2.0f, 0.0f), scale, SpriteEffects.None, 0.0f);

                Vector2 foot = light.Position + (Along(light) * light.Size.Y);
                float w = light.Size.X * 1.6f;
                spriteBatch.Draw(glow, new Rectangle((int)(foot.X - w), (int)(foot.Y - (w * 0.55f)), (int)(w * 2), (int)(w * 1.1f)), ink * (light.Lit * room.ShaftReveal * 0.55f));
                spriteBatch.Draw(glow, new Rectangle((int)(foot.X - (w * 0.6f)), (int)(foot.Y - 46), (int)(w * 1.2f), 70), ink * (light.Lit * room.ShaftReveal * 1.2f));
            }

            spriteBatch.End();

            if (previous.Length > 0)
            {
                GraphicsDevice.SetRenderTargets(previous);
            }
            else
            {
                GraphicsDevice.SetRenderTarget(null);
            }

            spriteBatch.Begin(SpriteSortMode.Deferred, Multiply, SamplerState.LinearClamp, null, null, null, VirtualScreen.Frame);
            spriteBatch.Draw(lightTarget, viewport.Bounds, Color.White);
            spriteBatch.End();
        }

        /// <summary>One strip of the night: its dark overhead, and under a span's top the deeper dark of the hold faded in over TopFade.</summary>
        private void DrawNightStrip(SpriteBatch spriteBatch, int x, int width)
        {
            float overhead = DarknessAt(WorldX(x + (width / 2.0f)), out float below, out float top, out float bottom);
            Rectangle strip = new Rectangle(x, 0, width, viewport.Height);
            spriteBatch.Draw(CommonTextures.EmptyTexture4Line, strip, Night * overhead);

            if (float.IsNaN(top) || below <= overhead)
            {
                return;
            }

            //--- Laid over what is there, so the two together come to the deeper dark.
            float more = 1.0f - ((1.0f - below) / (1.0f - overhead));
            int from = (int)ScreenY(top);
            int to = float.IsNaN(bottom) ? viewport.Height : System.Math.Min(viewport.Height, (int)ScreenY(bottom));
            int faded = zoom >= 1.0f ? (int)TopFade : System.Math.Max(1, (int)(TopFade * zoom));
            spriteBatch.Draw(fade, new Rectangle(x, from - faded, width, faded), Night * more);
            spriteBatch.Draw(CommonTextures.EmptyTexture4Line, new Rectangle(x, from, width, System.Math.Max(0, to - from)), Night * more);

            //--- Under a bottom the dark fades out as it faded in over the top.
            if (!float.IsNaN(bottom))
            {
                spriteBatch.Draw(fade, new Rectangle(x, to, width, faded), null, Night * more, 0.0f, Vector2.Zero, SpriteEffects.FlipVertically, 0.0f);
            }
        }

        /// <summary>The night drawn into its own target, the lights lifted out of it, then laid over the chapter.</summary>
        private void DrawNight(SpriteBatch spriteBatch, Matrix cameraTransform)
        {
            const int Strip = 8;
            float darkest = 0.0f;

            for (int x = 0; x <= viewport.Width && darkest <= 0.0f; x += Strip)
            {
                darkest = System.Math.Max(DarknessAt(WorldX(x), out float below, out _, out _), below);
            }

            GatherLights();
            bool lit = false;

            for (int x = 0; x <= viewport.Width && !lit; x += Strip)
            {
                lit = LitRoomAt(WorldX(x), out _) != null;
            }

            if (darkest <= 0.0f && !lit)
            {
                lights.Clear();
                return;
            }

            //--- A lamp on the line he walks, once it is there to be seen.
            for (int i = 0; i < lamps.Count; i++)
            {
                StillObject still = lamps[i].Still;

                if (still.ActiveInScreen && still.Visible && !still.Hidden && !still.Broken)
                {
                    AddGlow(still.Position + lamps[i].At, lamps[i].Radius, lamps[i].Flame > 0.0f ? Flicker(LampStrength(lamps[i]), i) : LampStrength(lamps[i]));
                }
            }

            AddHeldGlows();
            AddBeamLights();

            if (Game2x4.CurrentRun.Has("lantern"))
            {
                Rectangle body = Player.CollisionRectangle;
                AddGlow(new Vector2(body.Center.X, body.Top + 60), FarolReach, FarolStrength);
            }

            if (lit)
            {
                DrawLightMap(spriteBatch, cameraTransform);
            }

            if (darkest <= 0.0f)
            {
                lights.Clear();
                return;
            }

            nightTarget = FrameSized(nightTarget);
            fade ??= MakeFade(GraphicsDevice);
            RenderTargetBinding[] previous = GraphicsDevice.GetRenderTargets();
            GraphicsDevice.SetRenderTarget(nightTarget);
            GraphicsDevice.Clear(Color.Transparent);

            spriteBatch.Begin(SpriteSortMode.Deferred, BlendState.AlphaBlend, SamplerState.LinearClamp, null, null, null, VirtualScreen.Frame);

            for (int x = 0; x < viewport.Width; x += Strip)
            {
                DrawNightStrip(spriteBatch, x, Strip);
            }

            spriteBatch.End();

            spriteBatch.Begin(SpriteSortMode.Deferred, Unlight, SamplerState.LinearClamp, null, null, null, cameraTransform);

            for (int i = 0; i < lights.Count; i++)
            {
                Light light = lights[i];
                spriteBatch.Draw(light.Texture, light.Area, light.Part, Color.White * light.Strength, light.Rotation, light.Origin, light.Flip, 0.0f);
            }

            spriteBatch.End();
            lights.Clear();

            if (previous.Length > 0)
            {
                GraphicsDevice.SetRenderTargets(previous);
            }
            else
            {
                GraphicsDevice.SetRenderTarget(null);
            }

            spriteBatch.Begin(transformMatrix: VirtualScreen.Frame);
            spriteBatch.Draw(nightTarget, viewport.Bounds, Color.White);
            spriteBatch.End();
        }

        /// <summary>A target the frame's size, remade when the window's size changes it.</summary>
        private RenderTarget2D FrameSized(RenderTarget2D t)
        {
            Point size = Game2x4.Screen.FrameSize;
            if (t != null && !t.IsDisposed && t.Width == size.X && t.Height == size.Y)
            {
                return t;
            }

            t?.Dispose();
            return new RenderTarget2D(GraphicsDevice, size.X, size.Y);
        }

        /// <summary>Clear at its top, full at its bottom, smoothly between.</summary>
        private static Texture2D MakeFade(GraphicsDevice device)
        {
            const int size = 64;
            Color[] pixels = new Color[size];

            for (int y = 0; y < size; y++)
            {
                float t = (y + 0.5f) / size;
                pixels[y] = Color.White * (t * t * (3.0f - (2.0f * t)));
            }

            Texture2D texture = new Texture2D(device, 1, size);
            texture.SetData(pixels);
            return texture;
        }

        /// <summary>Bright in the middle and falling away smoothly to nothing at its rim: lamplight, with no edge to it.</summary>
        private static Texture2D MakeGlow(GraphicsDevice device)
        {
            const int size = 128;
            Color[] pixels = new Color[size * size];

            for (int y = 0; y < size; y++)
            {
                for (int x = 0; x < size; x++)
                {
                    float d = Vector2.Distance(new Vector2(x + 0.5f, y + 0.5f), new Vector2(size / 2.0f)) / (size / 2.0f);
                    float t = MathHelper.Clamp(1.0f - (d * d), 0.0f, 1.0f);
                    pixels[(y * size) + x] = Color.White * (t * t);
                }
            }

            Texture2D texture = new Texture2D(device, size, size);
            texture.SetData(pixels);
            return texture;
        }
    }
}
