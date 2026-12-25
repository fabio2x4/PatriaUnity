using System.Collections.Generic;

namespace PMGuanabo2x4.WorldObjects.Capabilities
{
    /// <summary>
    /// Something that hurts, and the switch and the rhythm behind it. A trap that can be turned off
    /// for good and an arc that turns itself off and on again are the same capability at two speeds,
    /// so they are one thing here rather than two that would drift apart.
    /// </summary>
    public sealed class HazardCapability : IWorldObjectCapability
    {
        public string Name { get { return "hazard"; } }

        public bool DeclaredBy(SpriteModelBase model)
        {
            return model.Hurts != 0 || Switched(model) || Pulsed(model);
        }

        public void Apply(StillObject solid, SpriteModelBase model, Level level)
        {
            solid.Hurts = model.Hurts;
            solid.ConfigureHazard(model, level.Events);
        }

        public void Validate(SpriteModelBase model, string where, List<string> problems)
        {
            //--- A trap is switchable too, and holds instead of hurting, so it counts as something to switch.
            if (model.Hurts <= 0 && model.HoldsFor <= 0f && (Switched(model) || Pulsed(model)))
            {
                problems.Add(where + ": has a hazard switch or a pulse but Hurts is 0, so there is nothing to switch on");
            }

            if (model.StartsDisarmed && string.IsNullOrWhiteSpace(model.ArmsOn))
            {
                problems.Add(where + ": StartsDisarmed with no ArmsOn, so it is harmless for the whole chapter");
            }

            //--- Both halves are needed. One alone is not a pulse, it is a hazard that is simply always on.
            if (model.OnSeconds > 0f && model.OffSeconds <= 0f)
            {
                problems.Add(where + ": OnSeconds is " + model.OnSeconds + " but OffSeconds is 0, so it never goes off");
            }

            if (model.OffSeconds > 0f && model.OnSeconds <= 0f)
            {
                problems.Add(where + ": OffSeconds is " + model.OffSeconds + " but OnSeconds is 0, so it never comes on");
            }

            if (model.PhaseSeconds < 0f)
            {
                problems.Add(where + ": PhaseSeconds is " + model.PhaseSeconds + "; it is an offset into the cycle and cannot be negative");
            }
        }

        public void DeclareSignals(SpriteModelBase model, ICapabilitySignals signals)
        {
            signals.Subscribes(model.ArmsOn, "ArmsOn");
            signals.Subscribes(model.DisarmsOn, "DisarmsOn");
        }

        private static bool Switched(SpriteModelBase model)
        {
            return !string.IsNullOrWhiteSpace(model.ArmsOn)
                || !string.IsNullOrWhiteSpace(model.DisarmsOn)
                || model.StartsDisarmed;
        }

        private static bool Pulsed(SpriteModelBase model)
        {
            return model.OnSeconds > 0f || model.OffSeconds > 0f;
        }
    }
}
