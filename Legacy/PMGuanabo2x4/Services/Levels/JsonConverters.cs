using System;
using System.Text.Json;
using System.Text.Json.Serialization;
using Microsoft.Xna.Framework;
using PMGuanabo2x4.Models;

namespace PMGuanabo2x4.Services.Levels
{
    /// <summary>Writes a Range as [min, max], matching the Vector2 form.</summary>
    public sealed class RangeConverter : JsonConverter<RangeModel>
    {
        public override RangeModel Read(ref Utf8JsonReader reader, Type typeToConvert, JsonSerializerOptions options)
        {
            //--- A bare number is a range with no spread, which is most of them.
            if (reader.TokenType == JsonTokenType.Number)
            {
                float only = reader.GetSingle();
                return new RangeModel(only, only);
            }

            if (reader.TokenType != JsonTokenType.StartArray)
            {
                throw new JsonException("Expected [min, max] or a single number for a range.");
            }

            reader.Read();
            float min = reader.GetSingle();
            reader.Read();
            float max = reader.GetSingle();
            reader.Read();
            return new RangeModel(min, max);
        }

        public override void Write(Utf8JsonWriter writer, RangeModel value, JsonSerializerOptions options)
        {
            if (value.Min == value.Max)
            {
                writer.WriteNumberValue(value.Min);
                return;
            }

            writer.WriteStartArray();
            writer.WriteNumberValue(value.Min);
            writer.WriteNumberValue(value.Max);
            writer.WriteEndArray();
        }
    }

    /// <summary>
    /// Writes a Vector2 as [x, y] so level files stay readable by hand.
    /// </summary>
    public sealed class Vector2Converter : JsonConverter<Vector2>
    {
        public override Vector2 Read(ref Utf8JsonReader reader, Type typeToConvert, JsonSerializerOptions options)
        {
            if (reader.TokenType != JsonTokenType.StartArray)
            {
                throw new JsonException("Expected [x, y] for Vector2.");
            }

            reader.Read();
            float x = reader.GetSingle();
            reader.Read();
            float y = reader.GetSingle();
            reader.Read();
            return new Vector2(x, y);
        }

        public override void Write(Utf8JsonWriter writer, Vector2 value, JsonSerializerOptions options)
        {
            writer.WriteStartArray();
            writer.WriteNumberValue(value.X);
            writer.WriteNumberValue(value.Y);
            writer.WriteEndArray();
        }
    }

    /// <summary>
    /// Writes a Point as [x, y], matching the Vector2 form.
    /// </summary>
    public sealed class PointConverter : JsonConverter<Point>
    {
        public override Point Read(ref Utf8JsonReader reader, Type typeToConvert, JsonSerializerOptions options)
        {
            if (reader.TokenType != JsonTokenType.StartArray)
            {
                throw new JsonException("Expected [x, y] for Point.");
            }

            reader.Read();
            int x = reader.GetInt32();
            reader.Read();
            int y = reader.GetInt32();
            reader.Read();
            return new Point(x, y);
        }

        public override void Write(Utf8JsonWriter writer, Point value, JsonSerializerOptions options)
        {
            writer.WriteStartArray();
            writer.WriteNumberValue(value.X);
            writer.WriteNumberValue(value.Y);
            writer.WriteEndArray();
        }
    }
}
