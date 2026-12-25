using System;
using System.Collections.Generic;
using System.IO;
using System.Reflection;
using System.Text.Json;
using System.Text.Json.Serialization;
using PMGuanabo2x4.Services;
using PMGuanabo2x4.Sprites.Characters;

namespace PMGuanabo2x4.Services.Levels
{
    /// <summary>
    /// Lets a level name a character instead of spelling one out. "Character": "aura" reads
    /// Content/Characters/aura.json; an object with a Base does the same and then applies whatever
    /// else it names on top, so one instance can differ without the cast being copied; an object
    /// without a Base is still read as it always was.
    /// </summary>
    public sealed class CharacterConverter : JsonConverter<Character>
    {
        /// <summary>The cast, by file name. Text rather than objects: every instance gets its own.</summary>
        private static readonly Dictionary<string, string> Cast = new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase);

        /// <summary>Guards a character file that names itself, or two that name each other.</summary>
        [ThreadStatic]
        private static int depth;

        public override Character Read(ref Utf8JsonReader reader, Type typeToConvert, JsonSerializerOptions options)
        {
            if (reader.TokenType == JsonTokenType.String)
            {
                return Named(reader.GetString(), options);
            }

            using (JsonDocument document = JsonDocument.ParseValue(ref reader))
            {
                JsonElement element = document.RootElement;

                if (!element.TryGetProperty("Base", out JsonElement baseName) || baseName.ValueKind != JsonValueKind.String)
                {
                    return element.Deserialize<Character>(Bare(options));
                }

                Character character = Named(baseName.GetString(), options);
                Overlay(character, element, options);
                return character;
            }
        }

        public override void Write(Utf8JsonWriter writer, Character value, JsonSerializerOptions options)
        {
            JsonSerializer.Serialize(writer, value, Bare(options));
        }

        /// <summary>Reads one of the cast. A name nothing answers to is a level that will not load.</summary>
        private static Character Named(string name, JsonSerializerOptions options)
        {
            if (string.IsNullOrWhiteSpace(name))
            {
                throw new JsonException("A character name is empty.");
            }

            if (depth > 4)
            {
                throw new JsonException("Character '" + name + "' is based on itself.");
            }

            string text;

            if (!Cast.TryGetValue(name, out text))
            {
                if (!ContentPaths.Exists("Characters", name + ".json"))
                {
                    throw new JsonException("No character named '" + name + "' in Content/Characters.");
                }

                text = ContentPaths.ReadText("Characters", name + ".json");
                Cast[name] = text;
            }

            depth++;

            try
            {
                //--- Through the full options, so a character file may itself name a Base.
                return JsonSerializer.Deserialize<Character>(text, options);
            }
            finally
            {
                depth--;
            }
        }

        /// <summary>
        /// Copies across only the properties the level actually wrote. Deserialising the override
        /// on its own cannot do this: an absent number and a zero arrive looking the same.
        /// </summary>
        private static void Overlay(Character character, JsonElement element, JsonSerializerOptions options)
        {
            foreach (JsonProperty written in element.EnumerateObject())
            {
                if (string.Equals(written.Name, "Base", StringComparison.OrdinalIgnoreCase))
                {
                    continue;
                }

                PropertyInfo property = typeof(Character).GetProperty(written.Name, BindingFlags.Public | BindingFlags.Instance | BindingFlags.IgnoreCase);

                if (property == null || !property.CanWrite)
                {
                    throw new JsonException("Character override names '" + written.Name + "', which no character has.");
                }

                property.SetValue(character, written.Value.Deserialize(property.PropertyType, options));
            }
        }

        /// <summary>The same options without this converter, so reading an object does not recurse.</summary>
        private static JsonSerializerOptions Bare(JsonSerializerOptions options)
        {
            JsonSerializerOptions bare = new JsonSerializerOptions(options);

            for (int i = bare.Converters.Count - 1; i >= 0; i--)
            {
                if (bare.Converters[i] is CharacterConverter)
                {
                    bare.Converters.RemoveAt(i);
                }
            }

            return bare;
        }
    }
}
