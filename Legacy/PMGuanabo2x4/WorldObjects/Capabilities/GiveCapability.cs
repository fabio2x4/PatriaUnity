using System.Collections.Generic;
using PMGuanabo2x4.Models;

namespace PMGuanabo2x4.WorldObjects.Capabilities
{
    /// <summary>A solid that sinks under the player and the crates on it, and slowly comes back.</summary>
    public sealed class GiveCapability : IWorldObjectCapability
    {
        public string Name { get { return "give"; } }

        public bool DeclaredBy(SpriteModelBase model)
        {
            return model.Give > 0.0f;
        }

        public void Apply(StillObject solid, SpriteModelBase model, Level level)
        {
            solid.ConfigureGive(model, level);
        }

        public void Validate(SpriteModelBase model, string where, List<string> problems)
        {
            if (model.Give < 0.0f)
            {
                problems.Add(where + ": Give is " + model.Give + "; it is how far it sinks and cannot be negative");
            }

            bool asked = model.Give != 0.0f || model.GiveImpact != 0.0f || model.GiveReturn != 0.0f || model.GiveBounce != 0.0f || model.GiveSquash != 0.0f;

            if (!asked)
            {
                return;
            }

            //--- Anything else already moves itself, and two things setting its Y would fight.
            if (model.GetType() != typeof(StillObjectModel))
            {
                problems.Add(where + ": Give is only built on a \"still\" object; on this kind it does nothing");
            }

            if (model.Give == 0.0f)
            {
                problems.Add(where + ": GiveImpact, GiveReturn, GiveBounce or GiveSquash is set but Give is 0, so it never sinks");
            }

            if (model.Passable)
            {
                problems.Add(where + ": Give on a Passable object does nothing; nothing can stand on it");
            }

            if (model.GiveBounce < 0.0f || model.GiveBounce > 1.0f || model.GiveSquash < 0.0f || model.GiveSquash > 1.0f)
            {
                problems.Add(where + ": GiveBounce and GiveSquash run from 0 to 1");
            }
        }

        public void DeclareSignals(SpriteModelBase model, ICapabilitySignals signals) { }
    }
}
