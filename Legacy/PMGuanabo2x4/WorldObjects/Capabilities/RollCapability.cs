using System.Collections.Generic;
using PMGuanabo2x4.Models;

namespace PMGuanabo2x4.WorldObjects.Capabilities
{
    /// <summary>A thing rolled over about its long axis on a signal, as two pictures: L3's boat, turned over by his heave.</summary>
    public sealed class RollCapability : IWorldObjectCapability
    {
        public string Name { get { return "roll"; } }

        public bool DeclaredBy(SpriteModelBase model)
        {
            return !string.IsNullOrWhiteSpace(model.RollsOn) || model.RollsIn;
        }

        public void Apply(StillObject solid, SpriteModelBase model, Level level)
        {
            if (level != null)
            {
                solid.ConfigureRoll(model, level);
            }
        }

        public void Validate(SpriteModelBase model, string where, List<string> problems)
        {
            if (model.RollsIn && string.IsNullOrWhiteSpace(model.HiddenUntil))
            {
                problems.Add(where + ": RollsIn opens out as HiddenUntil shows it, and it has no HiddenUntil");
            }
        }

        public void DeclareSignals(SpriteModelBase model, ICapabilitySignals signals)
        {
            if (!DeclaredBy(model))
            {
                return;
            }

            if (!string.IsNullOrWhiteSpace(model.RollsOn))
            {
                signals.Subscribes(model.RollsOn, "RollsOn");
            }

            signals.Publishes(model.RollLands, "RollLands");
        }
    }
}
