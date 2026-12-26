using System;
using System.Collections.Generic;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;

namespace PMGuanabo2x4
{
    /// <summary>
    /// The nave of L2's church as a room in 3D (PLAN.md Step 2): the numbers the game and the host (Nave3D) share. Its lens is the square's seen from
    /// lower down: the eye stands before the view's middle, 1600 from his line and 254 over the floor, so the floor's drawn far edge is the
    /// foot of the arcade and the ceiling comes over him. A point (X, Y, Z toward the eye) is seen at X + f (X - Middle), Y + f (Y - eye Y),
    /// f = Z / (Distance - Z): his own line, Z 0, is never moved. The wall of the threshold parts it from the square, so the two eyes never meet.
    /// </summary>
    public static class NaveStage
    {
        public const float Line = 660.0f;
        public const float Distance = 1600.0f;
        public const float Eye = 254.0f;

        /// <summary>The view's middle over which the floor goes flat again, out on the roofs past the east wall: before the waterfront's own ground comes in.</summary>
        private const float Off0 = 18900.0f, Off1 = 19300.0f;

        /// <summary>Set by a host that can draw it; false leaves every picture as the MonoGame game draws it.</summary>
        public static bool Hosted;

        /// <summary>The room can be seen this frame; and, on past it, how much of the floor's depth is on, 0 to 1.</summary>
        public static bool On { get; private set; }
        public static float Share { get; private set; }

        /// <summary>The view's middle, the world the frame shows, and between which world x, as seen, the inside is drawn.</summary>
        public static float Middle { get; private set; }
        public static Rectangle View { get; private set; }
        public static float From { get; private set; }
        public const float To = 18484.0f;

        /// <summary>The moon, breathing as thin cloud goes over it.</summary>
        public static float Moon { get; private set; }

        /// <summary>Drawn over the view where the room goes in the order of things: the host draws the room in its place.</summary>
        public static Texture2D Room;

        /// <summary>True while what is drawn stands on his line inside, where the moon can fall on it.</summary>
        public static bool Lit;

        /// <summary>Everything on his line this frame, him too, alone on clear, for its shadow on the floor; and the corner of the world it is kept from.</summary>
        public static RenderTarget2D Figures;
        public static Vector2 FiguresAt;
        public const float FiguresWide = 1536.0f, FiguresHigh = 288.0f, FiguresDensity = 1.25f;

        /// <summary>Told once Figures holds the frame's figures and before the frame is begun.</summary>
        public static Action FiguresDrawn;

        /// <summary>A window the moon comes through: its middle and half its width, on the arcade's wall. Set by the host.</summary>
        public struct Opening
        {
            public Vector3 At;
            public float Half;
        }

        public static readonly List<Opening> Openings = new List<Opening>();

        /// <summary>The way the moon's light goes: so far east and down for each px toward the eye.</summary>
        public static Vector2 Fall = new Vector2(0.8f, 0.8f);

        /// <summary>The choir loft's deck: its height and its east edge. Under it the moon comes only between the boards. Set by the host.</summary>
        public static float DeckY = float.MaxValue, DeckEast;

        /// <summary>How far back what fell in the nave and the tribune go (tools/nave.py DEEP).</summary>
        public const float Deep = 300.0f;

        internal static void Step(bool inside, float from, float middle, Rectangle view, float moon)
        {
            Middle = middle;
            View = view;
            From = from;
            Moon = moon;
            On = Hosted && inside && view.Right > from && view.Left < To;
            float t = MathHelper.Clamp((middle - Off0) / (Off1 - Off0), 0.0f, 1.0f);
            Share = Hosted && inside ? 1.0f - (t * t * (3.0f - (2.0f * t))) : 0.0f;
        }

        /// <summary>Where a point of the room is seen, in the world's own pixels.</summary>
        public static Vector2 Seen(Vector3 p)
        {
            float f = p.Z / (Distance - p.Z);
            return new Vector2(p.X + (f * (p.X - Middle)), p.Y + (f * (p.Y - (Line - Eye))));
        }

        /// <summary>How far something standing on the floor at (x, y), as the flat picture has it, is moved to stay on its own flag.</summary>
        public static float Slide(float x, float y)
        {
            return Share * (x - Middle) * (y - Line) / Eye;
        }
    }

    /// <summary>The nave in the level: when it is there, and what stands on his line in it, for the moon's shadows.</summary>
    public partial class Level
    {
        private const string NaveDoor = "the church west door";
        private const string NaveGround = "the church ground";

        /// <summary>The bust stands back from his line: its foot's world y.</summary>
        private const string NaveBust = "the bust in the corner";
        private const float NaveBustFoot = 624.0f;

        /// <summary>How far behind his line what has depth in the host's room is: its near side, its far side, and how far apart it is looked at (Nave3D.BuildFallen, DrawPews, DrawBell).</summary>
        private static bool DeepInNave(string id, out float near, out float far, out float step)
        {
            near = 0.0f;
            far = NaveStage.Deep;
            step = 75.0f;

            if (id == "the fallen ceiling" || id == "the tribune" || id == "the fallen roof")
            {
                return true;
            }

            step = 45.0f;
            far = 90.0f;

            if (id != null && id.StartsWith("benches", StringComparison.Ordinal))
            {
                return true;
            }

            near = 21.0f;
            far = 111.0f;
            return id == "the fallen bell";
        }

        private bool? hasNave;

        private bool HasNave
        {
            get
            {
                hasNave ??= HasSquare && FindThreshold(NaveDoor) != null;
                return hasNave.Value;
            }
        }

        /// <summary>A piece of the nave's floor while it is laid back: its far edge comes into view before its flat picture would.</summary>
        private static bool OfNaveGround(string id)
        {
            return NaveStage.Share > 0.0f && id != null && id.StartsWith(NaveGround, StringComparison.Ordinal);
        }

        /// <summary>Once a frame, the camera settled and nothing drawn yet. Drawing only: nothing simulated reads any of it.</summary>
        private void StepNave(GameTime gameTime)
        {
            bool inside = false;
            float from = 0.0f;

            if (NaveStage.Hosted && HasNave)
            {
                float[] side = SideOf(null, NaveDoor, out bool gone);
                inside = !gone;
                from = side != null ? side[0] : 0.0f;
            }

            NaveStage.Step(inside, from, cameraPosition + (viewport.Width * 0.5f), ViewWorld, 0.88f + (0.12f * (float)Math.Sin(lightClock * 0.35f)));

            if (!NaveStage.Hosted || !HasNave)
            {
                return;
            }

            StillObject bust = StillObjects.Find(s => s.Id == NaveBust);

            if (bust != null)
            {
                bust.Slide = NaveStage.On ? NaveStage.Slide(bust.PictureRectangle.Center.X, NaveBustFoot) : 0.0f;
            }

            if (!NaveStage.On)
            {
                return;
            }

            RenderTargetBinding[] previous = GraphicsDevice.GetRenderTargets();
            Casting = true;
            DrawNaveFigures(gameTime);
            Casting = false;
            NaveStage.FiguresDrawn?.Invoke();

            if (previous.Length > 0)
            {
                GraphicsDevice.SetRenderTargets(previous);
            }
            else
            {
                GraphicsDevice.SetRenderTarget(null);
            }
        }

        /// <summary>
        /// Him and the things on his line in one target. They all stand on one plane, so the host finds every shadow by one look along the moon's
        /// light from the floor to that plane: no figure is thrown by itself, and two that cross are no darker than one.
        /// </summary>
        private void DrawNaveFigures(GameTime gameTime)
        {
            const float density = NaveStage.FiguresDensity;
            NaveStage.Figures ??= new RenderTarget2D(GraphicsDevice, (int)(NaveStage.FiguresWide * density), (int)(NaveStage.FiguresHigh * density), false, SurfaceFormat.Color, DepthFormat.None, 0, RenderTargetUsage.PreserveContents);
            //--- On whole pixels of its own, so an edge does not crawl as the view goes.
            NaveStage.FiguresAt = new Vector2((float)Math.Floor((NaveStage.Middle - (NaveStage.FiguresWide * 0.5f)) * density) / density, NaveStage.Line - NaveStage.FiguresHigh);
            GraphicsDevice.SetRenderTarget(NaveStage.Figures);
            GraphicsDevice.Clear(Color.Transparent);
            spriteBatch.Begin(SpriteSortMode.Deferred, BlendState.AlphaBlend, null, null, null, null,
                Matrix.CreateTranslation(-NaveStage.FiguresAt.X, -NaveStage.FiguresAt.Y, 0.0f) * Matrix.CreateScale(density, density, 1.0f));

            foreach (StillObject still in StillObjects)
            {
                if (still.ActiveInScreen && still.Visible && !still.SideGone && CastsInNave(still))
                {
                    if (!DeepInNave(still.Id, out float near, out float far, out float step))
                    {
                        still.Draw(gameTime, spriteBatch);
                    }
                    else
                    {
                        //--- Deep behind his line, it stops the moon there too: the light that would have come through its depth falls so far on along its way.
                        spriteBatch.End();

                        for (float back = near; back <= far; back += step)
                        {
                            spriteBatch.Begin(SpriteSortMode.Deferred, BlendState.AlphaBlend, null, null, null, null,
                                Matrix.CreateTranslation((NaveStage.Fall.X * back) - NaveStage.FiguresAt.X, (NaveStage.Fall.Y * back) - NaveStage.FiguresAt.Y, 0.0f) * Matrix.CreateScale(density, density, 1.0f));
                            still.Draw(gameTime, spriteBatch);
                            spriteBatch.End();
                        }

                        spriteBatch.Begin(SpriteSortMode.Deferred, BlendState.AlphaBlend, null, null, null, null,
                            Matrix.CreateTranslation(-NaveStage.FiguresAt.X, -NaveStage.FiguresAt.Y, 0.0f) * Matrix.CreateScale(density, density, 1.0f));
                    }
                }
            }

            Player.Draw(gameTime, spriteBatch);
            spriteBatch.End();
        }

        /// <summary>Things standing or hung on his line: not the ground, the walls, the bust (behind him) or the webs, too fine to throw a shadow.</summary>
        private static bool CastsInNave(StillObject still)
        {
            Rectangle at = still.PictureRectangle;
            return still.Outside == null && still.Id != NaveBust && at.Bottom > NaveStage.Line - NaveStage.FiguresHigh && at.X >= NaveStage.From - 200.0f && at.Right < NaveStage.To
                && (still.Id == null || (!still.Id.StartsWith(NaveGround, StringComparison.Ordinal) && still.Id.IndexOf("web", StringComparison.OrdinalIgnoreCase) < 0));
        }

        /// <summary>The room, where its flat layers and shafts were in the order of things, and the dust turning in the moon's beams.</summary>
        private void DrawNave(Matrix cameraTransform)
        {
            if (NaveStage.Room == null)
            {
                NaveStage.Room = new Texture2D(GraphicsDevice, 1, 1) { Name = "NAVE" };
                NaveStage.Room.SetData(new[] { Color.White });
            }

            spriteBatch.Begin(SpriteSortMode.Deferred, BlendState.AlphaBlend, SamplerState.LinearClamp, null, null, null, cameraTransform);
            spriteBatch.Draw(NaveStage.Room, NaveStage.View, Color.White);
            spriteBatch.End();

            glow ??= MakeGlow(GraphicsDevice);
            spriteBatch.Begin(SpriteSortMode.Deferred, LightPlate.Add, SamplerState.LinearClamp, null, null, null, cameraTransform);

            for (int i = 0; i < NaveStage.Openings.Count; i++)
            {
                DrawNaveDust(NaveStage.Openings[i], i);
            }

            spriteBatch.End();
        }

        private const int NaveMotes = 26;

        private void DrawNaveDust(NaveStage.Opening opening, int seed)
        {
            Vector2 seen = NaveStage.Seen(opening.At);

            if (seen.X > NaveStage.View.Right + 200.0f || seen.X < NaveStage.View.Left - 900.0f)
            {
                return;
            }

            for (int k = 0; k < NaveMotes; k++)
            {
                int id = k + (seed * 53);
                float life = (lightClock * (0.02f + (0.03f * Chance(id, 1)))) + Chance(id, 2);
                life -= (float)Math.Floor(life);
                float along = life * -opening.At.Z;
                float side = (Chance(id, 3) - 0.5f + (0.06f * (float)Math.Sin((lightClock * 0.6f) + (id * 1.7f)))) * opening.Half * 1.6f;
                var mote = new Vector3(opening.At.X + side + (NaveStage.Fall.X * along), opening.At.Y + ((Chance(id, 5) - 0.5f) * 150.0f) + (NaveStage.Fall.Y * along), opening.At.Z + along);
                Vector2 at = NaveStage.Seen(mote);

                if (at.X < NaveStage.From || at.X > NaveStage.To)
                {
                    continue;
                }

                float bright = (float)Math.Sin(life * Math.PI) * (0.5f + (0.5f * (float)Math.Sin((lightClock * (1.0f + Chance(id, 4))) + id)));
                bright *= mote.Y > NaveStage.DeckY && mote.X < NaveStage.DeckEast ? 0.35f : 1.0f;
                spriteBatch.Draw(glow, new Rectangle((int)at.X - 3, (int)at.Y - 3, 6, 6), new Color(200, 210, 234) * (0.6f * Math.Max(0.0f, bright)));
            }
        }
    }
}
