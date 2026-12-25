using System.Collections.Generic;

namespace PMGuanabo2x4.WorldObjects.Capabilities
{
    /// <summary>
    /// Something drawn in the world that bodies walk straight through. Current is walked into, not
    /// bumped against, and until this existed the only way to be non-solid was to be a rope, which
    /// decides it in code and so cannot be authored.
    /// </summary>
    public sealed class PassableCapability : IWorldObjectCapability
    {
        public string Name { get { return "passable"; } }

        public bool DeclaredBy(SpriteModelBase model)
        {
            return model.Passable;
        }

        public void Apply(StillObject solid, SpriteModelBase model, Level level)
        {
            solid.Passable = model.Passable;
        }

        //--- Nothing of its own to refuse: what a passable object must not also be is said by the
        //--- capability that would conflict with it, next to the field that conflicts.
        public void Validate(SpriteModelBase model, string where, List<string> problems) { }

        public void DeclareSignals(SpriteModelBase model, ICapabilitySignals signals) { }
    }
}
