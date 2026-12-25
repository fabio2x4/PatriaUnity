using System.Collections.Generic;

namespace PMGuanabo2x4.WorldObjects.Capabilities
{
    /// <summary>
    /// A trap that holds the player rather than damaging him. Authored on a `pushable` it becomes a
    /// puzzle object: shove it where you want it, spring it, and it sets again once you are clear.
    /// </summary>
    public sealed class SnapCapability : IWorldObjectCapability
    {
        public string Name { get { return "trap"; } }

        public bool DeclaredBy(SpriteModelBase model)
        {
            return model.HoldsFor > 0f
                || !string.IsNullOrWhiteSpace(model.SnapSignal)
                || !string.IsNullOrWhiteSpace(model.FreedSignal);
        }

        public void Apply(StillObject solid, SpriteModelBase model, Level level)
        {
            solid.Trap = new BearTrap(solid, model, level);
        }

        public void Validate(SpriteModelBase model, string where, List<string> problems)
        {
            if (model.HoldsFor < 0f)
            {
                problems.Add(where + ": HoldsFor is " + model.HoldsFor + "; it is seconds of grip and cannot be negative");
            }

            if (model.HoldsFor <= 0f
                && (!string.IsNullOrWhiteSpace(model.SnapSignal) || !string.IsNullOrWhiteSpace(model.FreedSignal)))
            {
                problems.Add(where + ": a trap signal is set but HoldsFor is 0, so the jaws never close");
            }

            //--- Solid jaws eject him before he can be stood in them, and the trap never sees a foot.
            if (model.HoldsFor > 0f && !model.Passable)
            {
                problems.Add(where + ": HoldsFor is set but the object is not Passable, so he is pushed out of the jaws rather than caught in them");
            }

            //--- Without a second face the jaws never visibly close, which plays as a trap that is broken.
            if (model.HoldsFor > 0f && string.IsNullOrWhiteSpace(model.ShutTexture))
            {
                problems.Add(where + ": HoldsFor is set but no ShutTexture, so the jaws never visibly close");
            }
        }

        public void DeclareSignals(SpriteModelBase model, ICapabilitySignals signals)
        {
            signals.Publishes(model.SnapSignal, "SnapSignal");
            signals.Publishes(model.FreedSignal, "FreedSignal");
        }
    }
}
