using System;
using System.Collections.Generic;
using System.IO;
using System.Text.Json;
using Patria.Xna;
using UnityEngine;
using UnityEngine.Rendering;
using XG = Microsoft.Xna.Framework.Graphics;

namespace Patria.Host
{
    /// <summary>
    /// The L2 church as real faces (PLAN.md Step 2): each plane of church3d.json a quad carrying its elevation (church_elevations.py), seen
    /// through church.py's own lens into a target the size of BP780, which the game then draws in the picture's place, at its depth and fade.
    /// church.py's lens maps a game-space point P (X, Y, Z = s toward the eye) to C + (P - C) f / (Cz - Z) in the world, so the plane Z 0 is 1:1.
    /// </summary>
    public sealed class Church3D
    {
        public const string Picture = "BP780CHURCHFRONT";

        private sealed class Face
        {
            public Mesh Mesh;
            public Texture2D Texture;
            public Vector3 Middle;
            public string Key;
        }

        private readonly List<Face> faces = new List<Face>();
        private readonly MaterialPropertyBlock block = new MaterialPropertyBlock();
        private readonly Material material;
        private Vector3 eye;
        private float focal;
        private Vector2 frontAt;
        private Vector2Int size;
        private RenderTexture target;
        private int drawnFrame = -1;

        /// <summary>The eye's offset along t from church.py's place, in game pixels; 0 draws the church exactly as the picture was drawn.</summary>
        public float EyeShift;

        private Church3D(Material material)
        {
            this.material = material;
        }

        /// <summary>The church from Content/Church, or null when its files are not there.</summary>
        public static Church3D Load(string contentRoot)
        {
            string folder = Path.Combine(contentRoot, "Church");
            string lens = Path.Combine(folder, "church3d.json");
            string index = Path.Combine(folder, "elevations.json");

            if (!File.Exists(lens) || !File.Exists(index))
            {
                return null;
            }

            var church = new Church3D(new Material(Shader.Find("Patria/Face")));
            using (JsonDocument doc = JsonDocument.Parse(File.ReadAllText(lens)))
            {
                JsonElement root = doc.RootElement;
                JsonElement camera = root.GetProperty("Camera");
                JsonElement p = camera.GetProperty("Position");
                church.eye = new Vector3(p[0].GetSingle(), p[1].GetSingle(), p[2].GetSingle());
                church.focal = camera.GetProperty("Focal").GetSingle();
                JsonElement at = camera.GetProperty("FrontAt");
                church.frontAt = new Vector2(at[0].GetSingle(), at[1].GetSingle());
                JsonElement wh = camera.GetProperty("FrontSize");
                church.size = new Vector2Int(wh[0].GetInt32(), wh[1].GetInt32());
                float doorX = root.GetProperty("DoorX").GetSingle();
                float ground = root.GetProperty("Ground").GetSingle();

                using (JsonDocument faces = JsonDocument.Parse(File.ReadAllText(index)))
                {
                    foreach (JsonProperty plane in faces.RootElement.EnumerateObject())
                    {
                        Face face = church.Quad(plane.Name, plane.Value, contentRoot, doorX, ground);

                        if (face != null)
                        {
                            church.faces.Add(face);
                        }
                    }
                }
            }

            Debug.Log("[Patria] church in 3D: " + church.faces.Count + " faces");
            return church;
        }

        /// <summary>A plane's whole elevation as one quad: picture pixel (x, y) is (u, v) = (x - Margin + U0, V1 + Margin - y) on the face.</summary>
        private Face Quad(string key, JsonElement e, string contentRoot, float doorX, float ground)
        {
            string file = Path.Combine(contentRoot, e.GetProperty("Picture").GetString() + ".png");

            if (!File.Exists(file))
            {
                return null;
            }

            var texture = new Texture2D(2, 2, TextureFormat.RGBA32, true, true) { name = key };
            texture.LoadImage(File.ReadAllBytes(file), false);
            texture.filterMode = FilterMode.Trilinear;
            texture.anisoLevel = 8;
            texture.wrapMode = TextureWrapMode.Clamp;

            bool alongT = e.GetProperty("Axis").GetString() == "t";
            float at = e.GetProperty("At").GetSingle();
            float u0 = e.GetProperty("U0").GetSingle();
            float v1 = e.GetProperty("V1").GetSingle();
            float margin = e.GetProperty("Margin").GetSingle();
            JsonElement wh = e.GetProperty("Size");
            float w = wh[0].GetSingle(), h = wh[1].GetSingle();

            //--- Face (u, v) to game space: X = DOOR_X + t, Y = GROUND - v, Z = s.
            Vector3 Point(float x, float y)
            {
                float u = x - margin + u0;
                float v = v1 + margin - y;
                return alongT ? new Vector3(doorX + at, ground - v, u) : new Vector3(doorX + u, ground - v, at);
            }

            var corners = new[] { Point(0, 0), Point(w, 0), Point(w, h), Point(0, h) };
            var mesh = new Mesh { name = key };
            mesh.SetVertices(corners);
            mesh.SetColors(new[] { Color.white, Color.white, Color.white, Color.white });
            //--- LoadImage keeps Unity's rows: the PNG's top row at v 1.
            mesh.SetUVs(0, new[] { new Vector2(0, 1), new Vector2(1, 1), new Vector2(1, 0), new Vector2(0, 0) });
            mesh.SetTriangles(new[] { 0, 1, 2, 0, 2, 3 }, 0);
            mesh.bounds = new Bounds(Vector3.zero, Vector3.one * 1e6f);
            return new Face { Mesh = mesh, Texture = texture, Middle = (corners[0] + corners[2]) * 0.5f, Key = key };
        }

        /// <summary>The church's own target in place of BP780 (UnityGraphics.Replace): drawn once a frame into commands, before the draw that shows it.</summary>
        public Texture Replace(XG.Texture2D picture, CommandBuffer commands, Vector4 xnaClip)
        {
            if (picture.Name == null || !picture.Name.EndsWith(Picture, StringComparison.OrdinalIgnoreCase))
            {
                return null;
            }

            if (target == null)
            {
                target = new RenderTexture(size.x, size.y, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.Linear)
                {
                    name = "Patria church 3D",
                    useMipMap = true,
                    autoGenerateMips = true,
                    filterMode = FilterMode.Trilinear,
                    wrapMode = TextureWrapMode.Clamp,
                };
                target.Create();
            }

            if (drawnFrame == Time.frameCount)
            {
                return target;
            }

            drawnFrame = Time.frameCount;
            Vector3 c = eye + new Vector3(EyeShift, 0f, 0f);
            Matrix4x4 lens = Lens(c);
            commands.SetRenderTarget(target);
            commands.SetViewport(new Rect(0, 0, size.x, size.y));
            commands.DisableScissorRect();
            commands.ClearRenderTarget(true, true, Color.clear, 1f);

            //--- Far faces first: a drawing's ragged rim never hides a nearer face, and the depth test does the rest.
            faces.Sort((a, b) => Vector3.Distance(b.Middle, c).CompareTo(Vector3.Distance(a.Middle, c)));

            foreach (Face face in faces)
            {
                block.Clear();
                block.SetTexture("_MainTex", face.Texture);
                block.SetMatrix("_XnaMatrix", lens.transpose);
                block.SetVector("_XnaClip", xnaClip);
                commands.DrawMesh(face.Mesh, Matrix4x4.identity, material, 0, 0, block);
            }

            return target;
        }

        /// <summary>
        /// Game space to XNA clip in BP780's pixels: picture (x, y) = C - FrontAt + (P - C) f / d with d = Cz - Z, as homogeneous rows over w = d;
        /// x to -1..1 left to right, y to 1..-1 top to bottom, depth 0 at the near plane to 1 at the far one.
        /// </summary>
        private Matrix4x4 Lens(Vector3 c)
        {
            const float near = 50f, far = 20000f;
            float ox = c.x - frontAt.x, oy = c.y - frontAt.y;
            var u = new Vector4(focal, 0f, -ox, (-focal * c.x) + (ox * c.z));
            var v = new Vector4(0f, focal, -oy, (-focal * c.y) + (oy * c.z));
            var w = new Vector4(0f, 0f, -1f, c.z);
            float a = far / (far - near);
            var m = new Matrix4x4();
            m.SetRow(0, (u * (2f / size.x)) - w);
            m.SetRow(1, w - (v * (2f / size.y)));
            m.SetRow(2, (w * a) + new Vector4(0f, 0f, 0f, -near * a));
            m.SetRow(3, w);
            return m;
        }
    }
}
