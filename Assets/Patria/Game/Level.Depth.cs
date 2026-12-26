using System;
using System.Collections.Generic;
using System.Linq;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Models;

namespace PMGuanabo2x4
{
    /// <summary>Depth around the line he walks: scenery behind it and in front of it, and the near lip of the ground over his feet.</summary>
    public partial class Level
    {
        //--- Kept out of the solids: scenery never collides, so it has no business in the broadphase.
        private readonly List<DepthProp> depthProps = new List<DepthProp>();

        //--- One white cut-out per picture used behind, made once, for laying the haze on in its shape.
        private readonly Dictionary<Texture2D, Texture2D> silhouettes = new Dictionary<Texture2D, Texture2D>();

        /// <summary>Behind props draw behind the terrain band (0.14), creatures, plates and treads, the furthest deepest.</summary>
        private const float BehindNear = 0.150f;
        private const float BehindFar = 0.195f;

        /// <summary>The far half of every tread: behind creatures (0.145–0.1475) and plates (0.1485), before the behind props.</summary>
        private const float TreadDepth = 0.1492f;

        private Vector2 CameraVector { get { return new Vector2(cameraPosition, ParallaxY); } }

        /// <summary>The view's left, its top as depth props slide against it, and the zoom: written beside a --shot (tools/shots/cuts.py).</summary>
        public string ShotCamera { get { return FormattableString.Invariant($"{cameraPosition:F1} {ParallaxY:F1} {zoom:F3}"); } }

        private void AddDepthProp(StillObjectModel model, Texture2D texture)
        {
            bool behind = model.Depth > 0.0f && model.Depth < 1.0f && !model.Tread;
            Color? hazeInk = string.IsNullOrWhiteSpace(model.HazeColor) ? (Color?)null : ParseHaze(model.HazeColor);
            Color? tint = string.IsNullOrWhiteSpace(model.Tint) ? (Color?)null : ParseHaze(model.Tint);
            bool paled = model.Depth > 1.0f && model.Fade.HasValue && model.Fade.Value > 0.0f;
            DepthProp prop = new DepthProp(texture, behind || paled ? SilhouetteOf(texture) : null, model, hazeInk, tint);

            if (!string.IsNullOrWhiteSpace(model.SpinsAfter))
            {
                Events.Subscribe(model.SpinsAfter, () => prop.SpinStarted = true);
                prop.SpinStarted = Events.HasFired(model.SpinsAfter);
            }

            if (model.Tall && !string.IsNullOrWhiteSpace(model.Foot))
            {
                prop.Foot = TexturesRepository.FirstOrDefault(t => t.Name == model.Foot);
                prop.FootSilhouette = behind && prop.Foot != null ? SilhouetteOf(prop.Foot) : null;
            }

            if (!string.IsNullOrWhiteSpace(model.FrontTexture))
            {
                prop.Front = TexturesRepository.FirstOrDefault(t => t.Name == model.FrontTexture);
            }

            //--- Nearest last, so the front pass, which draws in list order, lays the nearer over the further.
            //--- After every prop of its own depth: List.Sort is not stable, and it put two at one depth in any order.
            int at = depthProps.Count;

            while (at > 0 && depthProps[at - 1].Depth > prop.Depth)
            {
                at--;
            }

            depthProps.Insert(at, prop);
        }

        /// <summary>Puts each tread laid over a picture just in front of that picture, between it and whatever the file lists after it.</summary>
        private void PlaceTreadsOverGround()
        {
            for (int i = 0; i < depthProps.Count; i++)
            {
                DepthProp prop = depthProps[i];

                if (prop.Over == null)
                {
                    continue;
                }

                StillObject ground = StillObjects.FirstOrDefault(s => s.Id == prop.Over);
                prop.OverDepth = ground != null ? ground.DrawDepth - Depths.Tie : -1.0f;

                if (ground == null && Game2x4.Trace != null)
                {
                    Game2x4.Trace.WriteLine("    tread " + prop.Id + " is over " + prop.Over + ", which is not in the chapter");
                }
            }
        }

        /// <summary>
        /// Gives every solid, every prop behind the line and every tread a depth no other has (Depths.cs).
        /// Treads all asked for TreadDepth, and each runs ten pixels under the next, so where two met
        /// they swapped back and forth as the sort pleased. Now the later in the file lies over the earlier.
        /// </summary>
        private void SettleDepths()
        {
            DepthLedger ledger = new DepthLedger();

            for (int i = 0; i < StillObjects.Count; i++)
            {
                StillObject solid = StillObjects[i];
                ledger.Ask(solid.DrawDepth, solid.Id ?? solid.Intent.ToString(), d => solid.DrawDepth = d);
            }

            for (int i = 0; i < depthProps.Count; i++)
            {
                DepthProp prop = depthProps[i];

                if (prop.InFront)
                {
                    continue;
                }

                //--- A tread is the path itself: behind what stands on it (creatures, plates), in front of all scenery behind.
                float want = prop.OverDepth >= 0.0f ? prop.OverDepth
                    : prop.Depth == 1.0f ? (prop.Tall ? TreadDepth - 0.0001f : TreadDepth)
                    : BehindDepth(prop.Depth);
                ledger.Ask(want, prop.Id, d => prop.DrawAt = d);
            }

            for (int i = 0; i < falls.Count; i++)
            {
                FallsObject fall = falls[i];

                if (!fall.Front)
                {
                    ledger.Ask(FallWants(fall), fall.Id, d => fall.DrawAt = d, FallsObject.Span);
                }
            }

            ledger.Settle(Game2x4.Trace);
        }

        /// <summary>The haze being drawn this frame, a span's colour eased in.</summary>
        public Color HazeNow { get { return haze; } }

        /// <summary>The draw depth inside the world batch of something behind the line at that depth.</summary>
        public float BehindDepth(float depth)
        {
            return MathHelper.Clamp(BehindNear + ((1.0f - depth) * 0.045f), BehindNear, BehindFar);
        }

        internal Texture2D SilhouetteOf(Texture2D texture)
        {
            Texture2D cut;

            if (silhouettes.TryGetValue(texture, out cut))
            {
                return cut;
            }

            Color[] pixels = new Color[texture.Width * texture.Height];
            texture.GetData(pixels);

            //--- Premultiplied white: every channel is the coverage.
            for (int i = 0; i < pixels.Length; i++)
            {
                byte a = pixels[i].A;
                pixels[i] = new Color(a, a, a, a);
            }

            cut = new Texture2D(GraphicsDevice, texture.Width, texture.Height);
            cut.SetData(pixels);
            silhouettes[texture] = cut;
            return cut;
        }

        private void UpdateDepthProps(float elapsed)
        {
            DepthProp.ViewWidth = viewport.Width;
            DepthProp.ViewHeight = viewport.Height;
            Rectangle seen = ViewWorld;
            DepthProp.ViewTop = seen.Top;
            DepthProp.ViewBottom = seen.Bottom;
            DepthProp.Clock += elapsed;
            DepthProp.Wind = dust != null ? dust.Gust : 1.0f + (0.35f * (float)System.Math.Sin(DepthProp.Clock * 0.55f));
            Rectangle body = Player.CollisionRectangle;

            for (int i = 0; i < depthProps.Count; i++)
            {
                depthProps[i].Update(elapsed, CameraVector, body);
            }
        }

        private bool DepthPropOnScreen(DepthProp prop)
        {
            Rectangle view = ViewWorld;
            view.Inflate((SquareStage.Share > 0.0f && (prop.Slide.HasValue || OfSquareGround(prop.Id))) || OfNaveGround(prop.Id) ? SquareReach : 64, 64);
            return prop.Bounds(CameraVector).Intersects(view);
        }

        /// <summary>Inside the world batch: behind the terrain, the furthest deepest, each at a depth of its own.</summary>
        private void DrawBehindProps(SpriteBatch spriteBatch)
        {
            for (int i = 0; i < depthProps.Count; i++)
            {
                DepthProp prop = depthProps[i];

                if (prop.InFront || !DepthPropOnScreen(prop))
                {
                    continue;
                }

                //--- Its own depth, settled at load (SettleDepths).
                prop.Draw(spriteBatch, CameraVector, prop.DrawAt, haze, HazeStrengthNow);
                LightFrom(prop);
            }
        }

        /// <summary>A lamp among the scenery lifts the night round it.</summary>
        private void LightFrom(DepthProp prop)
        {
            if (prop.Light(CameraVector, out Vector2 at, out float radius, out float strength))
            {
                AddGlow(at, radius, strength);
            }
        }

        /// <summary>The near lip of each piece of ground, over his feet and under everything nearer.</summary>
        private void DrawFrontPlates(SpriteBatch spriteBatch)
        {
            //--- Water seen at a slant: the near half of its surface and its near face, over him.
            for (int i = 0; i < waters.Count; i++)
            {
                if (waters[i].Plane && waters[i].Visible)
                {
                    waters[i].DrawPlaneFront(spriteBatch);
                }
            }

            for (int i = 0; i < StillObjects.Count; i++)
            {
                StillObject solid = StillObjects[i];

                if (solid.FrontPlate != null && solid.ActiveInScreen && solid.Visible)
                {
                    solid.DrawFront(spriteBatch);
                }
            }

            DrawFallsInFront(spriteBatch);

            //--- A tread's lip, at the same place as its far half.
            for (int i = 0; i < depthProps.Count; i++)
            {
                if (depthProps[i].Front != null && DepthPropOnScreen(depthProps[i]))
                {
                    depthProps[i].DrawFront(spriteBatch, CameraVector);
                }
            }

            DrawLipSeams(spriteBatch);
        }

        /// <summary>In front of everything in the world, in list order, which is nearest last.</summary>
        private void DrawFrontProps(SpriteBatch spriteBatch)
        {
            for (int i = 0; i < depthProps.Count; i++)
            {
                if (depthProps[i].InFront && DepthPropOnScreen(depthProps[i]))
                {
                    depthProps[i].Draw(spriteBatch, CameraVector, 0.0f, haze, 0.0f);
                    LightFrom(depthProps[i]);
                }
            }
        }

        private void DisposeSilhouettes()
        {
            foreach (Texture2D cut in silhouettes.Values)
            {
                cut.Dispose();
            }

            silhouettes.Clear();
        }
    }
}
