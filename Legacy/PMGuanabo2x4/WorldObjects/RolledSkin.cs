using System;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Services.Presentation;

namespace PMGuanabo2x4
{
    /// <summary>A round body's skin as a texture on a mesh: the unwrapped picture (across it once round, down it end to end) laid on the
    /// half of a tapering cylinder that faces the view, slid round as the body turns and shaded by a light that stays where it is.</summary>
    public sealed class RolledSkin : IDisposable
    {
        /// <summary>Mesh points round the visible half and along the body; the surface is smooth, so the mesh can be coarse.</summary>
        private const int Round = 40, Along = 12;

        /// <summary>The light in the picture, toward its source: the upper left, as every drawing's.</summary>
        private static readonly Vector2 Light = Vector2.Normalize(new Vector2(-0.6f, -0.8f));

        private readonly Texture2D skin;
        private readonly Point picture;
        private readonly Vector2 near, far, across, toward;
        private readonly float nearRadius, farRadius, bulge;
        private readonly VertexPositionColorTexture[] vertices = new VertexPositionColorTexture[(Round + 1) * (Along + 1)];
        private readonly short[] indices = new short[Round * Along * 6];
        private readonly float[] angles = new float[Round + 1];
        private RenderTarget2D target;
        private BasicEffect effect;
        private int density;
        private float drawnTurn = float.NaN;

        /// <param name="axis">Near end's middle, its radius, far end's middle, its radius, in the body's picture pixels; a seventh, how much wider it is halfway (a barrel's belly).</param>
        /// <param name="round">Two picture directions: across the body (its east side) and toward the view (its top); defaults suit a body lying into the depth.</param>
        public RolledSkin(Texture2D skin, Point picture, float[] axis, float[] round)
        {
            this.skin = skin;
            this.picture = picture;
            near = new Vector2(axis[0], axis[1]);
            nearRadius = axis[2];
            far = new Vector2(axis[3], axis[4]);
            farRadius = axis[5];
            bulge = axis.Length > 6 ? axis[6] : 0.0f;
            across = round != null && round.Length == 4 ? new Vector2(round[0], round[1]) : Vector2.UnitX;
            toward = round != null && round.Length == 4 ? new Vector2(round[2], round[3]) : -Vector2.UnitY;

            for (int a = 0; a <= Round; a++)
            {
                angles[a] = MathHelper.Lerp(-MathHelper.PiOver2, MathHelper.PiOver2, a / (float)Round);
            }

            //--- Where each point lies and how lit it is never changes; only where on the skin it reads does, as the body turns.
            for (int s = 0; s <= Along; s++)
            {
                float t = s / (float)Along;
                Vector2 middle = Vector2.Lerp(near, far, t);
                float r = MathHelper.Lerp(nearRadius, farRadius, t) + (bulge * (float)Math.Sin(Math.PI * t));
                for (int a = 0; a <= Round; a++)
                {
                    float phi = angles[a];
                    Vector2 normal = (across * (float)Math.Sin(phi)) + (toward * (float)Math.Cos(phi));
                    Vector2 at = middle + (normal * r);
                    vertices[(s * (Round + 1)) + a] = new VertexPositionColorTexture(new Vector3(at, 0.0f), Shade(phi, normal), new Vector2(0.0f, 1.0f - t));
                }
            }

            int i = 0;
            for (int s = 0; s < Along; s++)
            {
                for (int a = 0; a < Round; a++)
                {
                    short p = (short)((s * (Round + 1)) + a);
                    short q = (short)(p + Round + 1);
                    indices[i++] = p;
                    indices[i++] = (short)(p + 1);
                    indices[i++] = q;
                    indices[i++] = (short)(p + 1);
                    indices[i++] = (short)(q + 1);
                    indices[i++] = q;
                }
            }
        }

        /// <summary>The picture to draw over the body, its size the body's times Density; null until first rendered.</summary>
        public Texture2D Picture => target;

        /// <summary>How many of its pixels to one of the body's picture.</summary>
        public int Density => Math.Max(1, density);

        /// <summary>Soft light round the body: the side toward the light near the paper, the far side and both edges going dark, no hard terminator.</summary>
        private static Color Shade(float phi, Vector2 normal)
        {
            float lit = Math.Max(0.0f, Vector2.Dot(normal, Light));
            float edge = (float)Math.Cos(phi);
            float v = (0.38f + (0.62f * lit)) * (0.72f + (0.28f * (float)Math.Sqrt(edge)));
            return new Color(v, v, v, 1.0f);
        }

        /// <summary>Lays the skin on the mesh, turned by turn (radians, as the body's end turns), into its own target.</summary>
        public void Render(GraphicsDevice device, float turn)
        {
            int want = Math.Clamp((int)Math.Ceiling(VirtualScreen.Density), 1, 3);
            if (target == null || density != want)
            {
                target?.Dispose();
                density = want;
                target = new RenderTarget2D(device, picture.X * density, picture.Y * density);
                drawnTurn = float.NaN;
            }

            if (turn == drawnTurn)
            {
                return;
            }

            drawnTurn = turn;
            //--- The skin's material at angle psi on the body shows at psi + turn: rolling east, the top runs east.
            float slide = turn / MathHelper.TwoPi;
            for (int s = 0; s <= Along; s++)
            {
                for (int a = 0; a <= Round; a++)
                {
                    int k = (s * (Round + 1)) + a;
                    vertices[k].TextureCoordinate.X = (angles[a] / MathHelper.TwoPi) - slide;
                }
            }

            device.SetRenderTarget(target);
            device.Clear(Color.Transparent);
            device.BlendState = BlendState.AlphaBlend;
            device.RasterizerState = RasterizerState.CullNone;
            device.DepthStencilState = DepthStencilState.None;
            effect ??= new BasicEffect(device) { TextureEnabled = true, VertexColorEnabled = true, LightingEnabled = false };
            effect.Texture = skin;
            effect.World = Matrix.CreateScale(density);
            effect.View = Matrix.Identity;
            effect.Projection = Matrix.CreateOrthographicOffCenter(0, target.Width, target.Height, 0, 0, 1);

            foreach (EffectPass pass in effect.CurrentTechnique.Passes)
            {
                pass.Apply();
                device.SamplerStates[0] = SamplerState.LinearWrap;
                device.DrawUserIndexedPrimitives(PrimitiveType.TriangleList, vertices, 0, vertices.Length, indices, 0, indices.Length / 3);
            }
        }

        public void Dispose()
        {
            target?.Dispose();
            effect?.Dispose();
        }
    }
}
