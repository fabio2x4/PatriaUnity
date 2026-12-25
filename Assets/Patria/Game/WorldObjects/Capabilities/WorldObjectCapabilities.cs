using System.Collections.Generic;

namespace PMGuanabo2x4.WorldObjects.Capabilities
{
    /// <summary>
    /// Every capability any world object can be authored with. Building a chapter, validating a level
    /// file and cross-checking its signals all walk this one list, so a new mechanism capability is
    /// added by writing one class and putting it here — not by remembering four files.
    /// </summary>
    public static class WorldObjectCapabilities
    {
        /// <summary>
        /// Order is only the order things are wired and reported in, and the reports read better
        /// with the switch before what it switches.
        /// </summary>
        public static readonly IReadOnlyList<IWorldObjectCapability> All = new IWorldObjectCapability[]
        {
            new PassableCapability(),
            new HazardCapability(),
            new BreakableCapability(),
            new SnapCapability(),
            new GiveCapability(),
            new RevealCapability(),
            new FlipCapability(),
            new LeverCapability(),
            new OneWayCapability(),
            new ToppleCapability(),
            new RollCapability(),
            new ArriveCapability(),
        };

        /// <summary>Puts every capability the level file asked for onto a freshly built solid.</summary>
        public static void Apply(StillObject solid, SpriteModelBase model, Level level)
        {
            for (int i = 0; i < All.Count; i++)
            {
                if (All[i].DeclaredBy(model))
                {
                    All[i].Apply(solid, model, level);
                }
            }
        }

        /// <summary>
        /// Everything the capabilities refuse. Run against every world object whether or not it
        /// declared anything, because half these rules are about a field set on its own — a break
        /// signal with no toughness behind it is exactly the mistake that plays as silence.
        /// </summary>
        public static void Validate(SpriteModelBase model, string where, List<string> problems)
        {
            for (int i = 0; i < All.Count; i++)
            {
                All[i].Validate(model, where, problems);
            }
        }

        /// <summary>Reports the signal wiring of every capability on this object.</summary>
        public static void DeclareSignals(SpriteModelBase model, ICapabilitySignals signals)
        {
            for (int i = 0; i < All.Count; i++)
            {
                All[i].DeclareSignals(model, signals);
            }
        }
    }
}
