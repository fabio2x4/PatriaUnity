using System;
using System.Collections.Generic;
using Patria.Xna;
using UnityEngine;
using UnityEngine.Rendering;
using X = Microsoft.Xna.Framework;
using XG = Microsoft.Xna.Framework.Graphics;

namespace Patria.Host
{
    /// <summary>
    /// The XNA layer's draws in Unity: each DrawCall becomes a mesh drawn by a command buffer, run once a frame at Present.
    /// Everything keeps XNA's conventions: rows top first, premultiplied colours, raw (gamma) values, Direct3D's clip depth 0 to 1.
    /// </summary>
    public sealed class UnityGraphics : IGraphicsBackend
    {
        private readonly CommandBuffer commands = new CommandBuffer { name = "Patria" };
        private readonly MaterialPropertyBlock block = new MaterialPropertyBlock();
        private readonly Dictionary<string, Shader> shaders = new Dictionary<string, Shader>();
        private readonly Dictionary<long, Material> materials = new Dictionary<long, Material>();
        private readonly List<Mesh> meshes = new List<Mesh>();
        private readonly List<Vector3> positions = new List<Vector3>();
        private readonly List<Vector3> normals = new List<Vector3>();
        private readonly List<Color32> colours = new List<Color32>();
        private readonly List<Vector2> uvs = new List<Vector2>();
        private readonly List<int> triangles = new List<int>();
        private readonly HashSet<string> warned = new HashSet<string>();
        private int meshesUsed;
        private RenderTexture current;
        private Material clearMaterial;
        private Color? clearing;

        /// <summary>The game's back buffer; the host shows it.</summary>
        public RenderTexture BackBuffer { get; private set; }

        /// <summary>Clip y is flipped where clip +1 lands on the last memory row (OpenGL), so XNA's top row is memory row 0 everywhere; Present flips once to show it.</summary>
        private static float FlipY
        {
            get { return SystemInfo.graphicsUVStartsAtTop ? 1f : -1f; }
        }

        public void TextureCreated(XG.Texture2D texture)
        {
            //--- Made on first use: a render target's depth format is set after its base constructor runs, and most pictures loaded are never drawn.
        }

        public void TextureLoaded(XG.Texture2D texture)
        {
            TextureOf(texture);
        }

        public void TextureChanged(XG.Texture2D texture, X.Rectangle rect)
        {
            if (texture.Native is UnityTexture held)
            {
                held.Dirty = true;
            }
        }

        public void TextureDisposed(XG.Texture2D texture)
        {
            if (texture.Native is UnityTexture held)
            {
                UnityEngine.Object.Destroy(held.Texture);
                texture.Native = null;
            }
            else if (texture.Native is RenderTexture target)
            {
                target.Release();
                UnityEngine.Object.Destroy(target);
                texture.Native = null;
            }
        }

        public void ReadBack(XG.RenderTarget2D target, X.Rectangle rect, X.Color[] into)
        {
            Flush();
            RenderTexture rt = Target(target);
            AsyncGPUReadbackRequest request = AsyncGPUReadback.Request(rt, 0, TextureFormat.RGBA32);
            request.WaitForCompletion();

            if (request.hasError)
            {
                Warn("readback", "A render target could not be read back.");
                return;
            }

            //--- Memory row 0 is XNA's top row on every API (see FlipY), so the rows come back as XNA has them.
            Unity.Collections.NativeArray<Color32> data = request.GetData<Color32>();

            for (int y = 0; y < rect.Height; y++)
            {
                int row = rect.Y + y;
                int from = row * rt.width;

                for (int x = 0; x < rect.Width; x++)
                {
                    Color32 c = data[from + rect.X + x];
                    into[(row * target.Width) + rect.X + x] = new X.Color(c.r, c.g, c.b, c.a);
                }
            }
        }

        public void Clear(XG.RenderTarget2D target, XG.ClearOptions options, X.Vector4 color, float depth, int stencil)
        {
            Bind(Target(target));
            commands.SetViewport(new Rect(0, 0, current.width, current.height));
            commands.DisableScissorRect();

            if ((options & XG.ClearOptions.Target) != 0)
            {
                //--- Held until something is drawn: the game often clears twice, and at 4K each one is eight million pixels.
                clearing = new Color(color.X, color.Y, color.Z, color.W);
            }

            bool depthToo = (options & XG.ClearOptions.DepthBuffer) != 0 || (options & XG.ClearOptions.Stencil) != 0;

            if (depthToo && current.depth > 0)
            {
                commands.ClearRenderTarget(true, false, Color.clear, depth);
            }
        }

        /// <summary>The colour asked for by the last Clear, put down now that the target is about to be drawn on, read or left.</summary>
        private void FinishClear()
        {
            if (clearing == null)
            {
                return;
            }

            Color c = clearing.Value;
            clearing = null;
            commands.SetViewport(new Rect(0, 0, current.width, current.height));
            commands.DisableScissorRect();

            if (Whole(c.r) && Whole(c.g) && Whole(c.b))
            {
                //--- 0 and 1 are the same raw or converted, so the GPU's own fast clear does.
                commands.ClearRenderTarget(false, true, c);
                return;
            }

            //--- Any other colour is a drawn quad: ClearRenderTarget would convert it in a linear project, and XNA's values are raw.
            clearMaterial ??= new Material(Find("Patria/Clear"));
            block.Clear();
            block.SetVector("_ClearColor", c);
            commands.DrawProcedural(Matrix4x4.identity, clearMaterial, 0, MeshTopology.Triangles, 3, 1, block);
        }

        private static bool Whole(float channel)
        {
            return channel == 0f || channel == 1f;
        }

        /// <summary>The host's own drawing into a target of its own, between the game's draws; what is drawn next binds its target again.</summary>
        public void Between(Action<CommandBuffer, Vector4> draw)
        {
            FinishClear();
            draw(commands, ClipValues());
            current = null;
        }

        /// <summary>The host's own drawing in a picture's place (Square3D), into the target already bound; false leaves the picture.</summary>
        public delegate bool Substitution(DrawCall call, Texture picture, CommandBuffer commands, Matrix4x4 matrix, Vector4 xnaClip, RenderTexture target);

        public static Substitution Substitute;

        public void Draw(DrawCall call)
        {
            FinishClear();
            RenderTexture target = Target(call.Target);
            Bind(target);
            X.Rectangle vp = call.Viewport.Bounds;
            commands.SetViewport(Pixels(vp, target));

            if (call.Rasterizer != null && call.Rasterizer.ScissorTestEnable)
            {
                commands.EnableScissorRect(Pixels(call.Scissor, target));
            }
            else
            {
                commands.DisableScissorRect();
            }

            if (Substitute != null && !(call.Texture is XG.RenderTarget2D) && call.Effect is XG.SpriteEffect
                && Substitute(call, TextureOf(call.Texture), commands, MatrixOf(call), ClipValues(), target))
            {
                return;
            }

            Mesh mesh = Build(call);

            if (mesh == null)
            {
                return;
            }

            Material material = MaterialFor(call);
            block.Clear();
            SetValues(call);
            commands.DrawMesh(mesh, Matrix4x4.identity, material, 0, 0, block);
        }

        public void Present()
        {
            Flush();
            meshesUsed = 0;
        }

        /// <summary>Makes the back buffer the window's size; the device's PresentationParameters already hold it.</summary>
        public void ResizeBackBuffer(int width, int height)
        {
            if (BackBuffer != null && BackBuffer.width == width && BackBuffer.height == height)
            {
                return;
            }

            if (BackBuffer != null)
            {
                BackBuffer.Release();
                UnityEngine.Object.Destroy(BackBuffer);
            }

            BackBuffer = MakeTarget(width, height, true, "Patria back buffer");
            current = null;
        }

        private void Flush()
        {
            FinishClear();
            Graphics.ExecuteCommandBuffer(commands);
            commands.Clear();
            current = null;
        }

        private void Bind(RenderTexture target)
        {
            if (target != current)
            {
                FinishClear();
                commands.SetRenderTarget(target);
                current = target;
            }
        }

        private RenderTexture Target(XG.RenderTarget2D target)
        {
            if (target == null)
            {
                return BackBuffer;
            }

            if (!(target.Native is RenderTexture rt))
            {
                rt = MakeTarget(target.Width, target.Height, target.DepthStencilFormat != XG.DepthFormat.None, target.Name ?? "Patria target");
                target.Native = rt;
            }

            return rt;
        }

        private static RenderTexture MakeTarget(int width, int height, bool depth, string name)
        {
            //--- Linear read/write: the bytes are XNA's own, never converted on the way in or out.
            var rt = new RenderTexture(width, height, depth ? 24 : 0, RenderTextureFormat.ARGB32, RenderTextureReadWrite.Linear)
            {
                name = name,
                filterMode = FilterMode.Bilinear,
                wrapMode = TextureWrapMode.Clamp,
            };
            rt.Create();
            return rt;
        }

        /// <summary>
        /// An XNA rectangle as Unity's pixel rectangle. Unity counts a render texture's rows from memory row 0 on every API (it renders
        /// cameras upside down into them on Direct3D for that), and memory row 0 holds XNA's top row here, so y carries over as it is.
        /// </summary>
        private static Rect Pixels(X.Rectangle r, RenderTexture target)
        {
            return new Rect(r.X, r.Y, r.Width, r.Height);
        }

        private Texture TextureOf(XG.Texture texture)
        {
            if (texture is XG.RenderTarget2D target)
            {
                return Target(target);
            }

            return texture is XG.Texture2D picture ? PictureOf(picture) : Texture2D.whiteTexture;
        }

        /// <summary>The GPU's copy of a picture, sent there first when it is new or changed.</summary>
        internal static Texture PictureOf(XG.Texture2D picture)
        {
            if (!(picture.Native is UnityTexture held))
            {
                held = new UnityTexture(picture);
                picture.Native = held;
            }

            if (held.Dirty)
            {
                held.Upload(picture);
            }

            return held.Texture;
        }

        private Mesh Build(DrawCall call)
        {
            positions.Clear();
            normals.Clear();
            colours.Clear();
            uvs.Clear();
            triangles.Clear();
            int first = call.VertexOffset;
            int count = call.VertexCount;

            switch (call.Vertices)
            {
                case XG.VertexPositionColorTexture[] v:
                    for (int i = first; i < first + count; i++)
                    {
                        positions.Add(new Vector3(v[i].Position.X, v[i].Position.Y, v[i].Position.Z));
                        colours.Add(Colour(v[i].Color));
                        uvs.Add(new Vector2(v[i].TextureCoordinate.X, v[i].TextureCoordinate.Y));
                    }

                    break;
                case XG.VertexPositionTexture[] v:
                    for (int i = first; i < first + count; i++)
                    {
                        positions.Add(new Vector3(v[i].Position.X, v[i].Position.Y, v[i].Position.Z));
                        colours.Add(new Color32(255, 255, 255, 255));
                        uvs.Add(new Vector2(v[i].TextureCoordinate.X, v[i].TextureCoordinate.Y));
                    }

                    break;
                case XG.VertexPositionNormalTexture[] v:
                    for (int i = first; i < first + count; i++)
                    {
                        positions.Add(new Vector3(v[i].Position.X, v[i].Position.Y, v[i].Position.Z));
                        normals.Add(new Vector3(v[i].Normal.X, v[i].Normal.Y, v[i].Normal.Z));
                        colours.Add(new Color32(255, 255, 255, 255));
                        uvs.Add(new Vector2(v[i].TextureCoordinate.X, v[i].TextureCoordinate.Y));
                    }

                    break;
                case XG.VertexPositionColor[] v:
                    for (int i = first; i < first + count; i++)
                    {
                        positions.Add(new Vector3(v[i].Position.X, v[i].Position.Y, v[i].Position.Z));
                        colours.Add(Colour(v[i].Color));
                        uvs.Add(Vector2.zero);
                    }

                    break;
                default:
                    Warn("vertex " + call.Vertices?.GetType().Name, "No mesh for vertices of " + call.Vertices?.GetType().Name);
                    return null;
            }

            MeshTopology topology = Indices(call);
            Mesh mesh = NextMesh();
            mesh.indexFormat = positions.Count > 65535 ? IndexFormat.UInt32 : IndexFormat.UInt16;
            mesh.SetVertices(positions);
            mesh.SetColors(colours);
            mesh.SetUVs(0, uvs);

            if (normals.Count == positions.Count)
            {
                mesh.SetNormals(normals);
            }

            mesh.SetIndices(triangles, topology, 0, false);
            mesh.bounds = new Bounds(Vector3.zero, Vector3.one * 1e9f);
            return mesh;
        }

        /// <summary>The draw's indices relative to the vertices taken, strips turned into lists.</summary>
        private MeshTopology Indices(DrawCall call)
        {
            int n = call.PrimitiveCount;
            Func<int, int> at;

            if (call.Indices is short[] s)
            {
                at = i => s[call.IndexOffset + i];
            }
            else if (call.Indices is int[] w)
            {
                at = i => w[call.IndexOffset + i];
            }
            else if (call.Indices is ushort[] u)
            {
                at = i => u[call.IndexOffset + i];
            }
            else
            {
                at = i => i;
            }

            switch (call.Primitive)
            {
                case XG.PrimitiveType.TriangleList:
                    for (int i = 0; i < n * 3; i++)
                    {
                        triangles.Add(at(i));
                    }

                    return MeshTopology.Triangles;
                case XG.PrimitiveType.TriangleStrip:
                    for (int i = 0; i < n; i++)
                    {
                        bool even = (i & 1) == 0;
                        triangles.Add(at(i));
                        triangles.Add(at(even ? i + 1 : i + 2));
                        triangles.Add(at(even ? i + 2 : i + 1));
                    }

                    return MeshTopology.Triangles;
                case XG.PrimitiveType.LineList:
                    for (int i = 0; i < n * 2; i++)
                    {
                        triangles.Add(at(i));
                    }

                    return MeshTopology.Lines;
                default:
                    for (int i = 0; i <= n; i++)
                    {
                        triangles.Add(at(i));
                    }

                    return MeshTopology.LineStrip;
            }
        }

        private Mesh NextMesh()
        {
            if (meshesUsed == meshes.Count)
            {
                var mesh = new Mesh { name = "Patria draw" };
                mesh.MarkDynamic();
                meshes.Add(mesh);
            }

            Mesh next = meshes[meshesUsed++];
            next.Clear();
            return next;
        }

        private static Color32 Colour(X.Color c)
        {
            return new Color32(c.R, c.G, c.B, c.A);
        }

        private Material MaterialFor(DrawCall call)
        {
            string shaderName = ShaderName(call);
            Shader shader = Find(shaderName);
            XG.BlendState blend = call.Blend ?? XG.BlendState.AlphaBlend;
            XG.DepthStencilState depth = call.DepthStencil ?? XG.DepthStencilState.None;
            XG.RasterizerState raster = call.Rasterizer ?? XG.RasterizerState.CullCounterClockwise;
            XG.SamplerState sampler = call.Sampler ?? XG.SamplerState.LinearClamp;
            bool point = sampler.Filter == XG.TextureFilter.Point || sampler.Filter == XG.TextureFilter.PointMipLinear || sampler.Filter == XG.TextureFilter.MinPointMagLinearMipPoint;
            bool wrap = sampler.AddressU == XG.TextureAddressMode.Wrap;

            long key = shaderName.GetHashCode();
            key = (key * 31) + (int)blend.ColorSourceBlend;
            key = (key * 31) + (int)blend.ColorDestinationBlend;
            key = (key * 31) + (int)blend.AlphaSourceBlend;
            key = (key * 31) + (int)blend.AlphaDestinationBlend;
            key = (key * 31) + (int)blend.ColorBlendFunction;
            key = (key * 31) + (int)blend.AlphaBlendFunction;
            key = (key * 31) + (int)blend.ColorWriteChannels;
            key = (key * 31) + (depth.DepthBufferEnable ? 1 : 0) + (depth.DepthBufferWriteEnable ? 2 : 0) + ((int)depth.DepthBufferFunction * 4);
            //--- Sprites are never culled: an unproven winding must not hide the whole frame. BasicEffect's models keep XNA's culling.
            XG.CullMode cull = call.Effect is XG.BasicEffect ? raster.CullMode : XG.CullMode.None;
            key = (key * 31) + (int)cull;
            key = (key * 31) + (point ? 1 : 0) + (wrap ? 2 : 0);

            if (materials.TryGetValue(key, out Material material))
            {
                return material;
            }

            material = new Material(shader) { name = shaderName + " " + key };
            material.SetFloat("_SrcBlend", (float)Blend(blend.ColorSourceBlend));
            material.SetFloat("_DstBlend", (float)Blend(blend.ColorDestinationBlend));
            material.SetFloat("_SrcBlendA", (float)Blend(blend.AlphaSourceBlend));
            material.SetFloat("_DstBlendA", (float)Blend(blend.AlphaDestinationBlend));
            material.SetFloat("_BlendOp", (float)Op(blend.ColorBlendFunction));
            material.SetFloat("_BlendOpA", (float)Op(blend.AlphaBlendFunction));
            material.SetFloat("_ColorMask", (float)Mask(blend.ColorWriteChannels));
            material.SetFloat("_ZWrite", depth.DepthBufferEnable && depth.DepthBufferWriteEnable ? 1f : 0f);
            material.SetFloat("_ZTest", (float)(depth.DepthBufferEnable ? Compare(depth.DepthBufferFunction) : CompareFunction.Always));
            material.SetFloat("_Cull", (float)Cull(cull));

            if (point)
            {
                material.EnableKeyword("PATRIA_POINT");
            }

            if (wrap)
            {
                material.EnableKeyword("PATRIA_WRAP");
            }

            materials[key] = material;
            return material;
        }

        private static string ShaderName(DrawCall call)
        {
            switch (call.Effect)
            {
                case XG.BasicEffect _: return "Patria/Basic";
                case XG.SpriteEffect _: return "Patria/Sprite";
                case null: return "Patria/Sprite";
                default: return "Patria/" + call.Effect.Name;
            }
        }

        private Shader Find(string name)
        {
            if (!shaders.TryGetValue(name, out Shader shader))
            {
                shader = Shader.Find(name);

                if (shader == null)
                {
                    Warn("shader " + name, "No shader " + name + "; drawn as a sprite.");
                    shader = Shader.Find("Patria/Sprite");
                }

                shaders[name] = shader;
            }

            return shader;
        }

        private static Vector4 ClipValues()
        {
            bool reversed = SystemInfo.usesReversedZBuffer;
            bool openGl = SystemInfo.graphicsDeviceType == GraphicsDeviceType.OpenGLCore || SystemInfo.graphicsDeviceType == GraphicsDeviceType.OpenGLES3;
            return new Vector4(FlipY, reversed ? -1f : (openGl ? 2f : 1f), reversed ? 1f : (openGl ? -1f : 0f), 0f);
        }

        private void SetValues(DrawCall call)
        {
            //--- Depth: XNA's 0 near to 1 far, to this device's clip depth; and rows top first.
            block.SetVector("_XnaClip", ClipValues());
            block.SetTexture("_MainTex", TextureOf(call.Texture));

            if (call.Effect is XG.BasicEffect)
            {
                SetBasic(call.Values);
                return;
            }

            block.SetMatrix("_XnaMatrix", MatrixOf(call));

            if (call.VertexValues != null && call.Values != null)
            {
                foreach (KeyValuePair<string, object> pair in call.Values.Values)
                {
                    Set(pair.Key, pair.Value);
                }
            }
        }

        /// <summary>The matrix a sprite's corners are drawn with: the batch's transform and the frame's projection.</summary>
        private static Matrix4x4 MatrixOf(DrawCall call)
        {
            EffectValues vertex = call.VertexValues ?? call.Values;
            return vertex != null && vertex.Values.TryGetValue("MatrixTransform", out object m) && m is X.Matrix matrix ? Unity(matrix) : Matrix4x4.identity;
        }

        private void SetBasic(EffectValues values)
        {
            Dictionary<string, object> v = values.Values;
            X.Matrix world = (X.Matrix)v["World"];
            X.Matrix worldViewProjection = world * (X.Matrix)v["View"] * (X.Matrix)v["Projection"];
            block.SetMatrix("_XnaMatrix", Unity(worldViewProjection));
            block.SetMatrix("_XnaWorld", Unity(world));
            X.Matrix inverse = X.Matrix.Invert(world);
            block.SetMatrix("_XnaWorldInverseTranspose", Unity(X.Matrix.Transpose(inverse)));
            //--- MonoGame's EffectHelpers.SetMaterialColor: ambient folds into emissive when lit, emissive into diffuse when not.
            X.Vector3 diffuse = (X.Vector3)v["DiffuseColor"];
            X.Vector3 emissive = (X.Vector3)v["EmissiveColor"];
            X.Vector3 ambient = (X.Vector3)v["AmbientLightColor"];
            float alpha = (float)v["Alpha"];
            bool lit = (bool)v["LightingEnabled"];
            X.Vector3 shown = lit ? diffuse * alpha : (diffuse + emissive) * alpha;
            block.SetVector("_Diffuse", new Vector4(shown.X, shown.Y, shown.Z, alpha));
            Set("_Emissive", lit ? (emissive + (ambient * diffuse)) * alpha : X.Vector3.Zero);
            Set("_Specular", (X.Vector3)v["SpecularColor"]);
            block.SetFloat("_SpecularPower", (float)v["SpecularPower"]);
            block.SetFloat("_Lighting", (bool)v["LightingEnabled"] ? 1f : 0f);
            block.SetFloat("_Textured", (bool)v["TextureEnabled"] ? 1f : 0f);
            block.SetFloat("_VertexColour", (bool)v["VertexColorEnabled"] ? 1f : 0f);

            if ((bool)v["TextureEnabled"] && v["Texture"] is XG.Texture texture)
            {
                block.SetTexture("_MainTex", TextureOf(texture));
            }

            for (int i = 0; i < 3; i++)
            {
                bool on = (bool)v["Light" + i + "Enabled"];
                X.Vector3 direction = (X.Vector3)v["Light" + i + "Direction"];
                X.Vector3 lightDiffuse = on ? (X.Vector3)v["Light" + i + "Diffuse"] : X.Vector3.Zero;
                X.Vector3 lightSpecular = on ? (X.Vector3)v["Light" + i + "Specular"] : X.Vector3.Zero;
                block.SetVector("_Light" + i + "Direction", new Vector4(direction.X, direction.Y, direction.Z, 0f));
                Set("_Light" + i + "Diffuse", lightDiffuse);
                Set("_Light" + i + "Specular", lightSpecular);
            }

            X.Matrix eyeFrom = X.Matrix.Invert((X.Matrix)v["View"]);
            block.SetVector("_EyePosition", new Vector4(eyeFrom.M41, eyeFrom.M42, eyeFrom.M43, 1f));
        }

        private void Set(string name, object value)
        {
            switch (value)
            {
                case float f: block.SetFloat(name, f); break;
                case int i: block.SetFloat(name, i); break;
                case bool b: block.SetFloat(name, b ? 1f : 0f); break;
                case X.Vector2 v2: block.SetVector(name, new Vector4(v2.X, v2.Y, 0f, 0f)); break;
                case X.Vector3 v3: block.SetVector(name, new Vector4(v3.X, v3.Y, v3.Z, 0f)); break;
                case X.Vector4 v4: block.SetVector(name, new Vector4(v4.X, v4.Y, v4.Z, v4.W)); break;
                case X.Color c: block.SetVector(name, new Vector4(c.R / 255f, c.G / 255f, c.B / 255f, c.A / 255f)); break;
                case X.Matrix m: block.SetMatrix(name, Unity(m)); break;
                case XG.Texture t: block.SetTexture(name, TextureOf(t)); break;
                case null: break;
                default: Warn("value " + value.GetType().Name, "No shader value for " + value.GetType().Name + " (" + name + ")"); break;
            }
        }

        /// <summary>XNA's row-vector matrix as Unity's: element [r, c] stays put, so mul(v, M) in the shader is XNA's v * M.</summary>
        private static Matrix4x4 Unity(X.Matrix m)
        {
            var u = new Matrix4x4();
            u.m00 = m.M11; u.m01 = m.M12; u.m02 = m.M13; u.m03 = m.M14;
            u.m10 = m.M21; u.m11 = m.M22; u.m12 = m.M23; u.m13 = m.M24;
            u.m20 = m.M31; u.m21 = m.M32; u.m22 = m.M33; u.m23 = m.M34;
            u.m30 = m.M41; u.m31 = m.M42; u.m32 = m.M43; u.m33 = m.M44;
            return u;
        }

        private static BlendMode Blend(XG.Blend b)
        {
            switch (b)
            {
                case XG.Blend.One: return BlendMode.One;
                case XG.Blend.Zero: return BlendMode.Zero;
                case XG.Blend.SourceColor: return BlendMode.SrcColor;
                case XG.Blend.InverseSourceColor: return BlendMode.OneMinusSrcColor;
                case XG.Blend.SourceAlpha: return BlendMode.SrcAlpha;
                case XG.Blend.InverseSourceAlpha: return BlendMode.OneMinusSrcAlpha;
                case XG.Blend.DestinationColor: return BlendMode.DstColor;
                case XG.Blend.InverseDestinationColor: return BlendMode.OneMinusDstColor;
                case XG.Blend.DestinationAlpha: return BlendMode.DstAlpha;
                case XG.Blend.InverseDestinationAlpha: return BlendMode.OneMinusDstAlpha;
                case XG.Blend.SourceAlphaSaturation: return BlendMode.SrcAlphaSaturate;
                default: return BlendMode.One;
            }
        }

        private static BlendOp Op(XG.BlendFunction f)
        {
            switch (f)
            {
                case XG.BlendFunction.Subtract: return BlendOp.Subtract;
                case XG.BlendFunction.ReverseSubtract: return BlendOp.ReverseSubtract;
                case XG.BlendFunction.Min: return BlendOp.Min;
                case XG.BlendFunction.Max: return BlendOp.Max;
                default: return BlendOp.Add;
            }
        }

        private static ColorWriteMask Mask(XG.ColorWriteChannels c)
        {
            ColorWriteMask m = 0;
            m |= (c & XG.ColorWriteChannels.Red) != 0 ? ColorWriteMask.Red : 0;
            m |= (c & XG.ColorWriteChannels.Green) != 0 ? ColorWriteMask.Green : 0;
            m |= (c & XG.ColorWriteChannels.Blue) != 0 ? ColorWriteMask.Blue : 0;
            m |= (c & XG.ColorWriteChannels.Alpha) != 0 ? ColorWriteMask.Alpha : 0;
            return m;
        }

        /// <summary>XNA's depth test; with a reversed depth buffer near is 1, so less becomes greater.</summary>
        private static CompareFunction Compare(XG.CompareFunction f)
        {
            bool reversed = SystemInfo.usesReversedZBuffer;

            switch (f)
            {
                case XG.CompareFunction.Always: return CompareFunction.Always;
                case XG.CompareFunction.Never: return CompareFunction.Never;
                case XG.CompareFunction.Equal: return CompareFunction.Equal;
                case XG.CompareFunction.NotEqual: return CompareFunction.NotEqual;
                case XG.CompareFunction.Less: return reversed ? CompareFunction.Greater : CompareFunction.Less;
                case XG.CompareFunction.LessEqual: return reversed ? CompareFunction.GreaterEqual : CompareFunction.LessEqual;
                case XG.CompareFunction.Greater: return reversed ? CompareFunction.Less : CompareFunction.Greater;
                case XG.CompareFunction.GreaterEqual: return reversed ? CompareFunction.LessEqual : CompareFunction.GreaterEqual;
                default: return CompareFunction.Always;
            }
        }

        /// <summary>XNA culls by winding with y up in clip space; a flipped y turns the winding, so the culled side turns with it.</summary>
        private static CullMode Cull(XG.CullMode c)
        {
            bool flipped = FlipY < 0f;

            switch (c)
            {
                case XG.CullMode.CullClockwiseFace: return flipped ? CullMode.Back : CullMode.Front;
                case XG.CullMode.CullCounterClockwiseFace: return flipped ? CullMode.Front : CullMode.Back;
                default: return CullMode.Off;
            }
        }

        private void Warn(string key, string message)
        {
            if (warned.Add(key))
            {
                Debug.LogWarning("[Patria] " + message);
            }
        }

        /// <summary>A picture's GPU copy, made from its pixels: first row first, as XNA lays it out.</summary>
        private sealed class UnityTexture
        {
            public Texture2D Texture { get; private set; }
            public bool Dirty = true;
            private int uploads;

            public UnityTexture(XG.Texture2D picture)
            {
                Texture = Make(picture);
            }

            private static Texture2D Make(XG.Texture2D picture)
            {
                return new Texture2D(picture.Width, picture.Height, TextureFormat.RGBA32, picture.LevelCount > 1, true)
                {
                    name = picture.Name ?? "Patria picture",
                    filterMode = FilterMode.Trilinear,
                    wrapMode = TextureWrapMode.Clamp,
                };
            }

            public void Upload(XG.Texture2D picture)
            {
                //--- Most pictures are sent once, and Unity's own CPU copy is let go then; one the game rewrites is made again and keeps it.
                if (!Texture.isReadable)
                {
                    UnityEngine.Object.Destroy(Texture);
                    Texture = Make(picture);
                }

                //--- Straight into Unity's own memory: no managed copy is made on the way.
                picture.CopyPixels(picture.Bounds, System.Runtime.InteropServices.MemoryMarshal.Cast<Color32, X.Color>(Texture.GetPixelData<Color32>(0).AsSpan()));
                Texture.Apply(Texture.mipmapCount > 1, uploads++ == 0);
                Dirty = false;
            }
        }
    }
}
