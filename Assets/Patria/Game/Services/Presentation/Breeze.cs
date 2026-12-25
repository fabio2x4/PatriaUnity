using System;
using System.Collections.Generic;
using System.Text.Json;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Services;

namespace PMGuanabo2x4
{
    /// <summary>How one picture gives in the wind (Content/Breeze.json): how far a gust turns it, and which end it is held by.</summary>
    public sealed class BendModel
    {
        /// <summary>Degrees the strongest gust turns it about its held end, at a lull's wind.</summary>
        public float Lean { get; set; }

        /// <summary>Held at its top and free at its foot: a hanging frond, a liana.</summary>
        public bool Hangs { get; set; }
    }

    /// <summary>Plants in the wind like the penca's Sway: each turned whole about its foot, still between its own gusts, which come at its own times. No new textures.</summary>
    public static class Breeze
    {
        private sealed class BreezeFile
        {
            public Dictionary<string, BendModel> Pictures { get; set; }
        }

        private static BreezeFile file;

        /// <summary>Seconds a gust's push and settle last.</summary>
        private const float GustSeconds = 4.5f;

        /// <summary>Set by the level as it loads: true in a chapter whose file says Breeze.</summary>
        public static bool On { get; set; }

        /// <summary>The give for a picture by its name, or null when it stands still.</summary>
        public static BendModel Picture(string name)
        {
            return On && name != null && Load().Pictures.TryGetValue(name, out BendModel bend) && bend.Lean > 0.0f ? bend : null;
        }

        /// <summary>The give for one placed picture: its own Lean over the table's, 0 keeping it still.</summary>
        public static BendModel Of(StillObjectModel model)
        {
            if (!On || model == null)
            {
                return null;
            }

            BendModel table = Picture(model.TextureName);

            if (!model.Lean.HasValue)
            {
                return table;
            }

            return model.Lean.Value <= 0.0f ? null : new BendModel { Lean = model.Lean.Value, Hangs = table?.Hangs ?? false };
        }

        /// <summary>Radians it is turned now: the gusts of its own slots, a push east then a settling wobble, nothing between.</summary>
        public static float Turn(BendModel bend, int seed)
        {
            float t = DepthProp.Clock;
            float slot = 6.0f + (6.0f * Unit(seed, 1));
            float shifted = t + (slot * Unit(seed, 2));
            int k = (int)Math.Floor(shifted / slot);
            float omega = MathHelper.TwoPi * (0.45f + (0.35f * Unit(seed, 3)));
            //--- The first push's crest, so the strongest gust turns it by Lean.
            float crest = (float)Math.Atan(omega / 1.1f) / omega;
            float peak = (float)Math.Sin(omega * crest) * (float)Math.Exp(-1.1f * crest);
            float sum = 0.0f;

            //--- A gust starts in its slot and may run into the next, so the one before is summed too.
            for (int i = k - 1; i <= k; i++)
            {
                if (Unit(seed, i * 4 + 11) < 0.25f)
                {
                    continue;
                }

                float u = shifted - ((i * slot) + ((slot - 2.0f) * Unit(seed, i * 4 + 12)));
                if (u <= 0.0f || u >= GustSeconds)
                {
                    continue;
                }

                float strength = 0.4f + (0.6f * Unit(seed, i * 4 + 13));
                float fade = MathHelper.Clamp((GustSeconds - u) / 0.6f, 0.0f, 1.0f);
                sum += strength * (float)Math.Sin(omega * u) * (float)Math.Exp(-1.1f * u) * fade;
            }

            float turn = MathHelper.ToRadians(bend.Lean) * MathHelper.Clamp(DepthProp.Wind, 0.3f, 1.8f) * sum / peak;
            return bend.Hangs ? -turn : turn;
        }

        /// <summary>A plant's seed by where it stands, so two never share their gusts.</summary>
        public static int Seed(Vector2 position)
        {
            return ((int)position.X * 73856093) ^ ((int)position.Y * 19349663);
        }

        /// <summary>Draws a picture turned whole about the middle of its held end; cutout and wash, when given, go just behind it.</summary>
        public static void Draw(SpriteBatch batch, Texture2D picture, Vector2 at, float scale, Color ink, SpriteEffects flip, float depth, BendModel bend, int seed,
            Texture2D cutout = null, Color wash = default)
        {
            Vector2 origin = new Vector2(picture.Width * 0.5f, bend.Hangs ? 0.0f : picture.Height);
            Vector2 where = at + (origin * scale);
            float turn = Turn(bend, seed);

            batch.Draw(picture, where, null, ink, turn, origin, scale, flip, depth);

            if (cutout != null && wash.A > 0)
            {
                batch.Draw(cutout, where, null, wash, turn, origin, scale, flip, Math.Max(0.0f, depth - Depths.Part));
            }
        }

        /// <summary>A number in [0, 1) fixed by a plant's seed and a key.</summary>
        private static float Unit(int seed, int key)
        {
            uint h = (uint)seed ^ ((uint)key * 0x9E3779B9u);
            h ^= h >> 16;
            h *= 0x7FEB352Du;
            h ^= h >> 15;
            h *= 0x846CA68Bu;
            h ^= h >> 16;
            return (h & 0xFFFFFF) / (float)0x1000000;
        }

        /// <summary>Read once; an unreadable file leaves every plant still and says so on the console.</summary>
        private static BreezeFile Load()
        {
            if (file != null)
            {
                return file;
            }

            try
            {
                file = JsonSerializer.Deserialize<BreezeFile>(ContentPaths.ReadText("Breeze.json"), new JsonSerializerOptions { PropertyNameCaseInsensitive = true, ReadCommentHandling = JsonCommentHandling.Skip });
            }
            catch (Exception e)
            {
                Game2x4.SecondaryConsole = "Breeze.json: " + e.Message;
            }

            file ??= new BreezeFile();
            file.Pictures = new Dictionary<string, BendModel>(file.Pictures ?? new Dictionary<string, BendModel>(), StringComparer.OrdinalIgnoreCase);
            return file;
        }
    }
}
