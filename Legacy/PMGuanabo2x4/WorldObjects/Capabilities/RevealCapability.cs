using System.Collections.Generic;
using PMGuanabo2x4.Models;

namespace PMGuanabo2x4.WorldObjects.Capabilities
{
    /// <summary>Something not there until a signal: what a crate is holding, released by the crate's BreakSignal.</summary>
    public sealed class RevealCapability : IWorldObjectCapability
    {
        public string Name { get { return "reveal"; } }

        public bool DeclaredBy(SpriteModelBase model)
        {
            return !string.IsNullOrWhiteSpace(model.HiddenUntil);
        }

        public void Apply(StillObject solid, SpriteModelBase model, Level level)
        {
            //--- Already revealed before the last checkpoint: simply there.
            if (level == null || level.Events.HasFired(model.HiddenUntil))
            {
                return;
            }

            solid.Hidden = true;
            level.Events.Subscribe(model.HiddenUntil, () => level.Reveal(solid));
        }

        public void Validate(SpriteModelBase model, string where, List<string> problems) { }

        public void DeclareSignals(SpriteModelBase model, ICapabilitySignals signals)
        {
            signals.Subscribes(model.HiddenUntil, "HiddenUntil");
        }
    }
}
