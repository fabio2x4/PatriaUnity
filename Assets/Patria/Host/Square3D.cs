using System;
using System.Collections.Generic;
using System.IO;
using System.Text.Json;
using Patria.Xna;
using PMGuanabo2x4;
using UnityEngine;
using UnityEngine.Rendering;
using X = Microsoft.Xna.Framework;
using XG = Microsoft.Xna.Framework.Graphics;

namespace Patria.Host
{
    /// <summary>
    /// The square before L2's church and the church's front in 3D (PLAN.md Step 2), drawn where the game draws their pictures (UnityGraphics.Substitute),
    /// so order, fades and the threshold's cut stay the game's, and at the frame's own pixels.
    /// - The ground: his own tread, laid back on the plane it was drawn as (tools/ballpen/oblique.py) and seen through the square's lens.
    /// - The church: a quad for each elevation (tools/church_elevations.py); the planks and the near jamb thrown on its faces from where they were drawn.
    /// - One light that stays put, upper left and before him (the south wall's shade is in its drawing), and by it Martí's shadow, the people's
    ///   and the pigeons'.
    /// Game space: X and Y the world's, Z toward the eye, his line at Z 0.
    /// </summary>
    public sealed class Square3D
    {
        private const string Front = "BP780CHURCHFRONT";

        /// <summary>The ground's pictures from the second street to under the choir: earth, tread back and near, lip.</summary>
        private static readonly HashSet<string> Ground = new HashSet<string>(StringComparer.OrdinalIgnoreCase)
        {
            "BP825EARTHCC", "BP826TREADCCFAR", "BP826TREADCCNEAR", "BP827LIPCC",
            "BP837EARTHSQ", "BP838TREADSQFAR", "BP838TREADSQNEAR", "BP839LIPSQ",
            "BP810EARTHCHA", "BP811TREADCHAFAR", "BP811TREADCHANEAR", "BP812LIPCHA",
        };

        /// <summary>Pictures drawn over the front from the same place as it.</summary>
        private static readonly HashSet<string> OnFront = new HashSet<string>(StringComparer.OrdinalIgnoreCase)
        {
            "BP781CHURCHBOARDS", "BP782CHURCHBOARDSA", "BP783CHURCHBOARDSB", "BP859CHURCHFRONTNEAR",
        };

        /// <summary>The ground's near edge under his line (plane.py NEAR): below it is the earth's face, standing at that depth.</summary>
        private const float Near = 64.0f;

        /// <summary>Rows of the ground this tall, in world pixels: along a row the lens is a straight stretch, so only rows need cutting.</summary>
        private const float Row = 8.0f;

        //--- The way to the light: up, to the left and before him, as the houses' fronts are lit. His shadow falls back across the flags, against
        //--- their joints (thrown forward it ran along them and read as one more), and stands up on the church's front when he comes to it.
        private static readonly Vector3 ToLight = new Vector3(-1.3f, -1.0f, 0.85f).normalized;
        private const float TurnedAway = 0.8f;
        private const float ShadowDark = 0.9f;
        private static readonly Vector4 ShadeInk = new Vector4(0.34f, 0.33f, 0.42f, 1.0f);

        private sealed class Face
        {
            public Mesh Mesh;
            public Texture2D Texture;
            public Vector3 Normal;
            public string Key;
            public int Order;
        }

        private readonly List<Face> faces = new List<Face>();
        private readonly MaterialPropertyBlock block = new MaterialPropertyBlock();
        private readonly Material material;
        private readonly List<Mesh> meshes = new List<Mesh>();
        private readonly Dictionary<string, string> names = new Dictionary<string, string>();
        private readonly List<Vector3> points = new List<Vector3>();
        private readonly List<Color32> inks = new List<Color32>();
        private readonly List<Vector2> uvs = new List<Vector2>();
        private readonly List<int> triangles = new List<int>();
        private int meshesUsed;
        private int frame = -1;
        private readonly Material crowdMaterial;
        private readonly Material shadowedGround;
        private readonly MaterialPropertyBlock crowdBlock = new MaterialPropertyBlock();
        private readonly List<Vector4> planes = new List<Vector4>();
        private readonly List<Vector4> cells = new List<Vector4>();
        private RenderTexture crowd;
        private Vector2 castFrom = Vector2.one * float.MaxValue;
        private Vector2 castTo = Vector2.one * float.MinValue;
        private Vector4 castBox;

        /// <summary>How far outside him, in world pixels, his shadow's softness can still find him, high in a jump too.</summary>
        private const float CastRoom = 16f;
        private int crowdFrame = -1;
        private Vector2 crowdAt;
        private Vector4 crowdBounds;
        private Vector3 rest;
        private Vector2 frontAt;
        private Vector2 frontSize;

        private Square3D(Material material)
        {
            this.material = material;
            crowdMaterial = new Material(Shader.Find("Patria/Crowd"));
            shadowedGround = new Material(material);
            shadowedGround.EnableKeyword("PATRIA_CROWD");
        }

        /// <summary>The square from Content/Church, or null when its files are not there.</summary>
        public static Square3D Load(string contentRoot)
        {
            string folder = Path.Combine(contentRoot, "Church");
            string lens = Path.Combine(folder, "church3d.json");
            string index = Path.Combine(folder, "elevations.json");

            if (!File.Exists(lens) || !File.Exists(index))
            {
                return null;
            }

            var square = new Square3D(new Material(Shader.Find("Patria/Stage")));
            using (JsonDocument doc = JsonDocument.Parse(File.ReadAllText(lens)))
            using (JsonDocument elevations = JsonDocument.Parse(File.ReadAllText(index)))
            {
                JsonElement root = doc.RootElement;
                JsonElement camera = root.GetProperty("Camera");
                JsonElement p = camera.GetProperty("Position");
                square.rest = new Vector3(p[0].GetSingle(), p[1].GetSingle(), p[2].GetSingle());
                JsonElement at = camera.GetProperty("FrontAt");
                square.frontAt = new Vector2(at[0].GetSingle(), at[1].GetSingle());
                JsonElement wh = camera.GetProperty("FrontSize");
                square.frontSize = new Vector2(wh[0].GetSingle(), wh[1].GetSingle());
                float doorX = root.GetProperty("DoorX").GetSingle();
                float ground = root.GetProperty("Ground").GetSingle();

                //--- The game's numbers and church.py's are written twice; a difference would part the church from the ground.
                if (Mathf.Abs(square.rest.z - SquareStage.Distance) > 0.01f || Mathf.Abs(ground - SquareStage.Line) > 0.01f
                    || Mathf.Abs(ground - square.rest.y - SquareStage.EyeOver) > 0.01f || Mathf.Abs(doorX - square.rest.x - SquareStage.Offset) > 0.01f)
                {
                    Debug.LogWarning("[Patria] church3d.json's lens is not Level.Square.cs's");
                }

                foreach (JsonProperty plane in elevations.RootElement.EnumerateObject())
                {
                    Face face = Elevation(plane.Name, plane.Value, contentRoot, doorX, ground);

                    if (face != null)
                    {
                        square.faces.Add(face);
                    }
                }
            }

            square.faces.Sort((a, b) => a.Order.CompareTo(b.Order));
            Debug.Log("[Patria] square in 3D: the ground and " + square.faces.Count + " faces of the church");
            return square;
        }

        /// <summary>A plane's whole elevation as one quad: picture point (x, y) is (u, v) = (x - Margin + U0, V1 + Margin - y) on the face.</summary>
        private static Face Elevation(string key, JsonElement e, string contentRoot, float doorX, float ground)
        {
            string file = Path.Combine(contentRoot, e.GetProperty("Picture").GetString() + ".png");

            if (!File.Exists(file))
            {
                return null;
            }

            var texture = new Texture2D(2, 2, TextureFormat.RGBA32, true, true) { name = key };
            texture.LoadImage(File.ReadAllBytes(file), true);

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

            var mesh = new Mesh { name = key };
            mesh.SetVertices(new[] { Point(0, 0), Point(w, 0), Point(w, h), Point(0, h) });
            mesh.SetColors(new[] { Color.white, Color.white, Color.white, Color.white });
            //--- LoadImage keeps Unity's rows: the PNG's top row at v 1.
            mesh.SetUVs(0, new[] { new Vector2(0, 1), new Vector2(1, 1), new Vector2(1, 0), new Vector2(0, 0) });
            mesh.SetTriangles(new[] { 0, 1, 2, 0, 2, 3 }, 0);
            mesh.bounds = new Bounds(Vector3.zero, Vector3.one * 1e6f);

            //--- Back to front from the west: the sides behind the front, the front, the south wall, its buttresses' sides from the furthest, their faces.
            int order = alongT ? (at < 1.0f ? 1000 : 4000 - (int)at) : at < 300.0f ? (int)at : at < 301.0f ? 2000 : 5000;
            return new Face { Mesh = mesh, Texture = texture, Normal = alongT ? Vector3.left : Vector3.forward, Key = key, Order = order };
        }

        /// <summary>Draws the call's picture in 3D into the target already bound, or returns false to leave it as it is.</summary>
        public bool Draw(DrawCall call, Texture picture, CommandBuffer commands, Matrix4x4 matrix, Vector4 xnaClip, RenderTexture target)
        {
            if (SquareStage.Middle <= 0.0f || !(call.Texture is XG.Texture2D texture) || !(call.Vertices is XG.VertexPositionColorTexture[] corners))
            {
                return false;
            }

            if (call.Target != null && call.Target == SquareStage.Cast)
            {
                AddToCast(call, corners, matrix);
                return false;
            }

            string name = NameOf(texture);
            bool ground = SquareStage.Share > 0.0f && Ground.Contains(name);
            bool front = name == Front;
            bool onFront = !front && OnFront.Contains(name);

            if (!ground && !front && !onFront)
            {
                return false;
            }

            NewFrame();
            block.Clear();
            block.SetMatrix("_XnaMatrix", matrix);
            block.SetVector("_XnaClip", xnaClip);
            block.SetFloat("_Distance", SquareStage.Distance);
            block.SetVector("_ToLight", new Vector4(ToLight.x, ToLight.y, ToLight.z, TurnedAway));
            block.SetVector("_ShadeInk", ShadeInk);
            block.SetVector("_Rest", new Vector4(rest.x, frontAt.x, frontAt.y, 0f));
            bool cast = SquareStage.Cast != null && SquareStage.Cast.Native is RenderTexture;
            block.SetVector("_Cast", new Vector4(SquareStage.CastAt.X, SquareStage.CastAt.Y, SquareStage.CastSize, cast ? ShadowDark * SquareStage.Share : 0f));

            if (cast)
            {
                block.SetTexture("_CastTex", (RenderTexture)SquareStage.Cast.Native);
                block.SetVector("_CastBox", castBox);
            }

            if (ground)
            {
                if (crowdFrame == Time.frameCount)
                {
                    block.SetVector("_Crowd", new Vector4(crowdAt.x, crowdAt.y, ShadowDark * SquareStage.Share, 0f));
                    block.SetVector("_CrowdSize", new Vector4(CrowdWide, CrowdHigh, 0f, 0f));
                    block.SetVector("_CrowdBounds", crowdBounds);
                    block.SetTexture("_CrowdTex", crowd);
                }

                block.SetVector("_Lens", new Vector4(SquareStage.Middle, SquareStage.Share, SquareStage.Offset, rest.y));
                block.SetVector("_Picture", Vector4.zero);
                block.SetFloat("_Straight", 0f);
                block.SetTexture("_MainTex", picture);
                DrawGround(call, corners, commands);
                return true;
            }

            //--- The church's faces are flat from any place only through a true lens, so its eye is always the whole one.
            block.SetVector("_Lens", new Vector4(SquareStage.Middle, 1f, SquareStage.Offset, rest.y));

            for (int i = call.VertexOffset; i + 3 < call.VertexOffset + call.VertexCount; i += 4)
            {
                Cut(call, corners[i], corners[i + 3], commands, matrix, target);
                X.Color ink = corners[i].Color;
                block.SetVector("_Ink", new Vector4(ink.R / 255f, ink.G / 255f, ink.B / 255f, ink.A / 255f));

                foreach (Face face in faces)
                {
                    //--- What was drawn over the front lies on the front and on the wall round its near corner.
                    if (onFront && face.Key != "t=0.0" && face.Key != "s=300.0")
                    {
                        continue;
                    }

                    block.SetTexture("_MainTex", front ? face.Texture : picture);
                    block.SetFloat("_Straight", front ? 1f : 0f);
                    block.SetVector("_Picture", new Vector4(frontSize.x, frontSize.y, front ? 0f : 1f, 0f));
                    block.SetVector("_Normal", face.Normal);
                    commands.DrawMesh(face.Mesh, Matrix4x4.identity, material, 0, 0, block);
                }
            }

            return true;
        }

        /// <summary>The figures are drawn and the frame is not yet begun: his box is closed, and the others' shadows made.</summary>
        public void DrawFigures(CommandBuffer commands, Vector4 xnaClip)
        {
            float room = CastRoom / SquareStage.CastSize;
            castBox = new Vector4(castFrom.x - room, castFrom.y - room, castTo.x + room, castTo.y + room);
            castFrom = Vector2.one * float.MaxValue;
            castTo = Vector2.one * float.MinValue;
            DrawCrowd(commands, xnaClip);
        }

        /// <summary>What his figure's square holds of him, 0 to 1, from the corners of all he is drawn with.</summary>
        private void AddToCast(DrawCall call, XG.VertexPositionColorTexture[] corners, Matrix4x4 matrix)
        {
            for (int i = call.VertexOffset; i < call.VertexOffset + call.VertexCount; i++)
            {
                X.Vector3 p = corners[i].Position;
                var at = new Vector2((((p.X * matrix.m00) + (p.Y * matrix.m10) + matrix.m30) * 0.5f) + 0.5f, 0.5f - (((p.X * matrix.m01) + (p.Y * matrix.m11) + matrix.m31) * 0.5f));
                castFrom = Vector2.Min(castFrom, at);
                castTo = Vector2.Max(castTo, at);
            }
        }

        /// <summary>The world over which the others' shadows are kept, as it is seen: this wide about the view's middle, and from the square's far edge down.</summary>
        private const float CrowdWide = 2304f, CrowdHigh = 224f, CrowdOver = 170f;

        /// <summary>Its pixels for each world pixel: half a 4K frame's.</summary>
        private const float CrowdDensity = 1.5f;

        /// <summary>
        /// The shadows of everyone but him, before the frame is begun (a change of target in the middle of a 4K frame costs an integrated GPU dearly).
        /// Each figure stands on a plane of its own at its depth; its square is thrown along the light onto the ground and the darkest kept, so two
        /// shadows crossing are no darker than one. Kept in the world as it is seen, so whatever the frame's matrix is the ground finds them.
        /// </summary>
        private void DrawCrowd(CommandBuffer commands, Vector4 xnaClip)
        {
            if (SquareStage.Casters.Count == 0 || !(SquareStage.Crowd?.Native is RenderTexture figures))
            {
                return;
            }

            NewFrame();
            crowdFrame = Time.frameCount;

            if (crowd == null)
            {
                crowd = new RenderTexture((int)(CrowdWide * CrowdDensity), (int)(CrowdHigh * CrowdDensity), 0, RenderTextureFormat.R8, RenderTextureReadWrite.Linear)
                {
                    name = "Patria crowd's shadows",
                    filterMode = FilterMode.Bilinear,
                    wrapMode = TextureWrapMode.Clamp,
                };
                crowd.Create();
            }

            //--- On whole pixels of its own, so an edge does not crawl as the view goes.
            crowdAt = new Vector2(Mathf.Floor((SquareStage.Middle - (CrowdWide * 0.5f)) * CrowdDensity) / CrowdDensity, SquareStage.Line - CrowdOver);
            points.Clear();
            uvs.Clear();
            inks.Clear();
            planes.Clear();
            cells.Clear();
            triangles.Clear();
            float left = float.MaxValue, top = float.MaxValue, right = float.MinValue, foot = float.MinValue;

            foreach (SquareStage.Caster caster in SquareStage.Casters)
            {
                float down = caster.Foot - SquareStage.Line;
                float f = down / SquareStage.EyeOver;
                float z = SquareStage.Distance * down / (SquareStage.EyeOver + down);
                int first = points.Count;

                for (int i = 0; i < 4; i++)
                {
                    //--- A corner as it is seen, back through the lens to the plane the figure stands on, then down the light to the ground.
                    float seenX = caster.At.X + ((i & 1) * caster.Size);
                    float seenY = caster.At.Y + ((i >> 1) * caster.Size);
                    float x = (seenX - (f * (SquareStage.Offset - (SquareStage.Share * SquareStage.Middle)))) / (1f + (f * SquareStage.Share));
                    float y = Mathf.Min(SquareStage.Line, (seenY + (f * rest.y)) / (1f + f));
                    float along = (y - SquareStage.Line) / ToLight.y;
                    var on = new Vector3(x - (ToLight.x * along), SquareStage.Line, z - (ToLight.z * along));
                    points.Add(on);
                    inks.Add(new Color32(255, 255, 255, (byte)Mathf.RoundToInt(255f * Mathf.Clamp01(caster.Dark))));
                    planes.Add(new Vector4(caster.At.X, caster.At.Y, caster.Size, z));
                    cells.Add(new Vector4((float)caster.Cell.X / figures.width, (float)caster.Cell.Y / figures.height, (float)caster.Cell.Width / figures.width, (float)caster.Cell.Height / figures.height));

                    //--- And where that is seen: the ground looks for shadows only between these.
                    float back = on.z / (SquareStage.Distance - on.z);
                    float atX = on.x + (back * (SquareStage.Offset + (SquareStage.Share * (on.x - SquareStage.Middle))));
                    float atY = on.y + (back * (on.y - rest.y));
                    left = Mathf.Min(left, atX);
                    right = Mathf.Max(right, atX);
                    top = Mathf.Min(top, atY);
                    foot = Mathf.Max(foot, atY);
                }

                triangles.Add(first);
                triangles.Add(first + 1);
                triangles.Add(first + 3);
                triangles.Add(first);
                triangles.Add(first + 3);
                triangles.Add(first + 2);
            }

            crowdBounds = new Vector4(Mathf.Max(left, crowdAt.x + 1f), Mathf.Max(top, crowdAt.y + 1f), Mathf.Min(right, crowdAt.x + CrowdWide - 1f), Mathf.Min(foot + 1f, crowdAt.y + CrowdHigh - 1f));
            Mesh mesh = NextMesh();
            mesh.SetVertices(points);
            mesh.SetColors(inks);
            mesh.SetUVs(0, planes);
            mesh.SetUVs(1, cells);
            mesh.SetTriangles(triangles, 0, false);
            mesh.bounds = new Bounds(Vector3.zero, Vector3.one * 1e6f);

            //--- The world's rectangle to the whole target, rows top first.
            Matrix4x4 matrix = Matrix4x4.identity;
            matrix.m00 = 2f / CrowdWide;
            matrix.m30 = -1f - (crowdAt.x * matrix.m00);
            matrix.m11 = -2f / CrowdHigh;
            matrix.m31 = 1f - (crowdAt.y * matrix.m11);

            crowdBlock.Clear();
            crowdBlock.SetMatrix("_XnaMatrix", matrix);
            crowdBlock.SetVector("_XnaClip", xnaClip);
            crowdBlock.SetFloat("_Distance", SquareStage.Distance);
            crowdBlock.SetVector("_Lens", new Vector4(SquareStage.Middle, SquareStage.Share, SquareStage.Offset, rest.y));
            crowdBlock.SetVector("_ToLight", ToLight);
            crowdBlock.SetTexture("_MainTex", figures);
            commands.SetRenderTarget(crowd);
            commands.DisableScissorRect();
            commands.ClearRenderTarget(false, true, Color.clear);
            commands.SetViewport(new Rect(0f, 0f, crowd.width, crowd.height));
            commands.DrawMesh(mesh, Matrix4x4.identity, crowdMaterial, 0, 0, crowdBlock);
        }

        private void NewFrame()
        {
            if (frame != Time.frameCount)
            {
                frame = Time.frameCount;
                meshesUsed = 0;
            }
        }

        /// <summary>
        /// The call's quads (a piece, or a seam's columns) cut in rows, each row's points put back where they lie on the ground: the drawing has a
        /// line into the depth running Run across for each px down, so a point of it is on the flag line that crosses his line at x - Run * down.
        /// </summary>
        private void DrawGround(DrawCall call, XG.VertexPositionColorTexture[] corners, CommandBuffer commands)
        {
            AddRows(call, corners, float.MinValue, Near);
            Emit(commands, new Vector3(0f, -1f, 0f));
            AddRows(call, corners, Near, float.MaxValue);
            Emit(commands, Vector3.forward);
        }

        private void AddRows(DrawCall call, XG.VertexPositionColorTexture[] corners, float from, float to)
        {
            points.Clear();
            inks.Clear();
            uvs.Clear();
            triangles.Clear();

            for (int i = call.VertexOffset; i + 3 < call.VertexOffset + call.VertexCount; i += 4)
            {
                //--- SpriteBatch's corners: top left, top right, bottom left, bottom right; the ground is never turned.
                XG.VertexPositionColorTexture a = corners[i], b = corners[i + 3];
                float top = a.Position.Y - SquareStage.Line, foot = b.Position.Y - SquareStage.Line;
                float y0 = Mathf.Max(top, from), y1 = Mathf.Min(foot, to);

                if (y1 <= y0)
                {
                    continue;
                }

                int rows = Mathf.CeilToInt((y1 - y0) / Row);
                var ink = new Color32(a.Color.R, a.Color.G, a.Color.B, a.Color.A);

                for (int r = 0; r <= rows; r++)
                {
                    float down = Mathf.Lerp(y0, y1, (float)r / rows);
                    float v = Mathf.Lerp(a.TextureCoordinate.Y, b.TextureCoordinate.Y, (down - top) / (foot - top));
                    int first = points.Count;
                    points.Add(OnGround(a.Position.X, down));
                    points.Add(OnGround(b.Position.X, down));
                    uvs.Add(new Vector2(a.TextureCoordinate.X, v));
                    uvs.Add(new Vector2(b.TextureCoordinate.X, v));
                    inks.Add(ink);
                    inks.Add(ink);

                    if (r < rows)
                    {
                        triangles.Add(first);
                        triangles.Add(first + 1);
                        triangles.Add(first + 3);
                        triangles.Add(first);
                        triangles.Add(first + 3);
                        triangles.Add(first + 2);
                    }
                }
            }
        }

        /// <summary>A point of the drawn ground in game space: on the plane down to its near edge, and under that on the earth's face.</summary>
        private static Vector3 OnGround(float x, float down)
        {
            float on = Mathf.Min(down, Near);
            float z = SquareStage.Distance * on / (SquareStage.EyeOver + on);
            float nearer = 1f + (on / SquareStage.EyeOver);
            float y = SquareStage.Line + ((down - on) / nearer);
            return new Vector3(x - (SquareStage.Run * on), y, z);
        }

        private void Emit(CommandBuffer commands, Vector3 normal)
        {
            if (points.Count == 0)
            {
                return;
            }

            Mesh mesh = NextMesh();
            mesh.SetVertices(points);
            mesh.SetColors(inks);
            mesh.SetUVs(0, uvs);
            mesh.SetTriangles(triangles, 0, false);
            mesh.bounds = new Bounds(Vector3.zero, Vector3.one * 1e6f);
            block.SetVector("_Normal", normal);
            block.SetVector("_Ink", Vector4.one);
            commands.DrawMesh(mesh, Matrix4x4.identity, crowdFrame == Time.frameCount && normal.y < 0f ? shadowedGround : material, 0, 0, block);
        }

        private Mesh NextMesh()
        {
            if (meshesUsed == meshes.Count)
            {
                var made = new Mesh { name = "Patria ground" };
                made.MarkDynamic();
                meshes.Add(made);
            }

            Mesh mesh = meshes[meshesUsed++];
            mesh.Clear();
            return mesh;
        }

        /// <summary>The game cuts a picture at the threshold's line by drawing part of it: the faces are cut at the same world x, on the cut side only.</summary>
        private static void Cut(DrawCall call, XG.VertexPositionColorTexture a, XG.VertexPositionColorTexture b, CommandBuffer commands, Matrix4x4 matrix, RenderTexture target)
        {
            float left = 0f, right = target.width;
            float Pixel(float x) { return call.Viewport.X + ((((x * matrix.m00) + matrix.m30) * 0.5f + 0.5f) * call.Viewport.Width); }

            if (call.Rasterizer != null && call.Rasterizer.ScissorTestEnable)
            {
                left = call.Scissor.Left;
                right = call.Scissor.Right;
            }

            if (a.TextureCoordinate.X > 0.0001f)
            {
                left = Mathf.Max(left, Mathf.Round(Pixel(a.Position.X)));
            }

            if (b.TextureCoordinate.X < 0.9999f)
            {
                right = Mathf.Min(right, Mathf.Round(Pixel(b.Position.X)));
            }

            commands.EnableScissorRect(new Rect(left, 0f, Mathf.Max(0f, right - left), target.height));
        }

        /// <summary>The picture's own name, without its folder.</summary>
        private string NameOf(XG.Texture2D picture)
        {
            string full = picture.Name ?? string.Empty;

            if (!names.TryGetValue(full, out string name))
            {
                name = full.Substring(full.LastIndexOfAny(new[] { '/', '\\' }) + 1).ToUpperInvariant();
                names[full] = name;
            }

            return name;
        }
    }
}
