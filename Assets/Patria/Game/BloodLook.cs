using System;

namespace PMGuanabo2x4
{
    /// <summary>How the blood in the life bottle moves: a slosh from side to side, a rocking of its middle, and a slow swell. The letter is how thick it is, the number how big its waves are.</summary>
    public sealed class BloodLook
    {
        public string Name;

        //--- The slosh across the belly: its beats a second, how soon it dies (1 never swings back), how hard his moves throw it, the most it tilts.
        public float SloshHz, SloshDamping, SloshPush, MostTilt;

        //--- Its middle heaving against its sides, the same way, and the most it heaves in bar pixels.
        public float HeaveHz, HeaveDamping, HeavePush, MostHeave;

        //--- What it does by itself: a swell this high and long in bar pixels, this fast, and how it leans to and fro at rest.
        public float Swell, SwellLength, SwellSpeed, RestLean;

        /// <summary>How much of a hard stop breaks up into short waves; none in a thick one.</summary>
        public float Chop;

        public const string Default = "B2";

        /// <summary>The look asked for (--blood), or the game's own.</summary>
        public static BloodLook Named(string name)
        {
            return Array.Find(All, l => string.Equals(l.Name, name, StringComparison.OrdinalIgnoreCase)) ?? Array.Find(All, l => l.Name == Default);
        }

        public static readonly BloodLook[] All = Build();

        /// <summary>Thin, blood and syrup (A, B, C) by small, middling and big waves (1, 2, 3).</summary>
        private static BloodLook[] Build()
        {
            var thick = new[]
            {
                (Letter: "A", Hz: 1.25f, Damping: 0.10f, Speed: 1.5f, Chop: 1.0f),
                (Letter: "B", Hz: 0.85f, Damping: 0.20f, Speed: 0.9f, Chop: 0.45f),
                (Letter: "C", Hz: 0.50f, Damping: 0.42f, Speed: 0.45f, Chop: 0.0f),
            };
            var size = new[]
            {
                (Number: "1", Tilt: 0.16f, Heave: 2.0f, Swell: 0.5f, Length: 30.0f, Lean: 0.015f),
                (Number: "2", Tilt: 0.32f, Heave: 4.5f, Swell: 1.0f, Length: 46.0f, Lean: 0.035f),
                (Number: "3", Tilt: 0.52f, Heave: 8.0f, Swell: 1.8f, Length: 70.0f, Lean: 0.065f),
            };

            BloodLook[] all = new BloodLook[thick.Length * size.Length];

            for (int t = 0; t < thick.Length; t++)
            {
                for (int s = 0; s < size.Length; s++)
                {
                    all[(t * size.Length) + s] = new BloodLook
                    {
                        Name = thick[t].Letter + size[s].Number,
                        SloshHz = thick[t].Hz,
                        SloshDamping = thick[t].Damping,
                        SloshPush = size[s].Tilt * thick[t].Hz * 0.022f,
                        MostTilt = size[s].Tilt,
                        HeaveHz = thick[t].Hz * 1.6f,
                        HeaveDamping = thick[t].Damping * 1.2f,
                        HeavePush = size[s].Heave * thick[t].Hz * 0.0018f,
                        MostHeave = size[s].Heave,
                        Swell = size[s].Swell,
                        SwellLength = size[s].Length,
                        SwellSpeed = thick[t].Speed,
                        RestLean = size[s].Lean,
                        Chop = thick[t].Chop * size[s].Swell,
                    };
                }
            }

            return all;
        }
    }
}
