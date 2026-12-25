using System.Collections.Generic;
using System.Linq;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;

namespace PMGuanabo2x4
{
    /// <summary>Walls the view goes through into a building, as Inside's: once he crosses the wall's line, the line between outside and inside
    /// sweeps in from the inside edge of the view to where the wall stands, the wall cut through riding on it, as if the view went through
    /// the front. The wall is cut nearer than his line, so as he walks on the cut slides out of the view faster than the world, widening
    /// as the wall's face behind it shows (Fabio, 2026-11-20: the band must not stick, it goes away).</summary>
    public partial class Level
    {
        private List<ThresholdModel> thresholds = new List<ThresholdModel>();

        /// <summary>Near black, a little warm, so the dark is the paper's and not the screen's.</summary>
        private static readonly Color ThresholdInk = new Color(12, 11, 12);

        /// <summary>Across the band: soft at both edges, solid between; for a threshold with no drawn band.</summary>
        private Texture2D bandTexture;

        /// <summary>Drawn bands by name.</summary>
        private readonly Dictionary<string, Texture2D> bandPictures = new Dictionary<string, Texture2D>();

        /// <summary>How far back over the line he must step before it runs out again, so standing on it never flickers.</summary>
        private const float ThresholdSlack = 8.0f;

        /// <summary>Where each threshold's clock is, by Id: 0 out, 1 in, the line between them sweeping from the view's edge to the wall's cut.</summary>
        private readonly Dictionary<string, float> thresholdClock = new Dictionary<string, float>();

        /// <summary>Where the trace says he is in.</summary>
        private const float SwapAt = 0.5f;

        /// <summary>Which half of its clock it was in last frame, by Id, for the trace.</summary>
        private readonly Dictionary<string, bool> thresholdPast = new Dictionary<string, bool>();

        /// <summary>Runs each threshold's clock toward his side of its line, then keeps everything outside or inside it to its side of the
        /// sweeping line: outside, whole while the clock is at 0; inside, gone then.</summary>
        private void ApplyThresholds(float elapsed)
        {
            if (thresholds.Count == 0)
            {
                return;
            }

            float x = Player.CollisionRectangle.Center.X;

            foreach (ThresholdModel threshold in thresholds)
            {
                string id = threshold.Id ?? "";

                //--- In by another way than its door (a start or a fall over the wall): the inside is where he is.
                if (Waiting(threshold) && Beyond(threshold, x, CrossAt(threshold)))
                {
                    thresholdsEntered.Add(id);
                }

                bool had = thresholdClock.TryGetValue(id, out float clock);
                bool wasIn = had && clock >= SwapAt;
                bool target = !Waiting(threshold) && Beyond(threshold, x, CrossAt(threshold) + (wasIn ? Back(threshold) : 0.0f));
                float step = elapsed / System.Math.Max(0.05f, threshold.Seconds);
                //--- The first frame of a build starts where he is, with nothing to watch.
                clock = !had ? (target ? 1.0f : 0.0f) : MathHelper.Clamp(clock + (target ? step : -step), 0.0f, 1.0f);
                thresholdClock[id] = clock;
                bool past = clock >= SwapAt;

                if (Game2x4.Trace != null && thresholdPast.TryGetValue(id, out bool was) && was != past)
                {
                    Game2x4.Trace.WriteLine("    threshold " + threshold.Id + (past ? " in" : " out") + " with him at " + (int)x);
                }

                thresholdPast[id] = past;
            }

            foreach (Layer layer in TopYAxisLayers.Concat(BottomYAxisLayers))
            {
                layer.SideCut = SideOf(layer.Outside, layer.Inside, out bool gone);
                layer.SideGone = gone;
            }

            foreach (StillObject still in StillObjects)
            {
                if (still.Outside != null || still.Inside != null)
                {
                    still.SideCut = SideOf(still.Outside, still.Inside, out bool gone);
                    still.SideGone = gone;
                }
            }

            foreach (DepthProp prop in depthProps)
            {
                if (prop.Outside != null || prop.Inside != null)
                {
                    prop.SideCut = SideOf(prop.Outside, prop.Inside, out bool gone);
                    prop.SideGone = gone;
                }
            }

            //--- A light inside comes up once the sweep has passed it, and goes as it comes back over it (L5's ingenio, 2026-11-20): faded
            //--- over LightFade, so a shaft never lies over the outside still in view.
            foreach (LightModel light in worldLights)
            {
                if (light.Inside != null)
                {
                    float there = InsideAt(light.Inside, light.Position.X - (light.Size.X * 0.5f)) ? 1.0f : 0.0f;
                    light.Share = !light.ShareSet ? there : MathHelper.Clamp(light.Share + (System.Math.Sign(there - light.Share) * elapsed / LightFade), 0.0f, 1.0f);
                    light.ShareSet = true;
                }
            }
        }

        /// <summary>Seconds an inside light takes to come up or go.</summary>
        private const float LightFade = 0.6f;

        /// <summary>True if world x is on the inside of that threshold's sweeping line: a room's dark is laid only there.</summary>
        private bool InsideAt(string id, float x)
        {
            float[] side = SideOf(null, id, out bool gone);
            return !gone && (side == null || (x >= side[0] && x <= side[1]));
        }

        private Color InkOf(ThresholdModel threshold)
        {
            return string.IsNullOrWhiteSpace(threshold.Ink) ? ThresholdInk : ParseHaze(threshold.Ink);
        }

        /// <summary>Where his middle goes in: At if it has one (past where a swing on L5's hoist rope reaches), else the wall's line.</summary>
        private static float CrossAt(ThresholdModel threshold)
        {
            return threshold.At ?? threshold.X;
        }

        /// <summary>The slack going back out, signed against the way in.</summary>
        private static float Back(ThresholdModel threshold)
        {
            return threshold.Into != "Left" ? -ThresholdSlack : ThresholdSlack;
        }

        /// <summary>For a creature drawn by its own hand (a street's people): the side it is kept to, null for all of it, and whether it is gone;
        /// and where the threshold's inside ends, if it does.</summary>
        public float[] SideCut(string outside, string inside, out bool gone, out float? to)
        {
            to = FindThreshold(outside ?? inside)?.To;
            return SideOf(outside, inside, out gone);
        }

        /// <summary>What straddles a sweeping line (a street's people and carriages), drawn clipped to its side of it as the walls are.</summary>
        private void DrawAcrossThresholds(SpriteBatch batch, Matrix cameraTransform, bool front)
        {
            if (thresholds.Count == 0)
            {
                return;
            }

            Rectangle view = ViewWorld;
            Rectangle screen = GraphicsDevice.Viewport.Bounds;
            foreach (Creatures.Creature creature in creatures)
            {
                float[] side = creature.Present && creature.Bounds.Intersects(view) ? creature.Across() : null;
                if (side == null)
                {
                    continue;
                }

                float a = Vector2.Transform(new Vector2(System.Math.Max(side[0], view.Left - 100.0f), 0.0f), cameraTransform).X;
                float b = Vector2.Transform(new Vector2(System.Math.Min(side[1], view.Right + 100.0f), 0.0f), cameraTransform).X;
                int left = (int)System.Math.Round(MathHelper.Clamp(a, screen.Left, screen.Right));
                int right = (int)System.Math.Round(MathHelper.Clamp(b, screen.Left, screen.Right));
                if (right <= left)
                {
                    continue;
                }

                GraphicsDevice.ScissorRectangle = new Rectangle(left, screen.Top, right - left, screen.Height);
                batch.Begin(SpriteSortMode.BackToFront, BlendState.AlphaBlend, null, null, Scissored, null, cameraTransform);
                creature.DrawAcross(batch, front);
                batch.End();
            }
        }

        /// <summary>The side a thing outside or inside a threshold is kept to, null for all of it, and whether it is gone.</summary>
        private float[] SideOf(string outside, string inside, out bool gone)
        {
            gone = false;
            ThresholdModel threshold = FindThreshold(outside ?? inside);

            if (threshold == null)
            {
                return null;
            }

            bool right = threshold.Into != "Left";
            bool going = thresholdClock.TryGetValue(threshold.Id ?? "", out float clock) && clock > 0.0f && !Waiting(threshold);
            float cut = going ? Span(threshold, clock).Cut : threshold.X;
            //--- Far, not infinite: a layer's cut is cast to whole screen pixels.
            float[] east = { cut, 1.0e7f };
            float[] west = { -1.0e7f, cut };

            if (outside != null)
            {
                return going ? (right ? west : east) : null;
            }

            gone = !going;
            return going ? (right ? east : west) : null;
        }

        /// <summary>Where the wall shows at a clock, in world x: the cut through it, the wall's face beside it, and the line between outside
        /// and inside at the band's outside edge.</summary>
        private struct WallSpan
        {
            public float Cut, CutFrom, CutTo, FaceFrom, FaceTo;
            public bool FaceOutside;
        }

        /// <summary>The wall at the view: its outer face on his line at X, its inner face Thickness further in, both cut at depth Near, where a
        /// point lands Near times as far from the view's middle as on his line. At a clock under 1 all of it pushed in from the view's
        /// inside edge.</summary>
        private WallSpan Span(ThresholdModel threshold, float clock)
        {
            //--- Worked going in as x grows; a door into the west is the same mirrored.
            float sign = threshold.Into != "Left" ? 1.0f : -1.0f;
            float near = System.Math.Max(1.0f, threshold.Near);
            float middle = sign * (cameraPosition + (viewport.Width * 0.5f));
            float outer = sign * threshold.X;
            float inner = outer + threshold.Thickness;
            float a = middle + ((outer - middle) * near);
            float b = middle + ((inner - middle) * near);
            float from = System.Math.Min(outer, a);
            //--- At his crossing the wall rests where a drawn wall shows it (Fabio, 2026-11-20, 'band max.jpg'), going to its true place as he
            //--- walks Settle on: it meets him inside the wall's thickness, and he passes behind it.
            float shift = 0.0f;
            if (threshold.Anchor.HasValue)
            {
                float on = sign * (Player.CollisionRectangle.Center.X - CrossAt(threshold)) / System.Math.Max(1.0f, threshold.Settle);
                shift = ((sign * threshold.Anchor.Value) - from) * (1.0f - Ease(on));
            }
            Rectangle view = ViewWorld;
            float edge = sign > 0.0f ? view.Right : -view.Left;
            shift += System.Math.Max(0.0f, edge - (from + shift)) * (1.0f - Ease(clock));
            //--- From inside the wall's inner face shows between the cut and his line; from west of the wall, its outer face.
            bool outside = a > outer;
            float f0 = outside ? outer : b, f1 = outside ? a : System.Math.Max(b, inner);
            return new WallSpan
            {
                Cut = sign * (from + shift),
                CutFrom = sign * (a + shift),
                CutTo = sign * (b + shift),
                FaceFrom = sign * (f0 + shift),
                FaceTo = sign * (f1 + shift),
                FaceOutside = outside,
            };
        }

        private ThresholdModel FindThreshold(string id)
        {
            for (int i = 0; id != null && i < thresholds.Count; i++)
            {
                if (thresholds[i].Id == id)
                {
                    return thresholds[i];
                }
            }

            return null;
        }

        /// <summary>True if x is at or past `at` going in.</summary>
        private static bool Beyond(ThresholdModel threshold, float x, float at)
        {
            return threshold.Into != "Left" ? x >= at : x <= at;
        }

        /// <summary>Thresholds he got to the inside of without the signal, by Id: armed for the rest of the build.</summary>
        private readonly HashSet<string> thresholdsEntered = new HashSet<string>();

        /// <summary>True while the signal it waits for has not fired and he has not been inside some other way.</summary>
        private bool Waiting(ThresholdModel threshold)
        {
            return !string.IsNullOrWhiteSpace(threshold.After) && !Events.HasFired(threshold.After) && !thresholdsEntered.Contains(threshold.Id ?? "");
        }

        private static float Ease(float t)
        {
            t = MathHelper.Clamp(t, 0.0f, 1.0f);
            return t * t * (3.0f - (2.0f * t));
        }

        /// <summary>The wall cut through riding on the sweeping line, over everything in the world, him too (it is nearer than he is: Fabio,
        /// 2026-11-20, 'marti in front of the band.jpg'), under the frame's own overlays.</summary>
        private void DrawThresholds(GameTime gameTime, SpriteBatch batch, Matrix cameraTransform)
        {
            if (thresholds.Count == 0)
            {
                return;
            }

            bandTexture ??= MakeBand(GraphicsDevice);
            Rectangle view = ViewWorld;
            batch.Begin(SpriteSortMode.Deferred, BlendState.AlphaBlend, SamplerState.LinearClamp, null, null, null, cameraTransform);

            foreach (ThresholdModel threshold in thresholds)
            {
                if (Waiting(threshold) || !thresholdClock.TryGetValue(threshold.Id ?? "", out float clock) || clock <= 0.0f)
                {
                    continue;
                }

                bool right = threshold.Into != "Left";
                WallSpan span = Span(threshold, clock);
                //--- Up past the frame's top and down past its foot, the layers stretched along their length.
                int top = (int)System.Math.Min(threshold.BandTop, view.Top - 16);
                int high = view.Bottom + 16 - top;
                //--- The face's picture runs from the cut (its left) back to his line; mirrored when that runs the other way.
                bool faceFlipped = span.FaceOutside == right;
                DrawSpan(batch, BandPicture(threshold.Face), span.FaceFrom, span.FaceTo, top, high, faceFlipped, view, InkOf(threshold));
                //--- A drawn band keeps its own height in the world when it covers the view, so its courses stay level with the front's.
                Texture2D band = BandPicture(threshold.Band);
                bool own = band != null && threshold.BandTop <= view.Top - 16 && threshold.BandTop + band.Height >= view.Bottom + 16;
                DrawSpan(batch, band, span.CutFrom, span.CutTo, own ? (int)threshold.BandTop : top, own ? band.Height : high, !right, view, InkOf(threshold));
            }

            batch.End();
        }

        /// <summary>One piece of the wall from x0 to x1 (either order), its picture stretched across, or the ink if it has none.</summary>
        private void DrawSpan(SpriteBatch batch, Texture2D picture, float x0, float x1, int top, int high, bool flip, Rectangle view, Color ink)
        {
            int left = (int)System.Math.Round(System.Math.Min(x0, x1));
            int wide = (int)System.Math.Round(System.Math.Max(x0, x1)) - left;

            if (wide <= 0 || left > view.Right || left + wide < view.Left)
            {
                return;
            }

            Rectangle at = new Rectangle(left, top, wide, high);

            if (picture != null)
            {
                batch.Draw(picture, at, null, Color.White, 0.0f, Vector2.Zero, flip ? SpriteEffects.FlipHorizontally : SpriteEffects.None, 0.0f);
            }
            else
            {
                batch.Draw(bandTexture, at, ink);
            }
        }

        private Texture2D BandPicture(string name)
        {
            if (string.IsNullOrWhiteSpace(name))
            {
                return null;
            }

            if (!bandPictures.TryGetValue(name, out Texture2D picture))
            {
                picture = Content.Load<Texture2D>(@"Images\" + name);
                bandPictures[name] = picture;
            }

            return picture;
        }

        private static Texture2D MakeBand(GraphicsDevice device)
        {
            const int Width = 64, Soft = 10;
            Color[] texels = new Color[Width];

            for (int i = 0; i < Width; i++)
            {
                float a = Ease(System.Math.Min(1.0f, System.Math.Min(i, Width - 1 - i) / (float)Soft));
                texels[i] = new Color(a, a, a, a);
            }

            Texture2D band = new Texture2D(device, Width, 1);
            band.SetData(texels);
            return band;
        }
    }
}
