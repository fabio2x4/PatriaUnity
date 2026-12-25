using System.Collections.Generic;
using PMGuanabo2x4.Models;

namespace PMGuanabo2x4.WorldObjects.Capabilities
{
    /// <summary>A ledge that is a floor from above and nothing from below or the side: branches, shelves, scaffolding.</summary>
    public sealed class OneWayCapability : IWorldObjectCapability
    {
        public string Name { get { return "oneway"; } }

        public bool DeclaredBy(SpriteModelBase model)
        {
            return model.OneWay;
        }

        public void Apply(StillObject solid, SpriteModelBase model, Level level)
        {
            solid.OneWay = true;
        }

        public void Validate(SpriteModelBase model, string where, List<string> problems)
        {
            if (!model.OneWay)
            {
                return;
            }

            //--- The rule lives in the box collision every plain solid shares; a mover, a slope or a crate collides its own way.
            if (model.GetType() != typeof(StillObjectModel) && model.GetType() != typeof(MovingObjectModel))
            {
                problems.Add(where + ": OneWay is only built on a \"still\" or \"moving\" object; on this kind it does nothing");
            }

            if (model.Passable)
            {
                problems.Add(where + ": OneWay and Passable together leave nothing to stand on");
            }
        }

        public void DeclareSignals(SpriteModelBase model, ICapabilitySignals signals) { }
    }
}
