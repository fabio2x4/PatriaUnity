using System;
using System.Collections.Generic;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Services.Presentation;

namespace PMGuanabo2x4.Creatures
{
    /// <summary>
    /// A small lamp built in 3D and lit each frame into its own picture: turned about the upright toward its pool, tilted down at it, skinned
    /// in hatched tin (BP1751TINSKIN) and drawn with a dark contour, its lens an ellipse that glows brighter the more it faces the view.
    /// Its parts are solids of turning round its axis, laid out from its pivot (0) toward its lens (+): L12's linterna sorda, L7's arc lamp.
    /// </summary>
    public sealed class LampModel : IDisposable
    {
        /// <summary>A solid round the axis from y0 to y1, its radius r0 to r1 (Across: a rod across it, radius r0, r1 out each side); Cap
        /// closes its y0 end, Front its y1 end; Ink darkens it.</summary>
        private struct Part
        {
            public float Y0, Y1, R0, R1;
            public bool Cap, Front, Across;
            public float Ink;
        }

        /// <summary>A point of its mesh: where, its normal, its ink (how dark that part's tin is), where on the skin.</summary>
        private struct LampVertex : IVertexType
        {
            public Vector3 Position;
            public Vector3 Normal;
            public Color Color;
            public Vector2 Uv;

            public static readonly VertexDeclaration Declaration = new VertexDeclaration(
                new VertexElement(0, VertexElementFormat.Vector3, VertexElementUsage.Position, 0),
                new VertexElement(12, VertexElementFormat.Vector3, VertexElementUsage.Normal, 0),
                new VertexElement(24, VertexElementFormat.Color, VertexElementUsage.Color, 0),
                new VertexElement(28, VertexElementFormat.Vector2, VertexElementUsage.TextureCoordinate, 0));

            public LampVertex(Vector3 position, Vector3 normal, float ink, Vector2 uv)
            {
                Position = position;
                Normal = normal;
                Color = new Color(new Vector3(ink));
                Uv = uv;
            }

            VertexDeclaration IVertexType.VertexDeclaration => Declaration;
        }

        /// <summary>The light in the view, toward its source: the upper left, a little toward the eye, as every drawing's.</summary>
        private static readonly Vector3 Light = Vector3.Normalize(new Vector3(-0.55f, -0.7f, 0.6f));

        private const int Sides = 20;
        private const float Contour = 1.1f;

        private readonly List<Part> parts = new List<Part>();
        private readonly Texture2D skin;
        private readonly Vector3 tin;
        private readonly Color glow;
        private float lensY, lensR, reach;
        private RenderTarget2D target;
        private BasicEffect effect;
        private int density;
        private Vector3 drawnAxis = new Vector3(float.NaN);
        private readonly List<LampVertex> body = new List<LampVertex>();
        private readonly List<LampVertex> lens = new List<LampVertex>();
        private Vector3 axis = Vector3.UnitY;
        private LampVertex[] scratch = new LampVertex[0];

        private LampModel(Texture2D skin, Vector3 tin, Color glow)
        {
            this.skin = skin;
            this.tin = tin;
            this.glow = glow;
        }

        /// <summary>L12's linterna sorda, hung by its bail at the pivot: a chimney, a conical hood, the tin drum, the bull's-eye at LensAt.</summary>
        public static LampModel Lantern(Texture2D skin, Color glow, float lensAt)
        {
            var m = new LampModel(skin, new Vector3(0.46f, 0.4f, 0.32f), glow);
            m.Add(-2.0f, 2.0f, 1.4f, 5.0f, across: true, ink: 0.3f);
            m.Add(1.5f, 7.0f, 2.6f, 2.6f, cap: true, ink: 0.5f);
            m.Add(7.0f, 13.0f, 3.5f, 9.0f, cap: true);
            m.Add(13.0f, lensAt - 5.0f, 8.5f, 8.5f);
            m.Add(15.0f, 17.0f, 9.2f, 9.2f, ink: 0.45f);
            m.Add(lensAt - 10.0f, lensAt - 8.0f, 9.2f, 9.2f, ink: 0.45f);
            m.Add(lensAt - 5.0f, lensAt - 0.5f, 8.5f, 7.0f, front: true, ink: 0.55f);
            m.lensY = lensAt;
            m.lensR = 5.8f;
            m.reach = lensAt + 6.0f;
            return m;
        }

        /// <summary>L7's arc lamp on its trunnion at the pivot: a vented cap behind, the drum ribbed twice, the rim, the lens at LensAt.</summary>
        public static LampModel ArcLamp(Texture2D skin, Color glow, float lensAt)
        {
            var m = new LampModel(skin, new Vector3(0.92f, 0.92f, 0.95f), glow);
            m.Add(-25.0f, -15.0f, 10.0f, 16.0f, cap: true, ink: 0.6f);
            m.Add(-15.0f, lensAt - 9.0f, 19.0f, 19.0f);
            m.Add(-2.0f, 2.0f, 20.5f, 20.5f, ink: 0.6f);
            m.Add(24.0f, 27.0f, 20.5f, 20.5f, ink: 0.6f);
            m.Add(-3.0f, 3.0f, 3.0f, 27.0f, across: true, ink: 0.35f);
            m.Add(lensAt - 9.0f, lensAt + 1.0f, 24.0f, 24.0f, cap: true, front: true, ink: 0.75f);
            m.lensY = lensAt + 1.5f;
            m.lensR = 20.0f;
            m.reach = Math.Max(30.0f, lensAt + 4.0f);
            return m;
        }

        private void Add(float y0, float y1, float r0, float r1, bool cap = false, bool front = false, bool across = false, float ink = 1.0f)
        {
            parts.Add(new Part { Y0 = y0, Y1 = y1, R0 = r0, R1 = r1, Cap = cap, Front = front, Across = across, Ink = ink });
        }

        /// <summary>True once it has been rendered: until then the flat head is drawn.</summary>
        public bool Ready => target != null && !float.IsNaN(drawnAxis.X);

        /// <summary>Where its lens is in the view, from its pivot, for the axis last rendered: where its beam starts.</summary>
        public Vector2 LensFrom(Vector2 pivot)
        {
            return pivot + (new Vector2(axis.X, axis.Y) * lensY);
        }

        /// <summary>The axis toward a pool along (in the view) that lies depth toward the eye: turned about the upright, tilted down.</summary>
        public static Vector3 Aim(Vector2 along, float depth)
        {
            Vector3 d = new Vector3(along.X, along.Y, Math.Max(1.0f, depth));
            d.Normalize();
            return d;
        }

        /// <summary>Lays it lit along that axis into its own picture, before the frame's sprite batch begins; the same axis is not drawn twice.</summary>
        /// <returns>True when it drew, and so changed the device's render target.</returns>
        public bool Render(GraphicsDevice device, Vector3 toward)
        {
            int want = Math.Clamp((int)Math.Ceiling(VirtualScreen.Density), 1, 3);
            int side = (int)Math.Ceiling(2.0f * (reach + 6.0f));
            if (target == null || density != want)
            {
                target?.Dispose();
                density = want;
                target = new RenderTarget2D(device, side * density, side * density, false, SurfaceFormat.Color, DepthFormat.Depth24);
                drawnAxis = new Vector3(float.NaN);
            }

            //--- A turn too small to see (about a sixth of a degree) is not drawn again.
            if (Vector3.DistanceSquared(toward, drawnAxis) < 1e-5f)
            {
                return false;
            }

            drawnAxis = toward;
            axis = toward;
            Build(toward);

            float half = side / 2.0f;
            device.SetRenderTarget(target);
            device.Clear(ClearOptions.Target | ClearOptions.DepthBuffer, Color.Transparent, 1.0f, 0);
            device.BlendState = BlendState.Opaque;
            device.RasterizerState = RasterizerState.CullNone;
            device.DepthStencilState = DepthStencilState.Default;
            effect ??= new BasicEffect(device) { PreferPerPixelLighting = true, VertexColorEnabled = true };
            effect.World = Matrix.Identity;
            effect.View = Matrix.Identity;
            effect.Projection = Matrix.CreateOrthographicOffCenter(-half, half, half, -half, -200.0f, 200.0f);

            effect.TextureEnabled = true;
            effect.Texture = skin;
            effect.LightingEnabled = true;
            effect.DiffuseColor = tin;
            effect.AmbientLightColor = new Vector3(0.5f);
            effect.EmissiveColor = Vector3.Zero;
            effect.SpecularColor = Vector3.Zero;
            effect.DirectionalLight0.Enabled = true;
            effect.DirectionalLight0.Direction = -Light;
            effect.DirectionalLight0.DiffuseColor = new Vector3(0.75f);
            effect.DirectionalLight0.SpecularColor = Vector3.Zero;
            effect.DirectionalLight1.Enabled = false;
            effect.DirectionalLight2.Enabled = false;
            Draw(device, body);

            //--- The lens glows on its own, brighter the more it faces the eye.
            effect.TextureEnabled = false;
            effect.LightingEnabled = false;
            float facing = MathHelper.Clamp(toward.Z, 0.0f, 1.0f);
            effect.DiffuseColor = glow.ToVector3() * MathHelper.Lerp(0.55f, 1.05f, facing);
            Draw(device, lens);
            return true;
        }

        private void Draw(GraphicsDevice device, List<LampVertex> list)
        {
            if (list.Count < 3)
            {
                return;
            }

            if (scratch.Length < list.Count)
            {
                scratch = new LampVertex[list.Count];
            }

            list.CopyTo(scratch);
            foreach (EffectPass pass in effect.CurrentTechnique.Passes)
            {
                pass.Apply();
                device.SamplerStates[0] = SamplerState.LinearWrap;
                device.DrawUserPrimitives(PrimitiveType.TriangleList, scratch, 0, list.Count / 3);
            }
        }

        /// <summary>Draws its picture with its pivot at pivot: its contour first, just behind, then itself.</summary>
        public void Draw(SpriteBatch batch, Vector2 pivot, float depth)
        {
            if (target == null)
            {
                return;
            }

            Vector2 middle = new Vector2(target.Width / 2.0f, target.Height / 2.0f);
            float scale = 1.0f / density;
            for (int i = 0; i < 8; i++)
            {
                float a = i * MathHelper.PiOver4;
                Vector2 off = new Vector2((float)Math.Cos(a), (float)Math.Sin(a)) * Contour;
                batch.Draw(target, pivot + off, null, new Color(24, 20, 16), 0.0f, middle, scale, SpriteEffects.None, Depths.Link(depth + 0.0001f, i));
            }

            batch.Draw(target, pivot, null, Color.White, 0.0f, middle, scale, SpriteEffects.None, depth);
        }

        /// <summary>Every part's triangles turned to the axis: its frame has the axis down it, its across level, its third toward the eye.</summary>
        private void Build(Vector3 toward)
        {
            body.Clear();
            lens.Clear();
            Vector3 y = toward;
            Vector3 x = Vector3.Cross(Vector3.UnitY, y);
            x = x.LengthSquared() < 1e-6f ? Vector3.UnitX : Vector3.Normalize(x);
            Vector3 z = Vector3.Cross(x, y);
            if (z.Z < 0.0f)
            {
                z = -z;
            }

            Vector3 At(float px, float py, float pz) => (x * px) + (y * py) + (z * pz);

            foreach (Part p in parts)
            {
                if (p.Across)
                {
                    Rod(At, p, x, y, z);
                    continue;
                }

                float slope = (p.R0 - p.R1) / Math.Max(0.01f, p.Y1 - p.Y0);
                for (int s = 0; s < Sides; s++)
                {
                    float a0 = MathHelper.TwoPi * s / Sides, a1 = MathHelper.TwoPi * (s + 1) / Sides;
                    Vector3 Side(float a, float py, float r) => At(r * (float)Math.Cos(a), py, r * (float)Math.Sin(a));
                    Vector3 Normal(float a) => Vector3.Normalize(At((float)Math.Cos(a), slope, (float)Math.Sin(a)));
                    float u0 = (float)s / Sides, u1 = (float)(s + 1) / Sides;
                    float v0 = (p.Y0 + 30.0f) / 64.0f, v1 = (p.Y1 + 30.0f) / 64.0f;
                    Quad(body, p.Ink,
                        Side(a0, p.Y0, p.R0), Normal(a0), new Vector2(u0, v0),
                        Side(a1, p.Y0, p.R0), Normal(a1), new Vector2(u1, v0),
                        Side(a1, p.Y1, p.R1), Normal(a1), new Vector2(u1, v1),
                        Side(a0, p.Y1, p.R1), Normal(a0), new Vector2(u0, v1));

                    if (p.Cap)
                    {
                        Fan(body, p.Ink * 0.85f, At(0, p.Y0, 0), Side(a0, p.Y0, p.R0), Side(a1, p.Y0, p.R0), -y);
                    }

                    if (p.Front)
                    {
                        Fan(body, p.Ink * 0.8f, At(0, p.Y1, 0), Side(a0, p.Y1, p.R1), Side(a1, p.Y1, p.R1), y);
                    }
                }
            }

            //--- The lens: a disc a hair in front of its rim, so it is never lost in it.
            for (int s = 0; s < Sides; s++)
            {
                float a0 = MathHelper.TwoPi * s / Sides, a1 = MathHelper.TwoPi * (s + 1) / Sides;
                Vector3 c = At(0, lensY + 0.3f, 0);
                lens.Add(new LampVertex(c, y, 1.0f, Vector2.Zero));
                lens.Add(new LampVertex(At(lensR * (float)Math.Cos(a0), lensY + 0.3f, lensR * (float)Math.Sin(a0)), y, 0.8f, Vector2.Zero));
                lens.Add(new LampVertex(At(lensR * (float)Math.Cos(a1), lensY + 0.3f, lensR * (float)Math.Sin(a1)), y, 0.8f, Vector2.Zero));
            }
        }

        /// <summary>A rod across the axis at its level (a bail, a trunnion's pins): along x, its radius R0, out to R1 each side.</summary>
        private void Rod(Func<float, float, float, Vector3> at, Part p, Vector3 x, Vector3 y, Vector3 z)
        {
            float r = p.R0, half = p.R1;
            float mid = (p.Y0 + p.Y1) * 0.5f;
            for (int s = 0; s < 8; s++)
            {
                float a0 = MathHelper.TwoPi * s / 8, a1 = MathHelper.TwoPi * (s + 1) / 8;
                Vector3 n0 = (y * (float)Math.Cos(a0)) + (z * (float)Math.Sin(a0)), n1 = (y * (float)Math.Cos(a1)) + (z * (float)Math.Sin(a1));
                Vector3 c = at(0, mid, 0);
                Quad(body, p.Ink,
                    c - (x * half) + (n0 * r), n0, new Vector2(0.05f, 0.1f),
                    c + (x * half) + (n0 * r), n0, new Vector2(0.3f, 0.1f),
                    c + (x * half) + (n1 * r), n1, new Vector2(0.3f, 0.15f),
                    c - (x * half) + (n1 * r), n1, new Vector2(0.05f, 0.15f));
            }
        }

        private static void Quad(List<LampVertex> list, float ink, Vector3 a, Vector3 na, Vector2 ua, Vector3 b, Vector3 nb, Vector2 ub,
            Vector3 c, Vector3 nc, Vector2 uc, Vector3 d, Vector3 nd, Vector2 ud)
        {
            list.Add(new LampVertex(a, na, ink, ua));
            list.Add(new LampVertex(b, nb, ink, ub));
            list.Add(new LampVertex(c, nc, ink, uc));
            list.Add(new LampVertex(a, na, ink, ua));
            list.Add(new LampVertex(c, nc, ink, uc));
            list.Add(new LampVertex(d, nd, ink, ud));
        }

        private static void Fan(List<LampVertex> list, float ink, Vector3 c, Vector3 a, Vector3 b, Vector3 n)
        {
            list.Add(new LampVertex(c, n, ink, new Vector2(0.5f, 0.5f)));
            list.Add(new LampVertex(a, n, ink, new Vector2(0.45f, 0.4f)));
            list.Add(new LampVertex(b, n, ink, new Vector2(0.55f, 0.4f)));
        }

        public void Dispose()
        {
            target?.Dispose();
            effect?.Dispose();
        }
    }
}
