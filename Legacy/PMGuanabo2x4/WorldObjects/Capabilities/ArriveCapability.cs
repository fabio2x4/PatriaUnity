using System.Collections.Generic;
using PMGuanabo2x4.Models;

namespace PMGuanabo2x4.WorldObjects.Capabilities
{
    /// <summary>A picture that moves into its place on a signal (StillObject.Arrive.cs), so one is never swapped for another in a frame.</summary>
    public sealed class ArriveCapability : IWorldObjectCapability
    {
        public string Name { get { return "arrive"; } }

        public bool DeclaredBy(SpriteModelBase model)
        {
            return model.Arrives != null;
        }

        private static string SignalOf(SpriteModelBase model)
        {
            return string.IsNullOrWhiteSpace(model.Arrives.On) ? model.HiddenUntil : model.Arrives.On;
        }

        public void Apply(StillObject solid, SpriteModelBase model, Level level)
        {
            if (level != null && !string.IsNullOrWhiteSpace(SignalOf(model)))
            {
                solid.ConfigureArrive(model.Arrives, SignalOf(model), level);
            }
        }

        public void Validate(SpriteModelBase model, string where, List<string> problems)
        {
            ArriveModel a = model.Arrives;
            if (a == null)
            {
                return;
            }

            if (string.IsNullOrWhiteSpace(SignalOf(model)))
            {
                problems.Add(where + ": Arrives wants a signal, its own On or the object's HiddenUntil");
            }

            if (a.Seconds <= 0.0f || (a.From != null && a.From.Length != 2) || (a.About != null && a.About.Length != 2) || (a.Stretch != null && a.Stretch.Length != 2))
            {
                problems.Add(where + ": Arrives wants Seconds over zero, and From, About and Stretch as [x, y]");
            }
        }

        public void DeclareSignals(SpriteModelBase model, ICapabilitySignals signals)
        {
            if (DeclaredBy(model) && !string.IsNullOrWhiteSpace(model.Arrives.On))
            {
                signals.Subscribes(model.Arrives.On, "Arrives");
            }
        }
    }
}
