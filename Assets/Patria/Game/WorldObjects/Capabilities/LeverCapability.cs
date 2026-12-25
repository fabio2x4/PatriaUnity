using System.Collections.Generic;
using PMGuanabo2x4.Models;

namespace PMGuanabo2x4.WorldObjects.Capabilities
{
    /// <summary>A lever whose arm turns on its pivot under his hands (StillObject.Lever.cs); its use spot's ExertAt names it.</summary>
    public sealed class LeverCapability : IWorldObjectCapability
    {
        public string Name { get { return "lever"; } }

        public bool DeclaredBy(SpriteModelBase model)
        {
            return model.Lever != null;
        }

        public void Apply(StillObject solid, SpriteModelBase model, Level level)
        {
            if (level != null)
            {
                solid.ConfigureLever(model.Lever, level);
            }
        }

        public void Validate(SpriteModelBase model, string where, List<string> problems)
        {
            LeverModel l = model.Lever;
            if (l != null && (string.IsNullOrWhiteSpace(l.Arm) || l.At?.Length != 2 || l.ArmAt?.Length != 2))
            {
                problems.Add(where + ": Lever wants its Arm's picture, At (the pivot in its own picture) and ArmAt (in the arm's)");
            }
        }

        public void DeclareSignals(SpriteModelBase model, ICapabilitySignals signals) { }
    }
}
