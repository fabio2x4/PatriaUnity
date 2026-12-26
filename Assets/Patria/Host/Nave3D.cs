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
    /// The nave of L2's church as a room (PLAN.md Step 2), drawn where the game draws its flat pictures (UnityGraphics.Substitute), so order and
    /// the threshold's cut stay the game's. Its surfaces are tools/nave.py's; its lens Level.Nave.cs's.
    /// - Behind: the night sky, the side aisle, the arcade with its thickness and its windows cut through, the end walls, the ceiling, the tie-beams.
    /// - In front: his columns turned as real shafts, standing on the floor on square plinths.
    /// - The choir loft: its drawn front on his line, and behind it the deck on its joists, two rows of posts, the balustrade that looks down the nave.
    /// - The fallen ceiling, the jammed roof and the tribune: their drawn fronts on his line, and their depth behind (BuildFallen).
    /// - The benches piled: the drawn pile on his line, each bench's seat and far legs behind (DrawPews). The bell: turned like the columns (DrawBell).
    /// - The moon: one light, from behind the far wall, high and to the left. Whatever wants to know if it is lit looks back along the light at a
    ///   picture of that wall's openings: the floor (its pools, the bars in them), what stands on his line, the dusty air (the beams).
    /// - Shadows: everything on his line is one picture (NaveStage.Figures), looked at along the same light.
    /// Game space: X and Y the world's, Z toward the eye, his line at Z 0.
    /// </summary>
    public sealed class Nave3D
    {
        private const string Column = "BP794COLUMN", LoftFront = "BP790CHOIR", Bust = "BP850CHURCHBUST", Pews = "BP801PEWS", Bell = "BP800FALLENBELL";

        /// <summary>The ground's pictures from the church's door to the waterfront: earth, tread back and near, lip.</summary>
        private static readonly HashSet<string> Ground = new HashSet<string>(StringComparer.OrdinalIgnoreCase)
        {
            "BP810EARTHCHA", "BP811TREADCHAFAR", "BP811TREADCHANEAR", "BP812LIPCHA", "BP813EARTHCHB", "BP814TREADCHBFAR", "BP814TREADCHBNEAR", "BP815LIPCHB",
            "BP816EARTHCHC", "BP817TREADCHCFAR", "BP817TREADCHCNEAR", "BP818LIPCHC", "BP819EARTHCHD", "BP820TREADCHDFAR", "BP820TREADCHDNEAR", "BP821LIPCHD",
            "BP822EARTHCHE", "BP823TREADCHEFAR", "BP823TREADCHENEAR", "BP824LIPCHE", "BP840EARTHCHF", "BP841TREADCHFFAR", "BP841TREADCHFNEAR", "BP842LIPCHF",
            "BP843EARTHCHG", "BP844TREADCHGFAR", "BP844TREADCHGNEAR", "BP845LIPCHG",
        };

        /// <summary>The ground's near edge under his line (plane.py NEAR): below it is the earth's face, standing at that depth.</summary>
        private const float Near = 64f;

        /// <summary>And its far edge over it, as drawn.</summary>
        private const float FloorFar = 70f;

        /// <summary>Rows of the floor this tall, in world pixels: along a row the lens is a straight stretch.</summary>
        private const float Row = 8f;

        /// <summary>The light with no moon: the night's blue in the room, its share high under the ceiling, and in the aisle.</summary>
        private static readonly Vector3 Night = new Vector3(0.22f, 0.235f, 0.33f);
        private const float UnderRoof = 0.5f, InAisle = 0.42f;

        /// <summary>What a pool on the floor throws back on the walls, its reach in px, and the colour of it.</summary>
        private static readonly Vector3 Bounce = new Vector3(0.46f, 0.50f, 0.64f);
        private const float BounceReach = 330f;

        private static readonly Vector4 MoonInk = new Vector4(1.05f, 1.2f, 1.5f, 0f);
        private static readonly Vector4 BeamInk = new Vector4(0.68f, 0.76f, 0.98f, 0f);
        private static readonly Vector3 SkyLight = new Vector3(0.84f, 0.9f, 1.02f);

        /// <summary>The floor's light by his line and at the arcade's foot, over what depth it goes, and how dark a shadow is out of the moon.</summary>
        private static readonly Vector4 FloorLight = new Vector4(0.72f, 0.34f, 620f, 0.42f);

        private sealed class Piece
        {
            public Mesh Mesh;
            public Texture2D Texture;
            public float West, East, Z;
        }

        /// <summary>A thing with its front on his line and its depth behind: its foot's dark and what stands furthest back, then of its sides the one the eye sees.</summary>
        private sealed class Solid
        {
            public float West, East;
            public readonly List<Piece> Behind = new List<Piece>(), ToWest = new List<Piece>(), ToEast = new List<Piece>();
        }

        private readonly UnityGraphics.Substitution next;
        private readonly string folder;
        private readonly Dictionary<string, Texture2D> pictures = new Dictionary<string, Texture2D>();
        private readonly List<Piece> room = new List<Piece>();
        private readonly List<Piece> westEnd = new List<Piece>();
        private readonly List<Piece> eastEnd = new List<Piece>();
        private readonly List<Piece> beams = new List<Piece>();
        private readonly List<Piece> loftBack = new List<Piece>();
        private readonly List<Piece> loftJoists = new List<Piece>();
        private readonly List<Piece> loftMiddle = new List<Piece>();
        private Piece loftSide;
        private readonly List<Solid> solids = new List<Solid>();
        private int solidsFrame = -1;
        private readonly Material surface, moonlitSurface, floor, lit, air, airUnder;
        private readonly MaterialPropertyBlock block = new MaterialPropertyBlock();
        private readonly Dictionary<string, string> names = new Dictionary<string, string>();
        private readonly List<Vector3> points = new List<Vector3>();
        private readonly List<Color32> inks = new List<Color32>();
        private readonly List<Vector2> uvs = new List<Vector2>();
        private readonly List<int> triangles = new List<int>();
        private readonly List<Mesh> meshes = new List<Mesh>();
        private readonly List<Vector3> pools = new List<Vector3>();
        private readonly List<float> poolStrength = new List<float>();
        private Vector3 deckPool;
        private float deckPoolStrength;
        private int loftFrame = -1;
        private int meshesUsed;
        private int frame = -1;
        private Texture2D moon, moonDeck;
        private RenderTexture dusty;
        private float[][] profile;

        private float ground, eyeY, distance, wallZ, wallThick, aisleZ, cornice, ridge, ridgeZ, west, east, bay, first, pier, moonTop, moonFoot;
        private float loftWest, loftEast, loftRail, loftBoards, loftFoot, loftMid, joistWide;
        private float[] loftPosts, joistAt;
        private Vector4 deckArea;
        private Vector2 fall;
        private string[] bays;
        private JsonElement fallen;
        private float[][] pewSeats, pewRows, bellProfile;
        private float pewDeep, bellPad, bellZ, bellAxis;
        private readonly Dictionary<int, List<Piece>[]> piles = new Dictionary<int, List<Piece>[]>();
        private Vector4 jamOver;

        private Nave3D(string folder, UnityGraphics.Substitution next)
        {
            this.folder = folder;
            this.next = next;
            surface = new Material(Shader.Find("Patria/Nave"));
            moonlitSurface = new Material(surface);
            moonlitSurface.EnableKeyword("NAVE_MOON");
            floor = new Material(Shader.Find("Patria/NaveFloor"));
            lit = new Material(Shader.Find("Patria/Moonlit"));
            air = new Material(Shader.Find("Patria/Beams"));
            airUnder = new Material(air);
            airUnder.EnableKeyword("NAVE_LOFT");
        }

        /// <summary>The nave from Content/Church, or null when its files are not there; next draws whatever is not the nave's.</summary>
        public static Nave3D Load(string contentRoot, UnityGraphics.Substitution next)
        {
            string file = Path.Combine(contentRoot, "Church", "nave.json");

            if (!File.Exists(file))
            {
                return null;
            }

            var nave = new Nave3D(Path.Combine(contentRoot, "Church", "Nave"), next);

            using (JsonDocument doc = JsonDocument.Parse(File.ReadAllText(file)))
            {
                nave.Read(doc.RootElement);
            }

            return nave;
        }

        private void Read(JsonElement e)
        {
            float Number(string name) { return e.GetProperty(name).GetSingle(); }
            ground = Number("Ground");
            distance = Number("Distance");
            eyeY = ground - Number("Eye");
            wallZ = Number("WallZ");
            wallThick = Number("WallThick");
            aisleZ = Number("AisleZ");
            cornice = Number("Cornice");
            ridge = Number("Ridge");
            ridgeZ = Number("RidgeZ");
            west = Number("West");
            east = Number("East");
            bay = Number("Bay");
            first = Number("First");
            pier = Number("Pier");
            moonTop = Number("MoonTop");
            moonFoot = Number("MoonFoot");
            fall = new Vector2(e.GetProperty("Moon")[0].GetSingle(), e.GetProperty("Moon")[1].GetSingle());
            bays = Array.ConvertAll(Lists(e.GetProperty("Bays")), b => b.GetString());
            JsonElement loft = e.GetProperty("Loft");
            float Of(string name) { return loft.GetProperty(name).GetSingle(); }
            float[] All(string name) { return Array.ConvertAll(Lists(loft.GetProperty(name)), v => v.GetSingle()); }
            loftWest = Of("West");
            loftEast = Of("East");
            loftRail = Of("Rail");
            loftBoards = Of("Boards");
            loftFoot = Of("Joists");
            loftMid = Of("Mid");
            joistWide = Of("JoistWide");
            loftPosts = All("Posts");
            joistAt = All("JoistAt");
            float[] area = All("MoonArea");
            deckArea = new Vector4(area[0], area[1], 1f / area[2], 1f / area[3]);
            NaveStage.DeckY = loftBoards;
            NaveStage.DeckEast = loftEast;
            fallen = e.GetProperty("Fallen").Clone();
            JsonElement pews = e.GetProperty("Pews"), bell = e.GetProperty("Bell");
            float[][] Table(JsonElement t) { return Array.ConvertAll(Lists(t), r => Array.ConvertAll(Lists(r), v => v.GetSingle())); }
            pewDeep = pews.GetProperty("Deep").GetSingle();
            pewSeats = Table(pews.GetProperty("Seats"));
            pewRows = Table(pews.GetProperty("Rows"));
            bellPad = bell.GetProperty("Pad").GetSingle();
            bellZ = bell.GetProperty("Z").GetSingle();
            bellAxis = bell.GetProperty("Axis").GetSingle();
            bellProfile = Table(bell.GetProperty("Profile"));
            var rows = new List<float[]>(Array.ConvertAll(Lists(e.GetProperty("Column")), r => Array.ConvertAll(Lists(r), v => v.GetSingle())));

            //--- The moulding at its foot in finer rows, for its curve.
            rows.RemoveAll(r => r[0] >= ColumnTall - TorusTall);

            for (float down = ColumnTall - TorusTall; down <= ColumnTall - PlinthTall + 0.01f; down += (TorusTall - PlinthTall) / 14f)
            {
                rows.Add(new[] { down, 64f, 64f });
            }

            profile = rows.ToArray();

            if (Mathf.Abs(ground - NaveStage.Line) > 0.01f || Mathf.Abs(distance - NaveStage.Distance) > 0.01f || Mathf.Abs(Number("Eye") - NaveStage.Eye) > 0.01f)
            {
                Debug.LogWarning("[Patria] nave.json's lens is not Level.Nave.cs's");
            }

            Vector2[] arch = Outline(e.GetProperty("Arch")), window = Outline(e.GetProperty("Window"));
            var holes = new Dictionary<string, Vector2[]>();

            foreach (JsonProperty hole in e.GetProperty("Holes").EnumerateObject())
            {
                holes[hole.Name] = Outline(hole.Value);
            }

            NaveStage.Fall = new X.Vector2(fall.x, fall.y);
            FindPools(window);
            Build(arch, window, holes);
        }

        private static JsonElement[] Lists(JsonElement e)
        {
            var all = new JsonElement[e.GetArrayLength()];

            for (int i = 0; i < all.Length; i++)
            {
                all[i] = e[i];
            }

            return all;
        }

        private static Vector2[] Outline(JsonElement e)
        {
            return Array.ConvertAll(Lists(e), p => new Vector2(p[0].GetSingle(), p[1].GetSingle()));
        }

        /// <summary>Where the moon lands: under each open window, as far east and toward the eye as its light goes on the way down.</summary>
        private void FindPools(Vector2[] window)
        {
            float middle = (window[0].x + window[window.Length - 1].x) * 0.5f;
            float half = (window[window.Length - 1].x - window[0].x) * 0.5f;
            NaveStage.Openings.Clear();

            for (int k = 0; k < bays.Length; k++)
            {
                char kind = bays[k][0];

                if (kind == 's')
                {
                    continue;
                }

                float strength = kind == 'b' ? 1.3f : kind == 'h' ? 0.5f : 1f;
                float down = (ground - 90f) / fall.y;
                float onDeck = (loftBoards - 90f) / fall.y;
                float deckX = first + (k * bay) + middle + (fall.x * onDeck);

                if (deckX < loftEast)
                {
                    //--- The loft's deck is in its way: its pool lies up there, and a little of it gets through.
                    deckPool = new Vector3(deckX, loftBoards, wallZ + onDeck);
                    deckPoolStrength = strength;
                    strength *= 0.3f;
                }

                pools.Add(new Vector3(first + (k * bay) + middle + (fall.x * down), ground, wallZ + down));
                poolStrength.Add(strength);
                NaveStage.Openings.Add(new NaveStage.Opening { At = new X.Vector3(first + (k * bay) + middle, 95f, wallZ), Half = kind == 'b' ? half * 1.6f : kind == 'h' ? half * 0.5f : half });
            }
        }

        /// <summary>The light on a point of the room with no moon straight on it: the night's, less of it up high, and what the pools throw back.</summary>
        private Vector3 LightAt(Vector3 p, float share)
        {
            float up = Mathf.Clamp01((ground - p.y) / (ground - cornice));
            float over = Mathf.Clamp01((loftBoards - 30f - p.y) / 50f);
            float under = (1f - over) * Mathf.Clamp01((loftEast + 60f - p.x) / 160f);
            Vector3 light = Night * (share * Mathf.Lerp(1f, UnderRoof, up * up) * (1f - (0.35f * under)));
            light += Bounce * (share * deckPoolStrength * over / (1f + ((p - deckPool).sqrMagnitude / (BounceReach * BounceReach))));

            for (int i = 0; i < pools.Count; i++)
            {
                float d = (p - pools[i]).sqrMagnitude / (BounceReach * BounceReach);
                light += Bounce * (share * poolStrength[i] / (1f + d));
            }

            return light;
        }

        private static Color32 Ink(Vector3 light, float alpha = 1f)
        {
            return new Color(Mathf.Clamp01(light.x * 0.5f), Mathf.Clamp01(light.y * 0.5f), Mathf.Clamp01(light.z * 0.5f), alpha);
        }

        private Texture2D Picture(string name, bool tiled)
        {
            if (!pictures.TryGetValue(name, out Texture2D texture))
            {
                string png = Path.Combine(folder, name + ".png");
                texture = Shipped(name, png) ?? Compressed(png);
                texture.Apply(false, true);
                texture.name = "nave " + name;
                texture.filterMode = FilterMode.Trilinear;
                texture.anisoLevel = 8;
                //--- The sky turns round at its edge: its drawing does not meet itself there.
                texture.wrapMode = name == "sky" ? TextureWrapMode.Mirror : tiled ? TextureWrapMode.Repeat : TextureWrapMode.Clamp;
                pictures[name] = texture;
            }

            return texture;
        }

        /// <summary>A quarter of the memory, and in this dark no stroke shows it.</summary>
        private static Texture2D Compressed(string png)
        {
            var texture = new Texture2D(2, 2, TextureFormat.RGBA32, true, true);
            texture.LoadImage(File.ReadAllBytes(png), false);
            texture.Compress(true);
            return texture;
        }

        /// <summary>The picture as a player's build left it, or null when there is none or it was made from another PNG.</summary>
        private static Texture2D Shipped(string name, string png)
        {
            string file = Backend.PictureCache == null ? null : Path.Combine(Backend.PictureCache, ShippedFolder, name + ".bc");

            if (file == null || !File.Exists(file))
            {
                return null;
            }

            using (var reader = new BinaryReader(File.OpenRead(file)))
            {
                long source = reader.ReadInt64();
                int width = reader.ReadInt32(), height = reader.ReadInt32(), format = reader.ReadInt32(), mips = reader.ReadInt32(), length = reader.ReadInt32();

                if (source != new FileInfo(png).Length)
                {
                    return null;
                }

                var texture = new Texture2D(width, height, (TextureFormat)format, mips, true);
                texture.LoadRawTextureData(reader.ReadBytes(length));
                return texture;
            }
        }

        private const string ShippedFolder = "Nave";

        /// <summary>For a player's build: the room's pictures already compressed, since decoding and compressing them is a second of its start.</summary>
        public static int Ship(string contentRoot, string pictures)
        {
            string into = Path.Combine(pictures, ShippedFolder);
            Directory.CreateDirectory(into);
            int count = 0;

            foreach (string png in Directory.GetFiles(Path.Combine(contentRoot, "Church", "Nave"), "*.png"))
            {
                string name = Path.GetFileNameWithoutExtension(png);

                if (name.StartsWith("moon", StringComparison.Ordinal))
                {
                    continue;
                }

                Texture2D texture = Compressed(png);
                byte[] data = texture.GetRawTextureData();

                using (var writer = new BinaryWriter(File.Create(Path.Combine(into, name + ".bc"))))
                {
                    writer.Write(new FileInfo(png).Length);
                    writer.Write(texture.width);
                    writer.Write(texture.height);
                    writer.Write((int)texture.format);
                    writer.Write(texture.mipmapCount);
                    writer.Write(data.Length);
                    writer.Write(data);
                }

                UnityEngine.Object.DestroyImmediate(texture);
                count++;
            }

            return count;
        }

        private void Build(Vector2[] arch, Vector2[] window, Dictionary<string, Vector2[]> holes)
        {
            float last = first + (bays.Length * bay);

            //--- The night, so far off that it hardly moves: a tile every 1600.
            const float skyZ = -6000f;
            Patch(new Vector3(first - 4000f, -3600f, skyZ), new Vector3(last + 4000f - (first - 4000f), 0f, 0f), new Vector3(0f, 3700f, 0f), 1, 1, new Vector2(0f, 1f), new Vector2((last - first + 8000f) / 1600f, 1f - (3700f / 1000f)), _ => Ink(SkyLight));
            room.Add(Made("sky", true, float.MinValue, float.MaxValue, skyZ));

            //--- The aisle's floor, its flags the arcade's own stones laid down, and its wall.
            for (float x = first - 640f; x < last + 640f; x += 1280f)
            {
                Patch(new Vector3(x, ground, aisleZ), new Vector3(1280f, 0f, 0f), new Vector3(0f, 0f, wallZ + 4f - aisleZ), 8, 3, Vector2.zero, new Vector2(1280f / 160f, 0.9f), p => Ink(LightAt(p, InAisle * 0.8f)));
                room.Add(Made("jamb", true, x, x + 1280f, aisleZ));
                Patch(new Vector3(x, ground - 460f, aisleZ), new Vector3(1280f, 0f, 0f), new Vector3(0f, 460f, 0f), 16, 6, new Vector2(0f, 1f), new Vector2(1f, 0f), p => Ink(LightAt(p, InAisle)));
                room.Add(Made("aisle", true, x, x + 1280f, aisleZ));
            }

            for (int k = 0; k < bays.Length; k++)
            {
                float x = first + (k * bay);
                bool broken = holes.TryGetValue(bays[k], out Vector2[] hole);
                hole = broken ? hole : window;
                Thickness(arch, x, false, false);
                room.Add(Made("jamb", true, x, x + bay, wallZ - wallThick));
                //--- A broken one has no top: the wall-plate over it is gone.
                Thickness(hole, x, true, !broken);
                room.Add(Made("jamb", true, x, x + bay, wallZ - wallThick));
            }

            for (int k = 0; k < bays.Length; k++)
            {
                float x = first + (k * bay);
                Patch(new Vector3(x, cornice, wallZ), new Vector3(bay, 0f, 0f), new Vector3(0f, ground - cornice, 0f), 16, 16, new Vector2(0f, 1f), new Vector2(1f, 0f), p => Ink(LightAt(p, 1f)));
                room.Add(Made("bay_" + bays[k], false, x, x + bay, wallZ));
            }

            //--- A last pier, to close the arcade on the east wall.
            float over = east + 15f - last;
            Patch(new Vector3(last, cornice, wallZ), new Vector3(over, 0f, 0f), new Vector3(0f, ground - cornice, 0f), 2, 16, new Vector2(0f, 1f), new Vector2(over / bay, 0f), p => Ink(LightAt(p, 1f)));
            room.Add(Made("bay_s0", false, last, last + over, wallZ));
            Patch(new Vector3(last, ridge, ridgeZ), new Vector3(over, 0f, 0f), new Vector3(0f, cornice - ridge, wallZ - ridgeZ), 2, 12, new Vector2(0f, 1f), new Vector2(over / bay, 0f), p => Ink(LightAt(p, 1.3f)));
            room.Add(Made("slope", true, last, last + over, ridgeZ));

            //--- The end walls: each seen only from the room's side of it. The east one is the west one's drawing turned round.
            Patch(new Vector3(west, ridge, wallZ), new Vector3(0f, 0f, -wallZ), new Vector3(0f, ground - ridge, 0f), 10, 18, new Vector2(0f, 1f), new Vector2(1f, 0f), p => Ink(LightAt(p, 0.8f)));
            westEnd.Add(Made("end", false, west, west, wallZ));
            Patch(new Vector3(east, ridge, wallZ), new Vector3(0f, 0f, -wallZ), new Vector3(0f, ground - ridge, 0f), 10, 18, new Vector2(1f, 1f), new Vector2(0f, 0f), p => Ink(LightAt(p, 1.1f)));
            eastEnd.Add(Made("end", false, east, east, wallZ));
            //--- Its thickness, up to the tower's edge: between the two the sky showed.
            Patch(new Vector3(east, ridge, 0f), new Vector3(NaveStage.To - east, 0f, 0f), new Vector3(0f, ground - ridge, 0f), 1, 18, new Vector2(0f, 1f), new Vector2((NaveStage.To - east) / 160f, 1f - ((ground - ridge) / 512f)), p => Ink(LightAt(p, 0.5f)));
            eastEnd.Add(Made("jamb", true, east, NaveStage.To, 0f));

            //--- The ceiling's slope, its boards gone where the roof came down.
            for (int k = 0; k < bays.Length; k++)
            {
                float x = first + (k * bay);
                bool gone = bays[k][0] == 'b';
                Patch(new Vector3(x, ridge, ridgeZ), new Vector3(bay, 0f, 0f), new Vector3(0f, cornice - ridge, wallZ - ridgeZ), 8, 12, new Vector2(0f, 1f), new Vector2(1f, 0f), p => Ink(LightAt(p, 1.3f)));
                room.Add(Made(gone ? "slope_b" : "slope", !gone, x, x + bay, ridgeZ));
            }

            for (int k = 0; k <= bays.Length; k++)
            {
                //--- Those between two bays the roof fell in went with it.
                if (k > 0 && k < bays.Length && bays[k][0] == 'b' && bays[k - 1][0] == 'b')
                {
                    continue;
                }

                float x = first + (k * bay) + (pier * 0.5f);

                if (x > west + 20f && x < east - 20f)
                {
                    TieBeam(x - 27f);
                    TieBeam(x + 27f);
                }
            }

            BuildLoft();
            BuildFallen();

            //--- Read now, or the first of them to come into view would drop a frame.
            foreach (string name in new[] { "pew_back", "pew_seat", "bell_side", "bell_yoke", "bell_mouth" })
            {
                Picture(name, false);
            }
        }

        private const float PewWide = 440f, PewTall = 180f;

        /// <summary>
        /// A pile of benches behind its drawn front, made when it is first seen: the lists are what is always there, the seats' west ends and their east
        /// ones, in turn for each bench from the bottom one up, so a bench stands on the seat under it.
        /// </summary>
        private List<Piece>[] Pile(float x, float y, bool flipped)
        {
            if (piles.TryGetValue((int)x, out List<Piece>[] pile))
            {
                return pile;
            }

            pile = new[] { new List<Piece>(), new List<Piece>(), new List<Piece>() };
            var toEye = new Vector3(0f, 0f, pewDeep);
            float At(float u) { return x + (flipped ? PewWide - u : u); }

            for (int k = 0; k < pewSeats.Length; k++)
            {
                float[] seat = pewSeats[k], rows = pewRows[k];
                float v0 = 1f - (rows[0] / PewTall), v1 = 1f - (rows[1] / PewTall);
                Patch(new Vector3(x, y + rows[0], -pewDeep), new Vector3(PewWide, 0f, 0f), new Vector3(0f, rows[1] - rows[0], 0f), 6, 2, new Vector2(flipped ? 1f : 0f, v0), new Vector2(flipped ? 0f : 1f, v1), p => Ink(OnFallen(p, 0.65f)));
                pile[0].Add(Made("pew_back", false, x, x + PewWide, -pewDeep));
                Vector3 west = new Vector3(At(flipped ? seat[2] : seat[0]), y + (flipped ? seat[3] : seat[1]), -pewDeep), east = new Vector3(At(flipped ? seat[0] : seat[2]), y + (flipped ? seat[1] : seat[3]), -pewDeep);
                //--- A seat is as long as its picture is, or a piece of it.
                Patch(west, east - west, toEye, 8, 2, new Vector2(0f, 1f), new Vector2((east.x - west.x) / 400f, 0f), p => Ink(OnFallen(p, 1.05f)));
                pile[0].Add(Made("pew_seat", false, west.x, east.x, -pewDeep));

                foreach (Vector3 end in new[] { west, east })
                {
                    bool isWest = end == west;
                    Patch(end, toEye, new Vector3(0f, seat[4], 0f), 2, 1, new Vector2(0f, 0.95f), new Vector2(0.23f, 0.95f - (seat[4] / pewDeep)), p => Ink(OnFallen(p, isWest ? 0.8f : 0.55f)));
                    pile[isWest ? 1 : 2].Add(Made("pew_seat", false, end.x, end.x, -pewDeep));
                }
            }

            piles[(int)x] = pile;
            return pile;
        }

        /// <summary>The benches' depth, before the game draws their front.</summary>
        private void DrawPews(XG.VertexPositionColorTexture a, XG.VertexPositionColorTexture b, CommandBuffer commands)
        {
            List<Piece>[] pile = Pile(a.Position.X, a.Position.Y, a.TextureCoordinate.X > b.TextureCoordinate.X);

            //--- The dark on the floor under them.
            FloorDark(a.Position.X + 24f, a.Position.X + PewWide - 24f, pewDeep);
            block.SetTexture("_MainTex", Texture2D.whiteTexture);
            commands.DrawMesh(Moving(), Matrix4x4.identity, surface, 0, 0, block);

            for (int k = 0; k < pewSeats.Length; k++)
            {
                DrawPiece(pile[0][k * 2], commands);
                Piece seat = pile[0][(k * 2) + 1];
                DrawMoonlit(seat, commands);

                if (NaveStage.Middle < seat.West)
                {
                    DrawMoonlit(pile[1][k], commands);
                }
                else if (NaveStage.Middle > seat.East)
                {
                    DrawPiece(pile[2][k], commands);
                }
            }
        }

        private void DrawMoonlit(Piece piece, CommandBuffer commands)
        {
            block.SetTexture("_MainTex", piece.Texture);
            commands.DrawMesh(piece.Mesh, Matrix4x4.identity, moonlitSurface, 0, 0, block);
        }

        /// <summary>The dark under something open, from his line back.</summary>
        private void FloorDark(float x0, float x1, float deep)
        {
            const float ink = 0.42f, spread = 30f;
            Color32 full = Ink(Vector3.zero, ink), none = Ink(Vector3.zero, 0f);
            Patch(new Vector3(x0, ground, -deep), new Vector3(x1 - x0, 0f, 0f), new Vector3(0f, 0f, deep), 1, 1, Vector2.zero, Vector2.zero, _ => full);
            Patch(new Vector3(x0 - spread, ground, -deep), new Vector3(spread, 0f, 0f), new Vector3(0f, 0f, deep), 1, 1, Vector2.zero, Vector2.zero, p => p.x < x0 - 1f ? none : full);
            Patch(new Vector3(x1, ground, -deep), new Vector3(spread, 0f, 0f), new Vector3(0f, 0f, deep), 1, 1, Vector2.zero, Vector2.zero, p => p.x > x1 + 1f ? none : full);
            Patch(new Vector3(x0, ground, -deep - spread), new Vector3(x1 - x0, 0f, 0f), new Vector3(0f, 0f, spread), 1, 1, Vector2.zero, Vector2.zero, p => p.z < -deep - 1f ? none : full);
        }

        private const float BellWide = 180f, BellTall = 128f, YokeWide = 32f, YokeHalf = 13f;

        /// <summary>
        /// The fallen bell in place of its picture, lying along x: the bronze a ring at each step along it, the eye's side of it drawn from the end
        /// away from the eye to the near one, so the flare covers what is behind it; its mouth seen only from the east, its headstock a block.
        /// </summary>
        private void DrawBell(XG.VertexPositionColorTexture corner, CommandBuffer commands)
        {
            const int around = 28;
            float x = corner.Position.X + bellPad, axis = ground - 59f, top = axis - bellAxis;
            Vector3 light = new Vector3(corner.Color.R, corner.Color.G, corner.Color.B) / 255f;
            float mouth = bellProfile[bellProfile.Length - 1][0], lip = bellProfile[bellProfile.Length - 1][1];
            bool fromWest = NaveStage.Middle < x + (mouth * 0.5f);

            FloorDark(x + 60f, x + mouth - 4f, 0f - bellZ + 34f);
            block.SetTexture("_MainTex", Texture2D.whiteTexture);
            commands.DrawMesh(Moving(), Matrix4x4.identity, surface, 0, 0, block);

            if (!fromWest)
            {
                DrawYoke(x, top, light, commands);
            }

            //--- Which way round the ring the eye is: over the axis, by the lens.
            float turn = Mathf.Atan2(axis - eyeY, distance - bellZ);

            foreach (float[] ring in bellProfile)
            {
                for (int i = 0; i <= around; i++)
                {
                    float t = Mathf.Lerp(-1.75f, 1.75f, (float)i / around);
                    float round = Mathf.Abs(t) > Mathf.PI * 0.5f ? Mathf.Sign(t) : Mathf.Sin(t);
                    points.Add(new Vector3(x + ring[0], axis - (ring[1] * Mathf.Sin(turn + t)), bellZ + (ring[1] * Mathf.Cos(turn + t))));
                    uvs.Add(new Vector2(Mathf.Min(ring[0], mouth - 1f) / BellWide, 1f - ((bellAxis - (round * ring[1] * 0.985f)) / BellTall)));
                    //--- Its lip is inked, as a drawn edge is.
                    inks.Add(Ink(light * (ring == bellProfile[bellProfile.Length - 1] ? 0.1f : 1f)));
                }
            }

            for (int step = 0; step + 1 < bellProfile.Length; step++)
            {
                int r = fromWest ? bellProfile.Length - 2 - step : step;

                for (int i = 0; i < around; i++)
                {
                    int at = (r * (around + 1)) + i;
                    Quad(at, at + 1, at + around + 2, at + around + 1);
                }
            }

            block.SetTexture("_MainTex", Picture("bell_side", false));
            commands.DrawMesh(Moving(), Matrix4x4.identity, surface, 0, 0, block);

            if (NaveStage.Middle > x + mouth)
            {
                //--- Out of the light it lies in: a little darker than its side.
                float half = lip * 120f / 116f;
                Patch(new Vector3(x + mouth, axis - half, bellZ + half), new Vector3(0f, 0f, -half * 2f), new Vector3(0f, half * 2f, 0f), 1, 1, new Vector2(0f, 1f), new Vector2(1f, 0f), _ => Ink(light * 0.85f));
                block.SetTexture("_MainTex", Picture("bell_mouth", false));
                commands.DrawMesh(Moving(), Matrix4x4.identity, surface, 0, 0, block);
            }

            if (fromWest)
            {
                DrawYoke(x, top, light, commands);
            }
        }

        /// <summary>The headstock: its top, the end the eye is on, and its drawn front with the canons.</summary>
        private void DrawYoke(float x, float top, Vector3 light, CommandBuffer commands)
        {
            const float y0 = 31f, y1 = 95f, x0 = 1f, x1 = 26f;
            var toEye = new Vector3(0f, 0f, YokeHalf * 2f);
            float near = bellZ + YokeHalf, u0 = 2f / YokeWide, u1 = 12f / YokeWide, v0 = 1f - ((y0 + 2f) / BellTall), v1 = 1f - ((y1 - 2f) / BellTall);
            Patch(new Vector3(x + x0, top + y0, bellZ - YokeHalf), new Vector3(x1 - x0, 0f, 0f), toEye, 1, 1, new Vector2(u0, v0), new Vector2(u1, v0 - 0.12f), _ => Ink(light * 0.95f));
            bool west = NaveStage.Middle < x + x0;

            if (west || NaveStage.Middle > x + x1)
            {
                Patch(new Vector3(x + (west ? x0 : x1), top + y0, bellZ - YokeHalf), toEye, new Vector3(0f, y1 - y0, 0f), 1, 1, new Vector2(u0, v0), new Vector2(u1, v1), _ => Ink(light * (west ? 0.8f : 0.5f)));
            }

            Patch(new Vector3(x, top, near), new Vector3(YokeWide, 0f, 0f), new Vector3(0f, BellTall, 0f), 1, 1, new Vector2(0f, 1f), new Vector2(1f, 0f), _ => Ink(light));
            block.SetTexture("_MainTex", Picture("bell_yoke", false));
            commands.DrawMesh(Moving(), Matrix4x4.identity, surface, 0, 0, block);
        }

        /// <summary>What the moon comes down on: their own front is turned from it, so the game's lit sprite is not used for them.</summary>
        private static readonly HashSet<string> Fronts = new HashSet<string>(StringComparer.OrdinalIgnoreCase) { "BP795FALLENCEILING", "BP797TRIBUNE", "BP847FALLENROOF" };

        /// <summary>
        /// The depth of what fell in the nave and of the tribune, behind the drawn fronts, which stay the game's: the ceiling's coffered west face and
        /// the rubble's slope; the jammed roof's two sides, the end of its beam and more of the fall behind; the tribune's sides, its rail along the west one.
        /// </summary>
        private void BuildFallen()
        {
            float[] All(string name) { return Array.ConvertAll(Lists(fallen.GetProperty(name)), v => v.GetSingle()); }
            float deep = fallen.GetProperty("Deep").GetSingle();
            float heapX = fallen.GetProperty("HeapX").GetSingle(), heapY = fallen.GetProperty("HeapY").GetSingle(), rail = fallen.GetProperty("Rail").GetSingle();
            Vector2[] slope = Outline(fallen.GetProperty("Slope"));
            float[] tribune = All("Tribune"), jam = All("Jam"), back = All("JamBack");
            var toEye = new Vector3(0f, 0f, deep);

            var heap = new Solid { West = heapX, East = slope[1].x };
            FootDark(heapX, slope[1].x - 40f, deep);
            heap.Behind.Add(Made(null, false, heapX, slope[1].x, -deep));
            Patch(new Vector3(heapX, heapY, -deep), toEye, new Vector3(0f, ground - heapY, 0f), 8, 10, new Vector2(0f, 1f), new Vector2(1f, 0f), p => Ink(OnFallen(p, 1.25f)));
            heap.ToWest.Add(Made("heap_side", false, heapX, heapX, -deep));
            Patch(new Vector3(slope[0].x, slope[0].y, -deep), new Vector3(slope[1].x - slope[0].x, slope[1].y - slope[0].y, 0f), toEye, 14, 6, new Vector2(0f, 1f), new Vector2(1f, 0f), p => Ink(OnFallen(p, 1.2f)));
            heap.ToEast.Add(Made("heap_slope", false, slope[0].x, slope[1].x, -deep));
            solids.Add(heap);

            var roof = new Solid { West = jam[0], East = jam[1] };
            Patch(new Vector3(back[0], back[1], -deep), new Vector3(back[2], 0f, 0f), new Vector3(0f, back[3], 0f), 10, 14, new Vector2(0f, 1f), new Vector2(1f, 0f), p => Ink(OnFallen(p, 0.8f)));
            roof.Behind.Add(Made("jam_back", false, back[0], back[0] + back[2], -deep));

            //--- A little inside the front's ragged edge, which covers where they meet.
            foreach (float side in new[] { -1f, 1f })
            {
                float x = side < 0f ? jam[0] + 14f : jam[1] - 14f;
                List<Piece> into = side < 0f ? roof.ToWest : roof.ToEast;
                Patch(new Vector3(x, jam[2], -deep), toEye, new Vector3(0f, jam[3] - jam[2], 0f), 6, 20, new Vector2(0f, 1f), new Vector2(1f, 0f), p => Ink(OnFallen(p, 1.1f)));
                into.Add(Made("jam_side", false, x, x, -deep));
                //--- The tie-beam is as deep as it is tall.
                float end = side < 0f ? jam[0] - 4f : jam[1] + 2f;
                Patch(new Vector3(end, jam[4] - 50f, -50f), new Vector3(0f, 0f, 50f), new Vector3(0f, 50f, 0f), 1, 1, new Vector2(0f, 1f), new Vector2(0.08f, 0.5f), p => Ink(OnFallen(p, side < 0f ? 1.2f : 0.4f)));
                into.Add(Made("beam", true, end, end, -50f));
            }

            solids.Add(roof);
            jamOver = new Vector4(jam[0], jam[1], (ground - jam[4]) / fall.y, deep);

            var stand = new Solid { West = tribune[0], East = tribune[2] };
            FootDark(tribune[0], tribune[2], deep);
            stand.Behind.Add(Made(null, false, tribune[0], tribune[2], -deep));
            float tall = ground - tribune[1] + rail;
            Patch(new Vector3(tribune[0], tribune[1] - rail, -deep), toEye, new Vector3(0f, tall, 0f), 8, 8, new Vector2(0f, 1f), new Vector2(1f, 0f), p => Ink(OnFallen(p, 1.2f)));
            Piece railed = Made("tribune_side", false, tribune[0], tribune[0], -deep);
            Patch(new Vector3(tribune[2], tribune[1], -deep), toEye, new Vector3(0f, ground - tribune[1], 0f), 8, 6, new Vector2(1f, 1f - (rail / tall)), new Vector2(0f, 0f), p => Ink(OnFallen(p, 1f)));
            stand.ToEast.Add(Made("tribune_side", false, tribune[2], tribune[2], -deep));
            stand.ToWest.Add(railed);
            solids.Add(stand);
        }

        /// <summary>The light on their sides, against the room's: they stand out in it, nearer the eye than the walls.</summary>
        private const float FallenLight = 1.7f;

        /// <summary>Their fronts are the game's, by its own warm light: the sides take the room's strength but little of its blue, or they are not of one thing with them.</summary>
        private static readonly Vector3 FallenWarm = new Vector3(1.08f, 1f, 0.86f);

        private Vector3 OnFallen(Vector3 p, float share)
        {
            Vector3 light = LightAt(p, share * FallenLight);
            return Vector3.Lerp(light, FallenWarm * ((light.x * 0.3f) + (light.y * 0.59f) + (light.z * 0.11f)), 0.8f);
        }

        /// <summary>The dark on the floor round something with sides, from his line back.</summary>
        private void FootDark(float x0, float x1, float deep)
        {
            const float spread = 46f;
            Vector3[] inner = { new Vector3(x0, ground, 0f), new Vector3(x0, ground, -deep), new Vector3(x1, ground, -deep), new Vector3(x1, ground, 0f) };
            Vector3[] outer = { new Vector3(x0 - spread, ground, 0f), new Vector3(x0 - spread, ground, -deep - spread), new Vector3(x1 + spread, ground, -deep - spread), new Vector3(x1 + spread, ground, 0f) };

            for (int i = 0; i < 3; i++)
            {
                int at = points.Count;
                points.Add(inner[i]);
                points.Add(inner[i + 1]);
                points.Add(outer[i + 1]);
                points.Add(outer[i]);

                for (int k = 0; k < 4; k++)
                {
                    uvs.Add(Vector2.zero);
                    inks.Add(Ink(Vector3.zero, k < 2 ? 0.6f : 0f));
                }

                Quad(at, at + 1, at + 2, at + 3);
            }
        }

        /// <summary>Over the floor and under all that stands on it: the chest and he go before their sides.</summary>
        private void DrawFallen(DrawCall call, Matrix4x4 matrix, Vector4 xnaClip, RenderTexture target, CommandBuffer commands)
        {
            bool set = false;

            foreach (Solid solid in solids)
            {
                Piece reach = solid.Behind[0];
                float left = Mathf.Min(SeenX(reach.West, reach.Z), solid.West), right = Mathf.Max(SeenX(reach.East, reach.Z), solid.East);

                if (left > NaveStage.View.Right || right < NaveStage.View.Left)
                {
                    continue;
                }

                if (!set)
                {
                    Set(matrix, xnaClip);
                    Scissor(call, matrix, commands, target, NaveStage.From, NaveStage.To);
                    set = true;
                }

                foreach (Piece piece in solid.Behind)
                {
                    DrawPiece(piece, commands);
                }

                //--- Between its two edges the eye sees neither side; the rubble's slope, from where the eye comes over it.
                bool west = NaveStage.Middle < solid.West;

                foreach (Piece piece in west ? solid.ToWest : solid.ToEast)
                {
                    if (west || piece.West != piece.East)
                    {
                        DrawMoonlit(piece, commands);
                    }
                    else if (NaveStage.Middle > solid.East)
                    {
                        //--- An east side is turned from the moon, whose light goes east.
                        DrawPiece(piece, commands);
                    }
                }
            }

            if (set)
            {
                Scissor(call, matrix, commands, target, float.MinValue, float.MaxValue);
            }
        }

        /// <summary>
        /// The choir loft behind its drawn front: the row of posts by the arcade, the deck and its joists; the row between, which stands on the floor
        /// and is drawn after it; and the side that looks down the nave.
        /// </summary>
        private void BuildLoft()
        {
            const float wallRow = 10f, share = 0.95f;
            float wide = loftEast - loftWest;

            foreach (float x in loftPosts)
            {
                Post(x, wallZ + wallRow, 1f);
                loftBack.Add(Made("loft_post", false, x, x, wallZ));
                SoftFoot(x, loftMid, 11f, 26f);
                loftMiddle.Add(Made(null, false, x, x, loftMid));
            }

            //--- The beam under the joists' ends at the arcade, and the one on the row between.
            CrossBeam(wallZ + wallRow, 0.9f);
            loftBack.Add(Made("beam", true, loftWest, loftEast, wallZ));
            Patch(new Vector3(loftWest, loftBoards, wallZ), new Vector3(wide, 0f, 0f), new Vector3(0f, 0f, -wallZ), 12, 8, new Vector2(0f, 1f), new Vector2(1f, 0f), p => Ink(LightAt(p, share * 0.8f)));
            loftBack.Add(Made("loft_deck", false, loftWest, loftEast, wallZ));

            foreach (float x in joistAt)
            {
                Beam(x, joistWide * 0.5f, loftFoot, loftFoot - loftBoards, 0f, share, loftJoists);
            }

            foreach (float x in loftPosts)
            {
                Post(x, loftMid, 1.15f);
                loftMiddle.Add(Made("loft_post", false, x, x, loftMid));
            }

            CrossBeam(loftMid, 1.1f);
            loftMiddle.Add(Made("beam", true, loftWest, loftEast, loftMid));
            Patch(new Vector3(loftEast, loftRail, wallZ), new Vector3(0f, 0f, -wallZ), new Vector3(0f, loftBoards - loftRail, 0f), 10, 4, new Vector2(0f, 1f), new Vector2(1f, 0f), p => Ink(LightAt(p, 1.5f)));
            loftSide = Made("loft_side", false, loftEast, loftEast, wallZ);
        }

        /// <summary>A post of the loft's: round, so it is the same from wherever it is seen. Its picture has it 20 in, its brace going east.</summary>
        private void Post(float x, float z, float share)
        {
            Patch(new Vector3(x - 20f, loftBoards, z), new Vector3(120f, 0f, 0f), new Vector3(0f, ground - loftBoards, 0f), 2, 8, new Vector2(0f, 1f), new Vector2(1f, 0f), p => Ink(LightAt(p, share)));
        }

        private void CrossBeam(float z, float share)
        {
            Patch(new Vector3(loftWest, loftFoot, z), new Vector3(loftEast - loftWest, 0f, 0f), new Vector3(0f, 24f, 0f), 12, 1, new Vector2(0f, 1f), new Vector2((loftEast - loftWest) / 640f, 28f / 60f), p => Ink(LightAt(p, share)));
        }

        /// <summary>A tie-beam across the nave from the arcade to over the eye.</summary>
        private void TieBeam(float x)
        {
            Beam(x, 12f, -6f, 32f, 260f, 1f, beams);
        }

        /// <summary>A beam running from the arcade toward the eye: its two sides, of which the eye sees one, and its underside.</summary>
        private void Beam(float x, float half, float foot, float tall, float to, float share, List<Piece> into)
        {
            float length = to - wallZ;
            var along = new Vector3(0f, 0f, length);
            float tiles = length / 640f;

            foreach (float side in new[] { -1f, 1f })
            {
                Patch(new Vector3(x + (side * half), foot - tall, wallZ), along, new Vector3(0f, tall, 0f), 8, 1, new Vector2(0f, 1f), new Vector2(tiles, 28f / 60f), p => Ink(LightAt(p, share * (side < 0f ? 1.5f : 1.0f))));
                into.Add(Made("beam", true, x, side, wallZ));
            }

            Patch(new Vector3(x - half, foot, wallZ), along, new Vector3(half * 2f, 0f, 0f), 8, 1, new Vector2(0f, 28f / 60f), new Vector2(tiles, 0f), p => Ink(LightAt(p, share * 1.3f)));
            into.Add(Made("beam", true, x, 0f, wallZ));
        }

        /// <summary>An opening's inside, from the arcade's face back through the wall; the window's sill and east side have the moon on them.</summary>
        private void Thickness(Vector2[] outline, float x, bool moonlit, bool closed)
        {
            float along = 0f;

            for (int i = 0; i + 1 < outline.Length; i++)
            {
                Closed(outline[i], outline[i + 1], x, moonlit, ref along);
            }

            if (closed)
            {
                Closed(outline[outline.Length - 1], outline[0], x, true, ref along);
            }
        }

        private void Closed(Vector2 a, Vector2 b, float x, bool moonlit, ref float along)
        {
            Vector2 way = b - a;
            float length = way.magnitude;

            if (length < 0.01f)
            {
                return;
            }

            //--- The outline goes up the west side, over and down the east one, so the room's air is on its right hand.
            Vector2 inward = new Vector2(-way.y, way.x) / length;
            float facing = moonlit ? Mathf.Clamp01(-((inward.x * fall.x) + (inward.y * fall.y)) / fall.magnitude) : 0f;
            Vector3 straight = new Vector3(1.5f, 1.6f, 1.85f) * facing;
            Patch(new Vector3(x + a.x, a.y, wallZ), new Vector3(way.x, way.y, 0f), new Vector3(0f, 0f, -wallThick), 1, 2, new Vector2(0f, along / 512f), new Vector2(1f, (along + length) / 512f),
                p => Ink(LightAt(p, Mathf.Lerp(0.9f, 0.55f, (wallZ - p.z) / wallThick)) + straight), true);
            along += length;
        }

        /// <summary>A flat patch from a corner along two edges, cut in cells so its light can change over it. Its picture runs from uv0 to uv1, or turned with v along the first edge.</summary>
        private void Patch(Vector3 corner, Vector3 u, Vector3 v, int across, int down, Vector2 uv0, Vector2 uv1, Func<Vector3, Color32> light, bool turned = false)
        {
            int start = points.Count;

            for (int j = 0; j <= down; j++)
            {
                for (int i = 0; i <= across; i++)
                {
                    float s = (float)i / across, t = (float)j / down;
                    Vector3 p = corner + (u * s) + (v * t);
                    points.Add(p);
                    uvs.Add(turned ? new Vector2(Mathf.Lerp(uv0.x, uv1.x, t), Mathf.Lerp(uv0.y, uv1.y, s)) : new Vector2(Mathf.Lerp(uv0.x, uv1.x, s), Mathf.Lerp(uv0.y, uv1.y, t)));
                    inks.Add(light(p));

                    if (i < across && j < down)
                    {
                        int at = start + (j * (across + 1)) + i;
                        Quad(at, at + 1, at + across + 2, at + across + 1);
                    }
                }
            }
        }

        private void Quad(int a, int b, int c, int d)
        {
            triangles.Add(a);
            triangles.Add(b);
            triangles.Add(c);
            triangles.Add(a);
            triangles.Add(c);
            triangles.Add(d);
        }

        private void Clear()
        {
            points.Clear();
            inks.Clear();
            uvs.Clear();
            triangles.Clear();
        }

        private void Fill(Mesh mesh)
        {
            mesh.SetVertices(points);
            mesh.SetColors(inks);
            mesh.SetUVs(0, uvs);
            mesh.SetTriangles(triangles, 0, false);
            mesh.bounds = new Bounds(Vector3.zero, Vector3.one * 1e6f);
            Clear();
        }

        private Piece Made(string picture, bool tiled, float from, float to, float z)
        {
            var mesh = new Mesh { name = "nave " + picture };
            Fill(mesh);
            mesh.UploadMeshData(true);
            return new Piece { Mesh = mesh, Texture = picture == null ? Texture2D.whiteTexture : Picture(picture, tiled), West = from, East = to, Z = z };
        }

        private Mesh Moving()
        {
            if (frame != Time.frameCount)
            {
                frame = Time.frameCount;
                meshesUsed = 0;
            }

            if (meshesUsed == meshes.Count)
            {
                var made = new Mesh { name = "nave moving" };
                made.MarkDynamic();
                meshes.Add(made);
            }

            Mesh mesh = meshes[meshesUsed++];
            mesh.Clear();
            Fill(mesh);
            return mesh;
        }

        /// <summary>Draws the call's picture as the nave's, or hands it on.</summary>
        public bool Draw(DrawCall call, Texture picture, CommandBuffer commands, Matrix4x4 matrix, Vector4 xnaClip, RenderTexture target)
        {
            if (NaveStage.Share <= 0f || call.Target != null && (call.Target == NaveStage.Figures || call.Target == SquareStage.Cast || call.Target == SquareStage.Crowd)
                || !(call.Texture is XG.Texture2D texture) || !(call.Vertices is XG.VertexPositionColorTexture[] corners))
            {
                return next(call, picture, commands, matrix, xnaClip, target);
            }

            if (texture == NaveStage.Room)
            {
                Set(matrix, xnaClip);
                Scissor(call, matrix, commands, target, NaveStage.From, NaveStage.To);
                DrawRoom(commands);
                return true;
            }

            string name = NameOf(texture);

            if (Ground.Contains(name))
            {
                //--- West of the threshold's line the floor is still the square's, seen from the square's own eye.
                if (NaveStage.From > NaveStage.View.Left)
                {
                    Scissor(call, matrix, commands, target, float.MinValue, NaveStage.From);
                    next(call, picture, commands, matrix, xnaClip, target);
                }

                Set(matrix, xnaClip);
                Scissor(call, matrix, commands, target, NaveStage.From, float.MaxValue);
                DrawFloor(call, corners, picture, commands);
                return true;
            }

            if (NaveStage.On && (name == LoftFront || name == Bust) && loftFrame != Time.frameCount && LoftSeen)
            {
                //--- The row of posts between stands on the floor behind both: before whichever of them comes first.
                loftFrame = Time.frameCount;
                Set(matrix, xnaClip);
                Scissor(call, matrix, commands, target, NaveStage.From, NaveStage.To);

                foreach (Piece piece in loftMiddle)
                {
                    DrawPiece(piece, commands);
                }

                Scissor(call, matrix, commands, target, float.MinValue, float.MaxValue);
            }

            if (NaveStage.On && NaveStage.Lit && solidsFrame != Time.frameCount)
            {
                solidsFrame = Time.frameCount;
                DrawFallen(call, matrix, xnaClip, target, commands);
            }

            if (NaveStage.On && NaveStage.Lit && (name == Pews || name == Bell))
            {
                Set(matrix, xnaClip);
                Scissor(call, matrix, commands, target, NaveStage.From, NaveStage.To);

                for (int i = call.VertexOffset; i + 3 < call.VertexOffset + call.VertexCount; i += 4)
                {
                    if (name == Pews)
                    {
                        DrawPews(corners[i], corners[i + 3], commands);
                    }
                    else
                    {
                        DrawBell(corners[i], commands);
                    }
                }

                Scissor(call, matrix, commands, target, float.MinValue, float.MaxValue);

                if (name == Bell)
                {
                    return true;
                }
            }

            if (NaveStage.On && name == Column)
            {
                Set(matrix, xnaClip);

                for (int i = call.VertexOffset; i + 3 < call.VertexOffset + call.VertexCount; i += 4)
                {
                    DrawColumn(corners[i], corners[i + 3], commands);
                }

                return true;
            }

            if (NaveStage.Lit && call.Blend == XG.BlendState.AlphaBlend && !Fronts.Contains(name) && UnderMoon(call, corners))
            {
                Set(matrix, xnaClip);
                DrawLit(call, corners, picture, commands);
                return true;
            }

            return next(call, picture, commands, matrix, xnaClip, target);
        }

        /// <summary>What every shader of the room is told: the frame's matrix, the lens, the moon.</summary>
        private void Set(Matrix4x4 matrix, Vector4 xnaClip)
        {
            if (moon == null)
            {
                moon = new Texture2D(2, 2, TextureFormat.R8, false, true) { name = "nave moon" };
                moon.LoadImage(File.ReadAllBytes(Path.Combine(folder, "moon.png")), true);
                moonDeck = new Texture2D(2, 2, TextureFormat.R8, false, true) { name = "nave moon through the loft" };
                moonDeck.LoadImage(File.ReadAllBytes(Path.Combine(folder, "moon_deck.png")), true);
            }

            block.Clear();
            block.SetMatrix("_XnaMatrix", matrix);
            block.SetVector("_XnaClip", xnaClip);
            block.SetVector("_NaveLens", new Vector4(NaveStage.Middle, NaveStage.Share, eyeY, distance));
            block.SetVector("_MoonFall", new Vector4(fall.x, fall.y, wallZ, NaveStage.Moon));
            //--- LoadImage keeps Unity's rows, the picture's top at v 1: counted from its foot up.
            block.SetVector("_MoonArea", new Vector4(first, moonFoot, bay * bays.Length, moonTop - moonFoot));
            block.SetVector("_MoonInk", MoonInk);
            block.SetTexture("_MoonTex", moon);

            if (LoftSeen)
            {
                block.SetTexture("_DeckTex", moonDeck);
                block.SetVector("_DeckArea", deckArea);
                block.SetVector("_Loft", new Vector4(loftBoards, loftEast, 0f, 0f));
            }
        }

        /// <summary>The loft or what the moon does under it can be in the view: only then does a shader look its deck up.</summary>
        private bool LoftSeen
        {
            get { return NaveStage.View.Left < loftEast + 400f; }
        }

        private static void Scissor(DrawCall call, Matrix4x4 matrix, CommandBuffer commands, RenderTexture target, float from, float to)
        {
            float Pixel(float x) { return Mathf.Clamp(Mathf.Round(call.Viewport.X + ((((x * matrix.m00) + matrix.m30) * 0.5f + 0.5f) * call.Viewport.Width)), 0f, target.width); }
            float left = from == float.MinValue ? 0f : Pixel(from), right = to == float.MaxValue ? target.width : Pixel(to);
            commands.EnableScissorRect(new Rect(left, 0f, Mathf.Max(0f, right - left), target.height));
        }

        private float SeenX(float x, float z)
        {
            return x + (z / (distance - z) * (x - NaveStage.Middle));
        }

        private void DrawRoom(CommandBuffer commands)
        {
            foreach (Piece piece in room)
            {
                if (piece.West == float.MinValue || (SeenX(piece.West, piece.Z) < NaveStage.View.Right && SeenX(piece.East, piece.Z) > NaveStage.View.Left)
                    || (SeenX(piece.West, wallZ) < NaveStage.View.Right && SeenX(piece.East, wallZ) > NaveStage.View.Left))
                {
                    DrawPiece(piece, commands);
                }
            }

            foreach (Piece piece in NaveStage.Middle > west ? westEnd : eastEnd)
            {
                DrawPiece(piece, commands);
            }

            if (NaveStage.Middle > west && NaveStage.Middle < east)
            {
                foreach (Piece piece in eastEnd)
                {
                    DrawPiece(piece, commands);
                }
            }

            DrawAcross(beams, commands);

            if (LoftSeen)
            {
                //--- From the west its side is seen from within, past the deck; from the east it stands before all of it.
                if (NaveStage.Middle < loftEast)
                {
                    DrawPiece(loftSide, commands);
                }

                foreach (Piece piece in loftBack)
                {
                    DrawPiece(piece, commands);
                }

                DrawAcross(loftJoists, commands);

                if (NaveStage.Middle >= loftEast)
                {
                    DrawPiece(loftSide, commands);
                }
            }

            if (dusty != null)
            {
                Air(NaveStage.View.Left, NaveStage.View.Top, NaveStage.View.Right, AirFoot);
                block.SetTexture("_MainTex", dusty);
                block.SetVector("_BeamInk", BeamInk);

                if (points.Count > 0)
                {
                    commands.DrawMesh(Moving(), Matrix4x4.identity, air, 0, 1, block);
                }
            }
        }

        /// <summary>Beams that run toward the eye, from the furthest aside in, so each covers the next one out; three pieces to a beam, and of its sides only the one the eye sees.</summary>
        private void DrawAcross(List<Piece> all, CommandBuffer commands)
        {
            int right = all.Count - 3, left = 0;

            while (left <= right)
            {
                bool fromLeft = NaveStage.Middle - all[left].West > all[right].West - NaveStage.Middle;
                int at = fromLeft ? left : right;
                left += fromLeft ? 3 : 0;
                right -= fromLeft ? 0 : 3;
                Piece beam = all[at];

                //--- Its near end is seen furthest out.
                if (Mathf.Abs(beam.West - NaveStage.Middle) * 0.7f < (NaveStage.View.Width * 0.5f) + 60f)
                {
                    DrawPiece(all[NaveStage.Middle < beam.West ? at : at + 1], commands);
                    DrawPiece(all[at + 2], commands);
                }
            }
        }

        private void DrawPiece(Piece piece, CommandBuffer commands)
        {
            block.SetTexture("_MainTex", piece.Texture);
            commands.DrawMesh(piece.Mesh, Matrix4x4.identity, surface, 0, 0, block);
        }

        /// <summary>Where the light in the air ends in the view: from there down the floor is drawn over it.</summary>
        private float AirFoot
        {
            get { return Mathf.Clamp(ground - FloorFar + 16f, NaveStage.View.Top, NaveStage.View.Bottom); }
        }

        /// <summary>A piece of the view, with its place in the whole of it.</summary>
        private void Air(float left, float top, float right, float foot)
        {
            if (right <= left || foot <= top)
            {
                return;
            }

            X.Rectangle view = NaveStage.View;
            int at = points.Count;

            for (int i = 0; i < 4; i++)
            {
                var p = new Vector3(i == 1 || i == 2 ? right : left, i < 2 ? top : foot);
                points.Add(p);
                uvs.Add(new Vector2((p.x - view.Left) / view.Width, (p.y - view.Top) / view.Height));
                inks.Add(new Color32(255, 255, 255, 255));
            }

            Quad(at, at + 1, at + 2, at + 3);
        }

        /// <summary>The figures are drawn and the frame is not yet begun: the light in the air, half a pixel to the world's, is soft and has no edge to show it.</summary>
        public void DrawBeams(CommandBuffer commands, Vector4 xnaClip)
        {
            const float density = 0.5f;
            X.Rectangle view = NaveStage.View;
            int w = Mathf.CeilToInt(Game2x4.DesignWidth * density), h = Mathf.CeilToInt(768f * density);

            if (dusty == null)
            {
                dusty = new RenderTexture(w, h, 0, RenderTextureFormat.RHalf, RenderTextureReadWrite.Linear) { name = "Patria nave beams", filterMode = FilterMode.Bilinear, wrapMode = TextureWrapMode.Clamp };
                dusty.Create();
            }

            Matrix4x4 matrix = Matrix4x4.identity;
            matrix.m00 = 2f / view.Width;
            matrix.m30 = -1f - (view.Left * matrix.m00);
            matrix.m11 = -2f / view.Height;
            matrix.m31 = 1f - (view.Top * matrix.m11);
            foreach (Material material in new[] { floor, lit, moonlitSurface })
            {
                if (material.IsKeywordEnabled("NAVE_LOFT") != LoftSeen)
                {
                    if (LoftSeen)
                    {
                        material.EnableKeyword("NAVE_LOFT");
                    }
                    else
                    {
                        material.DisableKeyword("NAVE_LOFT");
                    }
                }
            }

            Set(matrix, xnaClip);
            commands.SetRenderTarget(dusty);
            commands.DisableScissorRect();
            commands.SetViewport(new Rect(0f, 0f, w, h));
            float deck = view.Top, across = view.Left;

            if (LoftSeen)
            {
                //--- Only down from the deck and west of where its shadow ends can it be in the light's way; forty looks a pixel, so nowhere else.
                float ends = loftEast + (fall.x * (ground - loftBoards) / fall.y) + 4f;
                deck = Mathf.Clamp(loftBoards, view.Top, AirFoot);
                across = Mathf.Clamp(Mathf.Max(ends, SeenX(ends, wallZ)), view.Left, view.Right);
                Air(view.Left, view.Top, view.Right, deck);
            }

            Air(across, deck, view.Right, AirFoot);

            if (points.Count > 0)
            {
                commands.DrawMesh(Moving(), Matrix4x4.identity, air, 0, 0, block);
            }

            Air(view.Left, deck, across, AirFoot);

            if (points.Count > 0)
            {
                commands.DrawMesh(Moving(), Matrix4x4.identity, airUnder, 0, 0, block);
            }
        }

        /// <summary>The floor's quads cut in rows and laid back on the plane. Straight before the eye the drawing is the drawing; only aside does it lean.</summary>
        private void DrawFloor(DrawCall call, XG.VertexPositionColorTexture[] corners, Texture picture, CommandBuffer commands)
        {
            for (int i = call.VertexOffset; i + 3 < call.VertexOffset + call.VertexCount; i += 4)
            {
                XG.VertexPositionColorTexture a = corners[i], b = corners[i + 3];
                float top = a.Position.Y - ground, foot = b.Position.Y - ground;
                //--- Its first piece runs on from the square and is deeper there: inside, only from the arcade's foot.
                AddRows(a, b, top, foot, Mathf.Max(top, -FloorFar), Mathf.Min(foot, Near));
                AddRows(a, b, top, foot, Mathf.Max(top, Near), foot);
            }

            if (points.Count == 0)
            {
                return;
            }

            bool figures = NaveStage.On && NaveStage.Figures?.Native is RenderTexture;
            block.SetTexture("_MainTex", picture);
            block.SetVector("_Floor", Vector4.Lerp(new Vector4(1f, 1f, FloorLight.z, 0f), FloorLight, NaveStage.Middle > east ? Mathf.Clamp01(1f - ((NaveStage.Middle - east) / 600f)) : 1f));
            block.SetTexture("_FiguresTex", figures ? (Texture)(RenderTexture)NaveStage.Figures.Native : Texture2D.blackTexture);
            block.SetVector("_Figures", new Vector4(NaveStage.FiguresAt.X, NaveStage.FiguresAt.Y, 1f / NaveStage.FiguresWide, 1f / NaveStage.FiguresHigh));
            block.SetVector("_JamOver", jamOver);
            commands.DrawMesh(Moving(), Matrix4x4.identity, floor, 0, 0, block);
        }

        private void AddRows(XG.VertexPositionColorTexture a, XG.VertexPositionColorTexture b, float top, float foot, float y0, float y1)
        {
            //--- Nothing of it west of the end wall, where it is the street's.
            float from = Mathf.Max(a.Position.X, west), width = b.Position.X - a.Position.X;

            if (y1 <= y0 || from >= b.Position.X)
            {
                return;
            }

            float u = Mathf.Lerp(a.TextureCoordinate.X, b.TextureCoordinate.X, (from - a.Position.X) / width);
            int rows = Mathf.CeilToInt((y1 - y0) / Row);
            var ink = new Color32(a.Color.R, a.Color.G, a.Color.B, a.Color.A);

            for (int r = 0; r <= rows; r++)
            {
                float down = Mathf.Lerp(y0, y1, (float)r / rows);
                float v = Mathf.Lerp(a.TextureCoordinate.Y, b.TextureCoordinate.Y, (down - top) / (foot - top));
                int at = points.Count;
                points.Add(OnFloor(from, down));
                points.Add(OnFloor(b.Position.X, down));
                uvs.Add(new Vector2(u, v));
                uvs.Add(new Vector2(b.TextureCoordinate.X, v));
                inks.Add(ink);
                inks.Add(ink);

                if (r < rows)
                {
                    Quad(at, at + 1, at + 3, at + 2);
                }
            }
        }

        /// <summary>A point of the drawn floor in game space: on the plane down to its near edge, and under that on the earth's face.</summary>
        private Vector3 OnFloor(float x, float down)
        {
            float eye = ground - eyeY;
            float on = Mathf.Min(down, Near);
            return new Vector3(x, ground + ((down - on) / (1f + (on / eye))), distance * on / (eye + on));
        }

        /// <summary>True when the call has something where a beam comes down to his line: only that needs the moon looked up.</summary>
        private bool UnderMoon(DrawCall call, XG.VertexPositionColorTexture[] corners)
        {
            float slip = -wallZ;
            float top = moonTop + (fall.y * slip), foot = moonFoot + (fall.y * slip);

            for (int i = call.VertexOffset; i + 3 < call.VertexOffset + call.VertexCount; i += 4)
            {
                X.Vector3 a = corners[i].Position, b = corners[i + 1].Position, c = corners[i + 2].Position, d = corners[i + 3].Position;
                float left = Mathf.Min(Mathf.Min(a.X, b.X), Mathf.Min(c.X, d.X)), right = Mathf.Max(Mathf.Max(a.X, b.X), Mathf.Max(c.X, d.X));

                if (Mathf.Max(Mathf.Max(a.Y, b.Y), Mathf.Max(c.Y, d.Y)) < top || Mathf.Min(Mathf.Min(a.Y, b.Y), Mathf.Min(c.Y, d.Y)) > foot)
                {
                    continue;
                }

                foreach (NaveStage.Opening opening in NaveStage.Openings)
                {
                    float at = opening.At.X + (fall.x * slip);

                    if (left < at + 190f && right > at - 190f)
                    {
                        return true;
                    }
                }
            }

            return false;
        }

        private void DrawLit(DrawCall call, XG.VertexPositionColorTexture[] corners, Texture picture, CommandBuffer commands)
        {
            for (int i = call.VertexOffset; i + 3 < call.VertexOffset + call.VertexCount; i += 4)
            {
                int at = points.Count;

                for (int k = 0; k < 4; k++)
                {
                    XG.VertexPositionColorTexture c = corners[i + k];
                    points.Add(new Vector3(c.Position.X, c.Position.Y, c.Position.Z));
                    inks.Add(new Color32(c.Color.R, c.Color.G, c.Color.B, c.Color.A));
                    uvs.Add(new Vector2(c.TextureCoordinate.X, c.TextureCoordinate.Y));
                }

                Quad(at, at + 1, at + 3, at + 2);
            }

            block.SetTexture("_MainTex", picture);
            block.SetVector("_MoonInk", MoonInk * 0.5f);
            commands.DrawMesh(Moving(), Matrix4x4.identity, lit, 0, 0, block);
        }

        /// <summary>His column's Depth, 1.18, as a place in the room; its drawing is the size it is seen at there.</summary>
        private const float ColumnNear = 1.18f, ColumnTall = 1500f, ColumnWide = 150f, PlinthTall = 33f, TorusTall = 58f;

        /// <summary>The dark a thing stands in: soft on the floor round its foot.</summary>
        private void SoftFoot(float x, float z, float half, float spread)
        {
            Vector3[] inner = { new Vector3(x - half, ground, z - half), new Vector3(x + half, ground, z - half), new Vector3(x + half, ground, z + half), new Vector3(x - half, ground, z + half) };

            for (int i = 0; i < 4; i++)
            {
                Vector3 p = inner[i], q = inner[(i + 1) % 4], c = new Vector3(x, ground, z);
                int at = points.Count;
                points.Add(p);
                points.Add(q);
                points.Add(c + ((q - c) * (1f + (spread / half))));
                points.Add(c + ((p - c) * (1f + (spread / half))));

                for (int k = 0; k < 4; k++)
                {
                    uvs.Add(Vector2.zero);
                    inks.Add(Ink(Vector3.zero, k < 2 ? 0.6f : 0f));
                }

                Quad(at, at + 1, at + 2, at + 3);
            }
        }

        /// <summary>One of the columns, from where the game would have drawn its picture: the plinth's block, and the shaft turned from the drawing's outline.</summary>
        private void DrawColumn(XG.VertexPositionColorTexture a, XG.VertexPositionColorTexture b, CommandBuffer commands)
        {
            float x = (((a.Position.X + b.Position.X) * 0.5f) + ((ColumnNear - 1f) * NaveStage.Middle)) / ColumnNear;
            float z = distance * (ColumnNear - 1f) / ColumnNear;
            float ink = a.Color.R / 255f;
            float half = (ColumnWide * 0.5f - 4f) / ColumnNear, step = PlinthTall / ColumnNear;
            Texture2D drawing = Picture("column", false);
            Vector3 light = Vector3.one * ink;

            SoftFoot(x, z, half, 34f);
            block.SetTexture("_MainTex", Texture2D.whiteTexture);
            commands.DrawMesh(Moving(), Matrix4x4.identity, surface, 0, 0, block);

            //--- The plinth: the side the eye is on, darker on the east, then its top and its face.
            float side = NaveStage.Middle > x ? 1f : -1f;
            float v0 = PlinthTall / ColumnTall, u0 = 5f / ColumnWide, u1 = 1f - u0;
            Patch(new Vector3(x + (side * half), ground - step, z - half), new Vector3(0f, 0f, half * 2f), new Vector3(0f, step, 0f), 1, 1, new Vector2(u0, v0), new Vector2(u1, 0f), _ => Ink(light * (side > 0f ? 0.5f : 0.95f)));
            Patch(new Vector3(x - half, ground - step, z - half), new Vector3(half * 2f, 0f, 0f), new Vector3(0f, 0f, half * 2f), 1, 1, new Vector2(0.3f, 45f / ColumnTall), new Vector2(0.4f, 40f / ColumnTall), _ => Ink(light * 0.8f));
            Patch(new Vector3(x - half, ground - step, z + half), new Vector3(half * 2f, 0f, 0f), new Vector3(0f, step, 0f), 1, 1, new Vector2(u0, v0), new Vector2(u1, 0f), _ => Ink(light));

            //--- The shaft: at each height a half ring facing the eye, as far out as the drawing's ink. The drawing turns with the stone in the
            //--- middle and stays at the outline, where its contour is the edge of what is seen.
            const int around = 20;
            float turn = Mathf.Atan2(NaveStage.Middle - x, distance - z);
            int row = -1;

            for (int r = 0; r < profile.Length; r++)
            {
                float down = Mathf.Min(profile[r][0], ColumnTall - PlinthTall);
                float y = ground - ((ColumnTall - down) / ColumnNear);

                //--- Only what the view can show of so tall a thing.
                if (r + 1 < profile.Length && (ground - ((ColumnTall - profile[r + 1][0]) / ColumnNear)) * ColumnNear < NaveStage.View.Top - 40f + ((ColumnNear - 1f) * eyeY))
                {
                    continue;
                }

                bool torus = down >= ColumnTall - TorusTall;
                float left = profile[r][1], right = profile[r][2], reach = (left + right) * 0.5f / ColumnNear;

                if (torus)
                {
                    //--- Rounded: a drawn moulding is as wide at its joints as at its middle.
                    float t = ((ColumnTall - PlinthTall - down) / (TorusTall - PlinthTall) * 2f) - 1f;
                    reach = Mathf.Lerp(54f, 65f, Mathf.Sqrt(Mathf.Clamp01(1f - (t * t)))) / ColumnNear;
                }

                int at = points.Count;

                for (int i = 0; i <= around; i++)
                {
                    float t = ((float)i / around * Mathf.PI) - (Mathf.PI * 0.5f);
                    float seen = Mathf.Sin(t + (turn * Mathf.Cos(t) * Mathf.Cos(t)));
                    points.Add(new Vector3(x + (reach * Mathf.Sin(turn + t)), y, z + (reach * Mathf.Cos(turn + t))));
                    uvs.Add(new Vector2(((ColumnWide * 0.5f) + (seen * (seen < 0f ? left : right))) / ColumnWide, 1f - (down / ColumnTall)));
                    //--- The rounded moulding has no shade of its own in the drawing.
                    inks.Add(Ink(light * (torus ? Moulding(seen, down) : 1f)));

                    if (i < around && row >= 0)
                    {
                        Quad(row + i, row + i + 1, at + i + 1, at + i);
                    }
                }

                row = at;

                if (down >= ColumnTall - PlinthTall)
                {
                    break;
                }
            }

            block.SetTexture("_MainTex", drawing);
            commands.DrawMesh(Moving(), Matrix4x4.identity, surface, 0, 0, block);
        }

        /// <summary>The rounded moulding has no shade or contour of its own in the drawing: darker away from the light, inked at its joints and its edges.</summary>
        private static float Moulding(float seen, float down)
        {
            float joint = Mathf.Min(down - (ColumnTall - TorusTall), ColumnTall - PlinthTall - down);
            return joint < 1.5f || Mathf.Abs(seen) > 0.985f ? 0.08f : Mathf.Lerp(1f, 0.4f, Mathf.Clamp01((seen + 0.1f) * 1.2f));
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
