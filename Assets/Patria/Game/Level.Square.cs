using System;
using System.Collections.Generic;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Models;

namespace PMGuanabo2x4
{
    /// <summary>
    /// The square before L2's church as a plane in 3D (PLAN.md Step 2): the numbers the game and the host share. The host draws the ground and the
    /// church as faces seen by an eye that goes with the view; here is where that eye stands, and how far what stands on the ground moves with it.
    ///
    /// The lens is church.py's: a point (X, Y, Z toward the eye) is seen at X + f (X - eye X), Y + f (Y - eye Y), f = Z / (Distance - Z), so his own
    /// line, Z 0, is never moved and nothing he touches is either. The eye stands Offset west of the view's middle: there a line into the ground
    /// has the very slant the flags are drawn with (oblique.RUN), so in the view's middle the ground is the drawing, stroke for stroke.
    /// </summary>
    public static class SquareStage
    {
        /// <summary>His line on the square, church.py's GROUND.</summary>
        public const float Line = 660.0f;

        /// <summary>church.py's lens: its distance from his line, and the eye's height over the ground.</summary>
        public const float Distance = 1600.0f;
        public const float EyeOver = 588.260870f;

        /// <summary>How far west of the view's middle the eye stands, and the slant that gives a line into the ground: px across for each px down.</summary>
        public const float Offset = 1230.0f;
        public const float Run = Offset / EyeOver;

        /// <summary>The view's middle over which the plane comes on, in the street, and goes, inside the church, where the floor is still flat.</summary>
        private const float On0 = 6300.0f, On1 = 7100.0f, Off0 = 9475.0f, Off1 = 9700.0f;

        /// <summary>With the nave in 3D too the floor inside has its own lens, so the square keeps its depth until its last strip is out of the view.</summary>
        private const float NaveOff = 550.0f;

        /// <summary>Set by a host that can draw it; false leaves every picture as the MonoGame game draws it.</summary>
        public static bool Hosted;

        /// <summary>How much of the plane's depth is on this frame, 0 to 1, and the view's middle in world x.</summary>
        public static float Share { get; private set; }
        public static float Middle { get; private set; }

        /// <summary>His figure this frame, alone on clear, for the shadow; and the square of the world it covers.</summary>
        public static RenderTarget2D Cast;
        public static Vector2 CastAt;
        public const float CastSize = 360.0f;
        public const int CastPixels = 540;

        /// <summary>One of the people or the birds this frame, alone in a cell of Crowd, for its shadow.</summary>
        public struct Caster
        {
            /// <summary>Its square of the world as it is seen: corner and side.</summary>
            public Vector2 At;
            public float Size;

            /// <summary>The world y, as it is seen, of the ground it stands on or flies over: how far back from his line it is.</summary>
            public float Foot;

            /// <summary>Its cell of Crowd, in pixels, and how dark its shadow is beside his.</summary>
            public Rectangle Cell;
            public float Dark;
        }

        /// <summary>Everyone else who casts a shadow on the square this frame, and the target their figures are drawn in.</summary>
        public static readonly List<Caster> Casters = new List<Caster>();
        public static RenderTarget2D Crowd;
        public const int CrowdWidth = 1536, CrowdHeight = 480;

        /// <summary>A thing that stands on the square and casts a shadow, thrown from its own picture: the lamps, the palm, the gargoyle.</summary>
        public struct Stander
        {
            public Texture2D Picture;

            /// <summary>The point of the picture, in its pixels, it is held and turned by; where in the world as seen that is; its scale and turn.</summary>
            public Vector2 Pivot;
            public Vector2 At;
            public float Scale;
            public float Turn;
            public bool Flipped;

            /// <summary>As a Caster's: the world y, as seen, of the ground at its depth.</summary>
            public float Foot;
        }

        /// <summary>What stands on the square and can be seen, or its shadow can, this frame.</summary>
        public static readonly List<Stander> Standers = new List<Stander>();

        /// <summary>The gargoyle, seen or not: it never moves, so the host prints its shadow on the church's wall once. No Picture when there is none.</summary>
        public static Stander Statue;

        /// <summary>The world y the square's ground ends at, where the houses' fronts rise.</summary>
        public const float Back = 494.0f;

        /// <summary>The church's front is drawn whole, its door still boarded: nothing of the ground behind it can be seen.</summary>
        public static bool Shut;

        /// <summary>Told once Cast, Casters and Crowd hold the frame's figures and before the frame itself is begun: the host readies their shadows then.</summary>
        public static Action FiguresDrawn;

        internal static void Step(bool here, float middle)
        {
            Middle = middle;
            float off = NaveStage.Hosted ? NaveOff : 0.0f;
            Share = Hosted && here ? Ease((middle - On0) / (On1 - On0)) * (1.0f - Ease((middle - Off0 - off) / (Off1 - Off0))) : 0.0f;
        }

        private static float Ease(float t)
        {
            t = MathHelper.Clamp(t, 0.0f, 1.0f);
            return t * t * (3.0f - (2.0f * t));
        }

        /// <summary>How far something standing on the ground at (x, y), as the flat picture has it, is moved to stay on its own flag.</summary>
        public static float Slide(float x, float y)
        {
            float down = y - Line;
            return Share * (x - (Run * down) - Middle) * down / EyeOver;
        }
    }

    /// <summary>The square's plane in the level: who stands on it, and his figure for the shadow.</summary>
    public partial class Level
    {
        /// <summary>Pictures that stand on the square's flags back from his line, by Id, with the world y their foot stands at.</summary>
        private static readonly (string Id, float Foot)[] OnSquare = { (SquareGargoyle, 582.0f), (SquarePalm, 512.0f) };

        private const string SquareGargoyle = "the gargoyle";

        /// <summary>The palm at the square's back, behind the people (0.145-0.1475): flat, none of them ever stood where it is; on the plane they pass before it.</summary>
        private const string SquarePalm = "square palm";
        private const float SquarePalmDepth = 0.148f;

        private const string SquareGround = "the square ground";

        /// <summary>The pieces of ground on the plane, with their treads, by how their Ids begin.</summary>
        private static readonly string[] SquareGrounds = { "the second street ground", SquareGround, "the church ground 0" };

        private const string SquareLamps = "square lamp";

        /// <summary>The street's things close in front before the church, a lamp among them.</summary>
        private const string SquareStreet = "church street front";

        /// <summary>The lamps on the flags are drawn over the ground and the palm, behind the people; and the row of their picture their foot is at.</summary>
        private const float SquareLampDepth = 0.1479f;
        private const float LampFoot = 317.0f;
        private const string SquareChurch = "the church front";

        /// <summary>Its near jamb, over him as he goes in: hidden until the door is open.</summary>
        private const string SquareJamb = "the church front near";

        /// <summary>The furthest a picture is moved or, for the church, reaches west of its flat picture, with the view drawn back: kept drawn that much sooner.</summary>
        private const int SquareReach = 380;

        private bool? hasSquare;

        /// <summary>True while a figure is drawn for its shadow: no contact blot in it.</summary>
        public bool Casting { get; private set; }

        private bool HasSquare
        {
            get
            {
                hasSquare ??= StillObjects.Exists(s => s.Id == SquareGround);
                return hasSquare.Value;
            }
        }

        /// <summary>Once a frame, the camera settled and nothing drawn yet. Drawing only: nothing simulated reads any of it.</summary>
        private void StepSquare(GameTime gameTime)
        {
            SquareStage.Step(HasSquare, cameraPosition + (viewport.Width * 0.5f));
            SquareStage.Casters.Clear();
            SquareStage.Standers.Clear();
            SquareStage.Statue = default;

            if (!SquareStage.Hosted || !HasSquare)
            {
                return;
            }

            StillObject church = StillObjects.Find(s => s.Id == SquareChurch), jamb = StillObjects.Find(s => s.Id == SquareJamb);
            SquareStage.Shut = SquareStage.Share >= 1.0f && church != null && jamb != null && jamb.Hidden && church.SideCut == null && !church.SideGone && church.Presence >= 1.0f;

            foreach ((string id, float foot) in OnSquare)
            {
                StillObject still = StillObjects.Find(s => s.Id == id);

                if (still != null)
                {
                    still.Slide = SquareStage.Slide(still.PictureRectangle.Center.X, foot);

                    if (id == SquarePalm)
                    {
                        still.DrawDepth = SquarePalmDepth;
                    }
                    else if (id == SquareGargoyle)
                    {
                        //--- It stands on the eye's side of the church's front, which in 3D passes behind it.
                        still.DrawDepth = church != null ? church.DrawDepth - (Depths.Slot * 0.5f) : still.DrawDepth;
                    }

                    AddStander(still, foot);
                }
            }

            for (int i = 0; i < depthProps.Count; i++)
            {
                DepthProp prop = depthProps[i];

                if (prop.Id == null || !prop.Lit)
                {
                    continue;
                }

                if (prop.Id.StartsWith(SquareLamps, StringComparison.Ordinal))
                {
                    Vector2 foot = prop.Position + (new Vector2(prop.Picture.Width * 0.5f, LampFoot) * prop.Scale);
                    prop.Slide = SquareStage.Share > 0.0f ? SquareStage.Slide(foot.X, foot.Y) : (float?)null;
                    prop.DrawAt = SquareLampDepth - (i * Depths.Tie);
                    AddStander(prop, foot.Y);
                }
                else if (prop.Id.StartsWith(SquareStreet, StringComparison.Ordinal))
                {
                    //--- Nearer than his line, it stands where its Depth is the lens's; its foot is under the frame.
                    AddStander(prop, SquareStage.Line + ((prop.Depth - 1.0f) * SquareStage.EyeOver));
                }
            }

            if (SquareStage.Share > 0.0f)
            {
                RenderTargetBinding[] previous = GraphicsDevice.GetRenderTargets();
                Casting = true;
                DrawCast(gameTime);
                DrawCrowd();
                SquareStage.FiguresDrawn?.Invoke();
                Casting = false;

                if (previous.Length > 0)
                {
                    GraphicsDevice.SetRenderTargets(previous);
                }
                else
                {
                    GraphicsDevice.SetRenderTarget(null);
                }
            }
        }

        private void AddStander(StillObject still, float foot)
        {
            Texture2D picture = still.Picture;
            float scale = still.PictureScale;
            Rectangle at = still.PictureRectangle;
            var stander = new SquareStage.Stander
            {
                Picture = picture,
                Pivot = new Vector2(picture.Width * 0.5f, picture.Height),
                At = new Vector2(at.X + still.Slide + (picture.Width * scale * 0.5f), at.Y + (picture.Height * scale)),
                Scale = scale,
                Turn = still.Bend != null ? Breeze.Turn(still.Bend, Breeze.Seed(new Vector2(at.X, at.Y))) : 0.0f,
                Foot = foot,
            };

            if (still.Id == SquareGargoyle)
            {
                SquareStage.Statue = stander;
            }

            if (still.Presence > 0.0f && !still.SideGone)
            {
                AddStander(stander);
            }
        }

        private void AddStander(DepthProp prop, float foot)
        {
            if (prop.SideGone)
            {
                return;
            }

            Rectangle at = prop.Apparent(CameraVector);
            AddStander(new SquareStage.Stander
            {
                Picture = prop.Picture,
                Pivot = new Vector2(prop.Picture.Width * 0.5f, prop.Picture.Height),
                At = new Vector2(at.X + (prop.Picture.Width * prop.Scale * 0.5f), at.Y + (prop.Picture.Height * prop.Scale)),
                Scale = prop.Scale,
                Flipped = prop.Flipped,
                Foot = foot,
            });
        }

        /// <summary>Only those whose shadow the view can see.</summary>
        private void AddStander(SquareStage.Stander stander)
        {
            Rectangle view = ViewWorld;
            float half = stander.Picture.Width * stander.Scale * 0.5f;

            if (SquareStage.Share > 0.0f && stander.At.X - half < view.Right && stander.At.X + half + (CrowdFall * stander.Picture.Height * stander.Scale) > view.Left)
            {
                SquareStage.Standers.Add(stander);
            }
        }

        /// <summary>Keeps on what the plane brings into view before its flat picture would be.</summary>
        private void ActivateSquare(Rectangle view)
        {
            if (SquareStage.Share <= 0.0f && NaveStage.Share <= 0.0f)
            {
                return;
            }

            view.Inflate(SquareReach, 0);

            foreach (StillObject still in StillObjects)
            {
                if (!still.ActiveInScreen && still.Id != null && (still.Id == SquareChurch || OfSquareGround(still.Id) || OfNaveGround(still.Id) || Array.Exists(OnSquare, o => o.Id == still.Id)) && view.Intersects(still.PictureRectangle))
                {
                    still.ActiveInScreen = true;
                    visibleSolids.Add(still);
                }
            }
        }

        private static bool OfSquareGround(string id)
        {
            return id != null && Array.Exists(SquareGrounds, g => id.StartsWith(g, StringComparison.Ordinal));
        }

        /// <summary>Him alone, whatever he holds and wears, in a target of his own: the host lays its outline on the ground and the walls as his shadow.</summary>
        private void DrawCast(GameTime gameTime)
        {
            SquareStage.Cast ??= new RenderTarget2D(GraphicsDevice, SquareStage.CastPixels, SquareStage.CastPixels, false, SurfaceFormat.Color, DepthFormat.None, 0, RenderTargetUsage.PreserveContents);
            Rectangle body = Player.CollisionRectangle;
            SquareStage.CastAt = new Vector2(body.Center.X, body.Center.Y) - new Vector2(SquareStage.CastSize * 0.5f);
            GraphicsDevice.SetRenderTarget(SquareStage.Cast);
            GraphicsDevice.Clear(Color.Transparent);
            float density = SquareStage.CastPixels / SquareStage.CastSize;
            spriteBatch.Begin(SpriteSortMode.Deferred, BlendState.AlphaBlend, null, null, null, null,
                Matrix.CreateTranslation(-SquareStage.CastAt.X, -SquareStage.CastAt.Y, 0.0f) * Matrix.CreateScale(density, density, 1.0f));
            Player.Draw(gameTime, spriteBatch);
            spriteBatch.End();
        }

        /// <summary>How far to the right a shadow falls for each px of height (the host's light, 1.3), a little over.</summary>
        private const float CrowdFall = 1.4f;

        private int crowdX, crowdY, crowdRow;

        /// <summary>The people and the birds, each alone in a cell of one target. The host throws each from where it stands.</summary>
        private void DrawCrowd()
        {
            crowdX = crowdY = crowdRow = 0;

            foreach (Creatures.Creature creature in creatures)
            {
                if (creature.Present)
                {
                    creature.DrawCasts(spriteBatch);
                }
            }
        }

        /// <summary>
        /// Opens a cell for one figure, to be drawn as it always is and closed with EndCaster: false when it is out of reach or there is no room left.
        /// At and size are its square of the world as seen, foot the world y of the ground under it.
        /// </summary>
        internal bool BeginCaster(Vector2 at, float size, float foot, float dark)
        {
            const float density = SquareStage.CastPixels / SquareStage.CastSize;
            int side = (int)Math.Ceiling(size * density);

            //--- Only a shadow the view can see: at the church's door the GPU has nothing to spare for the rest.
            Rectangle view = ViewWorld;

            if (dark <= 0.0f || at.X > view.Right || at.X + size + (CrowdFall * Math.Max(0.0f, foot - at.Y)) < view.Left)
            {
                return false;
            }

            if (crowdX + side > SquareStage.CrowdWidth)
            {
                crowdX = 0;
                crowdY += crowdRow;
                crowdRow = 0;
            }

            if (crowdY + side > SquareStage.CrowdHeight)
            {
                return false;
            }

            if (SquareStage.Casters.Count == 0)
            {
                SquareStage.Crowd ??= new RenderTarget2D(GraphicsDevice, SquareStage.CrowdWidth, SquareStage.CrowdHeight, false, SurfaceFormat.Color, DepthFormat.None, 0, RenderTargetUsage.PreserveContents);
                GraphicsDevice.SetRenderTarget(SquareStage.Crowd);
                GraphicsDevice.Clear(Color.Transparent);
            }

            var cell = new Rectangle(crowdX, crowdY, side, side);
            crowdX += side;
            crowdRow = Math.Max(crowdRow, side);
            SquareStage.Casters.Add(new SquareStage.Caster { At = at, Size = size, Foot = foot, Cell = cell, Dark = dark });
            float scale = side / size;
            spriteBatch.Begin(SpriteSortMode.Deferred, BlendState.AlphaBlend, null, null, null, null,
                Matrix.CreateTranslation(-at.X, -at.Y, 0.0f) * Matrix.CreateScale(scale, scale, 1.0f) * Matrix.CreateTranslation(cell.X, cell.Y, 0.0f));
            return true;
        }

        internal void EndCaster()
        {
            spriteBatch.End();
        }
    }
}
