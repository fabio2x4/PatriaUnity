using System;
using System.Collections.Generic;
using System.Globalization;
using PMGuanabo2x4.Services.Sheets;

namespace PMGuanabo2x4
{
    /// <summary>Trying the men's looks (Looks.cs): F5 in play, and --look for a run started from outside.</summary>
    public partial class Game2x4
    {
        /// <summary>Looks to change to and when, in seconds of the run, soonest first.</summary>
        private static readonly Queue<(string Look, float At)> looksToCome = new Queue<(string, float)>();

        /// <summary>--look INK opens in that look; --look SEPIA,INK@3,SEPIA@6 changes it in play.</summary>
        private static void ParseLooks(string asked)
        {
            foreach (string part in asked.Split(',', StringSplitOptions.RemoveEmptyEntries | StringSplitOptions.TrimEntries))
            {
                string[] at = part.Split('@');

                if (at.Length == 1)
                {
                    Looks.Everyday = Looks.Find(at[0]) ?? Looks.Everyday;
                    Looks.Wear(null);
                }
                else if (float.TryParse(at[1], NumberStyles.Float, CultureInfo.InvariantCulture, out float when))
                {
                    looksToCome.Enqueue((at[0], when));
                }
            }
        }

        private void StepLooks()
        {
            if (looksToCome.Count > 0 && tapClock / 60.0f >= looksToCome.Peek().At)
            {
                currentLevelComponent?.WearLook(looksToCome.Dequeue().Look);
            }
        }

        private void NextLook()
        {
            int now = Array.IndexOf(Looks.All, Looks.Current);
            Looks.Everyday = Looks.All[(now + 1) % Looks.All.Length];

            if (currentLevelComponent != null)
            {
                currentLevelComponent.WearLook(Looks.Everyday);
            }
            else
            {
                Looks.Wear(Looks.Everyday);
            }

            pressToast = "Look: " + Looks.Current;
            pressToastRemaining = 2.0f;
        }
    }
}
