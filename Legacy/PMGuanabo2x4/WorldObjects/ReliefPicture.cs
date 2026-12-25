using System;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Services.Presentation;

namespace PMGuanabo2x4
{
    /// <summary>A picture that turns in the view's plane (a wheel, a rolling ball) lit as a body in relief: a mesh over it whose heights
    /// come from its own shape, a spoke a rounded bar and a ball a dome, shaded by a light that stays at the upper left while it turns.
    /// It is laid unturned, the light turned the other way, so it is drawn just where and how the flat picture was.</summary>
    public sealed class ReliefPicture : IDisposable
    {
        /// <summary>The light in the view, toward its source: the upper left, a little toward the eye, as every drawing's.</summary>
        private static readonly Vector3 Light = Vector3.Normalize(new Vector3(-0.55f, -0.7f, 0.6f));

        /// <summary>Shade in shadow, and what the light adds facing it: the flat face comes out at about the paper's own; a ball's more.</summary>
        private const float Ambient = 0.55f, Diffuse = 0.78f, BallAmbient = 0.48f, BallDiffuse = 0.9f;

        /// <summary>How steep its edges are allowed to turn, so a rim reads round and never as a hard crease.</summary>
        private static readonly float Steepest = (float)Math.Tan(MathHelper.ToRadians(68.0f));

        private readonly Texture2D albedo;
        private VertexBuffer vertices;
        private IndexBuffer indices;
        private int triangles;
        private RenderTarget2D target;
        private BasicEffect effect;
        private int density;
        private float drawnTurn = float.NaN;
        private bool drawnFlip;
        private readonly bool ball;

        /// <param name="albedo">What it looks like without its drawn light; its shape (alpha) gives the relief.</param>
        /// <param name="ball">A round body: its face a dome out to its outline, not a pillow flat in the middle.</param>
        public ReliefPicture(Texture2D albedo, bool ball = false)
        {
            this.albedo = albedo;
            this.ball = ball;
        }

        /// <summary>The picture's albedo: its "Flat" version (its drawn light taken out) when Content has one, else the picture itself.</summary>
        public static Texture2D Albedo(Microsoft.Xna.Framework.Content.ContentManager content, string name, Texture2D picture)
        {
            if (string.IsNullOrWhiteSpace(name) || !Services.ImageFolders.Has(@"Images\" + name + "Flat"))
            {
                return picture;
            }

            return content.Load<Texture2D>(@"Images\" + name + "Flat");
        }

        /// <summary>The lit picture to draw in place of the flat one, its size the flat one's times Density; null until first rendered.</summary>
        public Texture2D Picture => target;

        /// <summary>How many of its pixels to one of the flat picture's.</summary>
        public int Density => Math.Max(1, density);

        /// <summary>Lays it lit for a picture drawn turned by turn (radians, as SpriteBatch turns it) and flipped, into its own target.</summary>
        public void Render(GraphicsDevice device, float turn, bool flip)
        {
            int want = Math.Clamp((int)Math.Ceiling(VirtualScreen.Density), 1, 3);
            if (target == null || density != want)
            {
                target?.Dispose();
                density = want;
                target = new RenderTarget2D(device, albedo.Width * density, albedo.Height * density);
                drawnTurn = float.NaN;
            }

            if (vertices == null)
            {
                Build(device);
            }

            //--- A turn too small to see is not drawn again.
            if (!float.IsNaN(drawnTurn) && drawnFlip == flip && Math.Abs(MathHelper.WrapAngle(turn - drawnTurn)) < 0.004f)
            {
                return;
            }

            drawnTurn = turn;
            drawnFlip = flip;

            //--- The view's light brought into the unturned picture: turned back, and mirrored if the picture is.
            float c = (float)Math.Cos(turn), s = (float)Math.Sin(turn);
            Vector3 light = new Vector3((Light.X * c) + (Light.Y * s), (-Light.X * s) + (Light.Y * c), Light.Z);
            if (flip)
            {
                light.X = -light.X;
            }

            device.SetRenderTarget(target);
            device.Clear(Color.Transparent);
            device.BlendState = BlendState.Opaque;
            device.RasterizerState = RasterizerState.CullNone;
            device.DepthStencilState = DepthStencilState.None;
            effect ??= new BasicEffect(device) { TextureEnabled = true, LightingEnabled = true, PreferPerPixelLighting = true };
            effect.Texture = albedo;
            effect.AmbientLightColor = new Vector3(ball ? BallAmbient : Ambient);
            effect.DiffuseColor = Vector3.One;
            effect.SpecularColor = Vector3.Zero;
            effect.EmissiveColor = Vector3.Zero;
            effect.DirectionalLight0.Enabled = true;
            effect.DirectionalLight0.Direction = -light;
            effect.DirectionalLight0.DiffuseColor = new Vector3(ball ? BallDiffuse : Diffuse);
            effect.DirectionalLight0.SpecularColor = Vector3.Zero;
            effect.DirectionalLight1.Enabled = false;
            effect.DirectionalLight2.Enabled = false;
            effect.World = Matrix.CreateScale(density);
            effect.View = Matrix.Identity;
            effect.Projection = Matrix.CreateOrthographicOffCenter(0, target.Width, target.Height, 0, -1, 1);
            device.SetVertexBuffer(vertices);
            device.Indices = indices;

            foreach (EffectPass pass in effect.CurrentTechnique.Passes)
            {
                pass.Apply();
                device.SamplerStates[0] = SamplerState.LinearClamp;
                device.DrawIndexedPrimitives(PrimitiveType.TriangleList, 0, 0, triangles);
            }

            device.SetVertexBuffer(null);
            device.Indices = null;
        }

        /// <summary>The mesh: a grid over the picture where it is drawn, each point's normal from the relief its shape gives.</summary>
        private void Build(GraphicsDevice device)
        {
            int w = albedo.Width, h = albedo.Height;
            Color[] pixels = new Color[w * h];
            albedo.GetData(pixels);
            float[] mask = new float[w * h];
            for (int i = 0; i < mask.Length; i++)
            {
                mask[i] = pixels[i].A / 255.0f;
            }

            float[] height = Relief(mask, w, h);

            //--- One point every few pixels, fine enough for the light; never past what short indices can count.
            int step = Math.Max(1, (int)Math.Ceiling(Math.Max(w, h) / 170.0f));
            int nx = ((w - 1) / step) + 2, ny = ((h - 1) / step) + 2;
            int[] index = new int[nx * ny];
            float[] gradients = new float[nx * ny * 2];
            float[] magnitudes = new float[nx * ny];
            int inside = 0;

            for (int j = 0; j < ny; j++)
            {
                for (int i = 0; i < nx; i++)
                {
                    int x = Math.Min(w - 1, i * step), y = Math.Min(h - 1, j * step);
                    float gx = (Sample(height, w, h, x + 1, y) - Sample(height, w, h, x - 1, y)) * 0.5f;
                    float gy = (Sample(height, w, h, x, y + 1) - Sample(height, w, h, x, y - 1)) * 0.5f;
                    int k = (j * nx) + i;
                    gradients[k * 2] = gx;
                    gradients[(k * 2) + 1] = gy;
                    magnitudes[k] = mask[(y * w) + x] > 0.05f ? (float)Math.Sqrt((gx * gx) + (gy * gy)) : -1.0f;
                    inside += magnitudes[k] >= 0.0f ? 1 : 0;
                }
            }

            //--- Scaled so its steepest edges (all but the very steepest few) turn to Steepest.
            float[] sorted = Array.FindAll(magnitudes, m => m >= 0.0f);
            Array.Sort(sorted);
            float top = sorted.Length > 0 ? sorted[Math.Min(sorted.Length - 1, (int)(sorted.Length * 0.96f))] : 1.0f;
            float k0 = Steepest / Math.Max(1e-4f, top);

            Func<float, float, Vector3> dome = ball ? Dome(mask, w, h) : null;
            VertexPositionNormalTexture[] points = new VertexPositionNormalTexture[nx * ny];
            for (int j = 0; j < ny; j++)
            {
                for (int i = 0; i < nx; i++)
                {
                    int k = (j * nx) + i;
                    float x = Math.Min(w, i * step), y = Math.Min(h, j * step);
                    Vector3 normal = dome != null ? dome(x, y) : Vector3.Normalize(new Vector3(-gradients[k * 2] * k0, -gradients[(k * 2) + 1] * k0, 1.0f));
                    points[k] = new VertexPositionNormalTexture(new Vector3(x, y, 0.0f), normal, new Vector2(x / w, y / h));
                    index[k] = k;
                }
            }

            //--- Only the cells something is drawn in, so the mesh is no bigger than the picture's shape.
            var list = new System.Collections.Generic.List<short>();
            for (int j = 0; j < ny - 1; j++)
            {
                for (int i = 0; i < nx - 1; i++)
                {
                    int x0 = Math.Min(w - 1, i * step), y0 = Math.Min(h - 1, j * step);
                    int x1 = Math.Min(w - 1, x0 + step), y1 = Math.Min(h - 1, y0 + step);
                    bool any = false;
                    for (int y = y0; y <= y1 && !any; y++)
                    {
                        for (int x = x0; x <= x1 && !any; x++)
                        {
                            any = mask[(y * w) + x] > 0.0f;
                        }
                    }

                    if (!any)
                    {
                        continue;
                    }

                    short p = (short)((j * nx) + i), q = (short)(p + nx);
                    list.Add(p);
                    list.Add((short)(p + 1));
                    list.Add(q);
                    list.Add((short)(p + 1));
                    list.Add((short)(q + 1));
                    list.Add(q);
                }
            }

            vertices = new VertexBuffer(device, typeof(VertexPositionNormalTexture), points.Length, BufferUsage.WriteOnly);
            vertices.SetData(points);
            indices = new IndexBuffer(device, IndexElementSize.SixteenBits, Math.Max(3, list.Count), BufferUsage.WriteOnly);
            indices.SetData(list.Count > 0 ? list.ToArray() : new short[3]);
            triangles = list.Count / 3;
        }

        /// <summary>A round body's normals: a dome over its middle out to its outline, however uneven the outline is.</summary>
        private static Func<float, float, Vector3> Dome(float[] mask, int w, int h)
        {
            double sx = 0, sy = 0, sa = 0;
            for (int y = 0; y < h; y++)
            {
                for (int x = 0; x < w; x++)
                {
                    float a = mask[(y * w) + x];
                    sx += x * a;
                    sy += y * a;
                    sa += a;
                }
            }

            float cx = (float)(sx / Math.Max(1e-3, sa)), cy = (float)(sy / Math.Max(1e-3, sa));

            //--- The outline's reach in each of 360 directions, smoothed so a chip in the edge is no crease.
            float[] reach = new float[360];
            for (int y = 0; y < h; y++)
            {
                for (int x = 0; x < w; x++)
                {
                    if (mask[(y * w) + x] > 0.5f)
                    {
                        float dx = x - cx, dy = y - cy;
                        int bin = Bin(dx, dy);
                        reach[bin] = Math.Max(reach[bin], (float)Math.Sqrt((dx * dx) + (dy * dy)));
                    }
                }
            }

            float[] smooth = new float[360];
            for (int b = 0; b < 360; b++)
            {
                for (int o = -4; o <= 4; o++)
                {
                    smooth[b] += reach[(b + o + 360) % 360] / 9.0f;
                }
            }

            return (x, y) =>
            {
                float dx = x - cx, dy = y - cy;
                float t = Math.Min(0.999f, (float)Math.Sqrt((dx * dx) + (dy * dy)) / Math.Max(1.0f, smooth[Bin(dx, dy)]));
                float angle = (float)Math.Atan2(dy, dx);
                return new Vector3(t * (float)Math.Cos(angle), t * (float)Math.Sin(angle), (float)Math.Sqrt(1.0f - (t * t)));
            };
        }

        private static int Bin(float dx, float dy)
        {
            return ((int)((Math.Atan2(dy, dx) + Math.PI) / (2.0 * Math.PI) * 360.0) + 360) % 360;
        }

        private static float Sample(float[] field, int w, int h, int x, int y)
        {
            return field[(Math.Clamp(y, 0, h - 1) * w) + Math.Clamp(x, 0, w - 1)];
        }

        /// <summary>The relief its shape gives: the shape blurred at every scale up to its own, each weighted by its breadth, so a thin
        /// bar rounds across its width, a broad body domes, and the two meet smoothly where a spoke runs into a hub.</summary>
        private static float[] Relief(float[] mask, int w, int h)
        {
            float[] sum = new float[w * h];
            float limit = Math.Max(w, h) * 0.3f;
            for (float sigma = 1.0f; sigma <= limit; sigma *= 2.0f)
            {
                float[] b = (float[])mask.Clone();
                int r = Math.Max(1, (int)Math.Round(sigma));
                for (int pass = 0; pass < 3; pass++)
                {
                    BoxRows(b, w, h, r);
                    BoxColumns(b, w, h, r);
                }

                for (int i = 0; i < sum.Length; i++)
                {
                    sum[i] += b[i] * sigma;
                }
            }

            return sum;
        }

        private static void BoxRows(float[] f, int w, int h, int r)
        {
            float[] row = new float[w];
            float n = (2 * r) + 1;
            for (int y = 0; y < h; y++)
            {
                int o = y * w;
                float acc = 0.0f;
                for (int x = -r; x <= r; x++)
                {
                    acc += f[o + Math.Clamp(x, 0, w - 1)] * (x < 0 || x >= w ? 0.0f : 1.0f);
                }

                for (int x = 0; x < w; x++)
                {
                    row[x] = acc / n;
                    int add = x + r + 1, drop = x - r;
                    acc += add < w ? f[o + add] : 0.0f;
                    acc -= drop >= 0 ? f[o + drop] : 0.0f;
                }

                Array.Copy(row, 0, f, o, w);
            }
        }

        private static void BoxColumns(float[] f, int w, int h, int r)
        {
            float[] col = new float[h];
            float n = (2 * r) + 1;
            for (int x = 0; x < w; x++)
            {
                float acc = 0.0f;
                for (int y = -r; y <= r; y++)
                {
                    acc += y < 0 || y >= h ? 0.0f : f[(y * w) + x];
                }

                for (int y = 0; y < h; y++)
                {
                    col[y] = acc / n;
                    int add = y + r + 1, drop = y - r;
                    acc += add < h ? f[(add * w) + x] : 0.0f;
                    acc -= drop >= 0 ? f[(drop * w) + x] : 0.0f;
                }

                for (int y = 0; y < h; y++)
                {
                    f[(y * w) + x] = col[y];
                }
            }
        }

        public void Dispose()
        {
            target?.Dispose();
            effect?.Dispose();
            vertices?.Dispose();
            indices?.Dispose();
        }
    }
}
