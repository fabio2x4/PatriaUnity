using System;
using System.Collections.Generic;
using System.Text.Json;
using Microsoft.Xna.Framework;
using PMGuanabo2x4.Services;

namespace PMGuanabo2x4.Creatures
{
    /// <summary>A cut-out rig's file beside its images (Content/Images/prefix.rig.json): each part's pivot and the points other parts hang
    /// from, in that part's own pixels, and any plain numbers and names besides (a person's pose at rest, the name of its cane).</summary>
    internal sealed class RigFile
    {
        private readonly Dictionary<string, Dictionary<string, Vector2>> parts = new Dictionary<string, Dictionary<string, Vector2>>();
        private readonly Dictionary<string, float> numbers = new Dictionary<string, float>();
        private readonly Dictionary<string, string> names = new Dictionary<string, string>();

        public RigFile(string prefix)
        {
            using JsonDocument doc = JsonDocument.Parse(ContentPaths.ReadText("Images", prefix + ".rig.json"));

            foreach (JsonProperty part in doc.RootElement.GetProperty("Parts").EnumerateObject())
            {
                var points = new Dictionary<string, Vector2>();
                foreach (JsonProperty p in part.Value.EnumerateObject())
                {
                    points[p.Name] = new Vector2(p.Value[0].GetSingle(), p.Value[1].GetSingle());
                }
                parts[part.Name] = points;
            }

            foreach (JsonProperty p in doc.RootElement.EnumerateObject())
            {
                if (p.Name == "Parts")
                {
                    continue;
                }

                switch (p.Value.ValueKind)
                {
                    case JsonValueKind.Number:
                        numbers[p.Name] = p.Value.GetSingle();
                        break;
                    case JsonValueKind.String:
                        names[p.Name] = p.Value.GetString();
                        break;
                    case JsonValueKind.Object:
                        foreach (JsonProperty q in p.Value.EnumerateObject())
                        {
                            if (q.Value.ValueKind == JsonValueKind.Number)
                            {
                                numbers[p.Name + "." + q.Name] = q.Value.GetSingle();
                            }
                        }
                        break;
                    case JsonValueKind.Array:
                        if (p.Value.GetArrayLength() == 2)
                        {
                            numbers[p.Name + ".X"] = p.Value[0].GetSingle();
                            numbers[p.Name + ".Y"] = p.Value[1].GetSingle();
                        }
                        break;
                }
            }
        }

        public bool Has(string part) { return parts.ContainsKey(part); }

        public Vector2 this[string part, string point] { get { return parts[part][point]; } }

        /// <summary>A point of a part from its pivot.</summary>
        public Vector2 From(string part, string point) { return parts[part][point] - parts[part]["Origin"]; }

        public float Number(string key, float otherwise) { return numbers.TryGetValue(key, out float v) ? v : otherwise; }

        public string Name(string key) { return names.TryGetValue(key, out string v) ? v : null; }
    }

    /// <summary>A value that follows its target as a weight on a spring does: it gathers speed and settles, overshooting a little when
    /// its damping is under one, so nothing a rig does starts or stops dead.</summary>
    internal struct Spring
    {
        public float Value;
        public float Speed;

        public Spring(float value)
        {
            Value = value;
            Speed = 0.0f;
        }

        /// <summary>One step toward target at frequency hz (cycles a second) with that damping (1 settles without overshoot).</summary>
        public float Step(float target, float hz, float damping, float elapsed)
        {
            float w = MathHelper.TwoPi * hz;
            //--- Small steps, so a stiff spring on a long frame never blows up.
            int n = Math.Max(1, (int)Math.Ceiling(elapsed * w / 0.5f));
            float dt = elapsed / n;

            for (int i = 0; i < n; i++)
            {
                Speed += ((w * w * (target - Value)) - (2.0f * damping * w * Speed)) * dt;
                Value += Speed * dt;
            }

            return Value;
        }
    }
}
