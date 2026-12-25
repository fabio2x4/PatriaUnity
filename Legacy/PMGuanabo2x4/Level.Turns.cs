using System;
using System.Collections.Generic;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;

namespace PMGuanabo2x4
{
    /// <summary>Fronts drawn in perspective, seen again from where the view is: each picture is laid on a mesh whose points slide by their
    /// depth on the face, so the front turns as the view passes it, as Inside's do, from the one drawing.</summary>
    public partial class Level
    {
        private List<TurnModel> turns = new List<TurnModel>();

        /// <summary>Picture pixels between the mesh's points; the slide is smooth, so the mesh can be coarse.</summary>
        private const int TurnStep = 24;

        /// <summary>How far a picture may slide each way, in its own pixels: its target is this much wider on each side.</summary>
        private const int TurnMargin = 448;

        private sealed class Turned
        {
            public RenderTarget2D Target;
            public float[] Depth;
            public int Columns, Rows;
            public VertexPositionTexture[] Vertices;
            public short[] Indices;
            public int PictureWidth, PictureHeight;
        }

        private readonly Dictionary<StillObject, Turned> turned = new Dictionary<StillObject, Turned>();
        private BasicEffect turnEffect;

        /// <summary>Lays each turned picture on its mesh in a target of its own, slid for the view's middle this frame; the still draws that.</summary>
        private void WarpTurned()
        {
            if (turns.Count == 0)
            {
                return;
            }

            float middle = cameraPosition + (viewport.Width * 0.5f);
            RenderTargetBinding[] previous = null;

            foreach (StillObject still in StillObjects)
            {
                if (still.TurnId == null)
                {
                    continue;
                }

                TurnModel turn = turns.Find(t => t.Id == still.TurnId);
                still.Warped = null;

                if (turn == null || !still.ActiveInScreen || still.SideGone || still.Presence <= 0.0f || still.Picture == null)
                {
                    continue;
                }

                Turned mesh = MeshFor(still, turn);
                float slide = turn.Strength * (middle - turn.Rest) / still.PictureScale;

                for (int i = 0; i < mesh.Vertices.Length; i++)
                {
                    int c = i % mesh.Columns;
                    float px = Math.Min(c * TurnStep, mesh.PictureWidth);
                    float dx = MathHelper.Clamp(slide * mesh.Depth[i], -TurnMargin, TurnMargin);
                    mesh.Vertices[i].Position.X = TurnMargin + px + dx;
                }

                previous ??= GraphicsDevice.GetRenderTargets();
                GraphicsDevice.SetRenderTarget(mesh.Target);
                GraphicsDevice.Clear(Color.Transparent);
                GraphicsDevice.BlendState = BlendState.AlphaBlend;
                GraphicsDevice.SamplerStates[0] = SamplerState.LinearClamp;
                GraphicsDevice.RasterizerState = RasterizerState.CullNone;
                GraphicsDevice.DepthStencilState = DepthStencilState.None;
                turnEffect ??= new BasicEffect(GraphicsDevice) { TextureEnabled = true, VertexColorEnabled = false, LightingEnabled = false };
                turnEffect.Texture = still.Picture;
                turnEffect.World = Matrix.Identity;
                turnEffect.View = Matrix.Identity;
                turnEffect.Projection = Matrix.CreateOrthographicOffCenter(0, mesh.Target.Width, mesh.Target.Height, 0, 0, 1);

                foreach (EffectPass pass in turnEffect.CurrentTechnique.Passes)
                {
                    pass.Apply();
                    GraphicsDevice.DrawUserIndexedPrimitives(PrimitiveType.TriangleList, mesh.Vertices, 0, mesh.Vertices.Length, mesh.Indices, 0, mesh.Indices.Length / 3);
                }

                still.Warped = mesh.Target;
                still.WarpMargin = TurnMargin;
            }

            if (previous == null)
            {
                return;
            }

            if (previous.Length > 0)
            {
                GraphicsDevice.SetRenderTargets(previous);
            }
            else
            {
                GraphicsDevice.SetRenderTarget(null);
            }
        }

        /// <summary>The mesh over a still's picture, with each point's slide for a unit of the view's travel; made once per picture size.</summary>
        private Turned MeshFor(StillObject still, TurnModel turn)
        {
            Texture2D picture = still.Picture;

            if (turned.TryGetValue(still, out Turned made) && made.PictureWidth == picture.Width && made.PictureHeight == picture.Height)
            {
                return made;
            }

            made?.Target.Dispose();
            int columns = ((picture.Width + TurnStep - 1) / TurnStep) + 1;
            int rows = ((picture.Height + TurnStep - 1) / TurnStep) + 1;
            Turned mesh = new Turned
            {
                Columns = columns,
                Rows = rows,
                PictureWidth = picture.Width,
                PictureHeight = picture.Height,
                Depth = new float[columns * rows],
                Vertices = new VertexPositionTexture[columns * rows],
                Indices = new short[(columns - 1) * (rows - 1) * 6],
                Target = new RenderTarget2D(GraphicsDevice, picture.Width + (2 * TurnMargin), picture.Height),
            };

            for (int r = 0; r < rows; r++)
            {
                for (int c = 0; c < columns; c++)
                {
                    float px = Math.Min(c * TurnStep, picture.Width);
                    float py = Math.Min(r * TurnStep, picture.Height);
                    int i = (r * columns) + c;
                    Vector2 world = still.Position + (new Vector2(px, py) * still.PictureScale);
                    mesh.Depth[i] = TurnDepth(turn, world);
                    mesh.Vertices[i] = new VertexPositionTexture(new Vector3(TurnMargin + px, py, 0.0f), new Vector2(px / picture.Width, py / picture.Height));
                }
            }

            int k = 0;

            for (int r = 0; r < rows - 1; r++)
            {
                for (int c = 0; c < columns - 1; c++)
                {
                    short a = (short)((r * columns) + c);
                    short b = (short)(a + 1);
                    short d = (short)(a + columns);
                    short e = (short)(d + 1);
                    mesh.Indices[k++] = a;
                    mesh.Indices[k++] = b;
                    mesh.Indices[k++] = d;
                    mesh.Indices[k++] = b;
                    mesh.Indices[k++] = e;
                    mesh.Indices[k++] = d;
                }
            }

            turned[still] = mesh;
            return mesh;
        }

        /// <summary>How far a world point of the face slides for a unit of the view's travel, by the lens it was drawn with (church.py's
        /// _camera): the point is taken back onto the face, its depth found, and 1 - anchor depth / its depth is its slide; 0 at the anchor,
        /// toward 1 far off, below 0 nearer than it.</summary>
        private static float TurnDepth(TurnModel turn, Vector2 world)
        {
            double f = turn.Lens[0];
            double th = MathHelper.ToRadians(turn.Lens[1]);
            double ph = MathHelper.ToRadians(turn.Lens[2]);
            double eye = turn.Lens[3];
            double st = Math.Sin(th), ct = Math.Cos(th), sp = Math.Sin(ph), cp = Math.Cos(ph);

            //--- The lens's picture plane: x right, y up, by the anchor's foot (s 0, v 0) and a unit up from it.
            double Zc(double s, double y) => (y * sp) + ((f - (s * st)) * cp);
            double Yi(double s, double y) => f * ((y * cp) - ((f - (s * st)) * sp)) / Zc(s, y);
            double x0 = 0.0;
            double y0 = Yi(0.0, -eye);
            double k = 1.0 / (Yi(0.0, 1.0 - eye) - y0);
            double ix = x0 + ((world.X - turn.Anchor.X) / k);
            double iy = y0 + ((turn.Anchor.Y - world.Y) / k);

            double a11 = (-ix * cp * st) - (f * ct), a12 = ix * sp, b1 = -ix * cp * f;
            double a21 = (-iy * cp * st) - (f * sp * st), a22 = (iy * sp) - (f * cp), b2 = (-iy * cp * f) - (f * f * sp);
            double det = (a11 * a22) - (a12 * a21);

            if (Math.Abs(det) < 1e-9)
            {
                return 0.0f;
            }

            double sAt = ((b1 * a22) - (a12 * b2)) / det;
            double yAt = ((a11 * b2) - (a21 * b1)) / det;
            double zc = Zc(sAt, yAt);

            //--- Behind the lens, or nearly: nothing of a drawn front is, but keep it still rather than throw it.
            return zc <= 1.0 ? 0.0f : (float)(1.0 - (Zc(0.0, -eye) / zc));
        }
    }
}
