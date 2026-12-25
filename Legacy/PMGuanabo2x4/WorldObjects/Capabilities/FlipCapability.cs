using System.Collections.Generic;
using PMGuanabo2x4.Models;

namespace PMGuanabo2x4.WorldObjects.Capabilities
{
    /// <summary>There and gone by turns, each time a signal fires: a lever's up and down pictures, swapped at every pull.</summary>
    public sealed class FlipCapability : IWorldObjectCapability
    {
        public string Name { get { return "flip"; } }

        public bool DeclaredBy(SpriteModelBase model)
        {
            return !string.IsNullOrWhiteSpace(model.FlipsOn);
        }

        public void Apply(StillObject solid, SpriteModelBase model, Level level)
        {
            solid.Hidden = model.StartsHidden;
            if (level == null)
            {
                return;
            }

            level.Events.Subscribe(model.FlipsOn, () =>
            {
                solid.Hidden = !solid.Hidden;
                Game2x4.Trace?.WriteLine("    " + (solid.Hidden ? "hid " : "showed ") + (solid.Id ?? solid.Intent.ToString()));
            });
        }

        public void Validate(SpriteModelBase model, string where, List<string> problems)
        {
            if (model.StartsHidden && string.IsNullOrWhiteSpace(model.FlipsOn))
            {
                problems.Add(where + ": StartsHidden waits for a FlipsOn signal, and it has none");
            }

            if (!string.IsNullOrWhiteSpace(model.FlipsOn) && !string.IsNullOrWhiteSpace(model.HiddenUntil))
            {
                problems.Add(where + ": FlipsOn and HiddenUntil both show it; use StartsHidden with FlipsOn");
            }
        }

        public void DeclareSignals(SpriteModelBase model, ICapabilitySignals signals)
        {
            signals.Subscribes(model.FlipsOn, "FlipsOn");
        }
    }
}
