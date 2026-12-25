using System.Collections.Generic;
using PMGuanabo2x4.Models;

namespace PMGuanabo2x4.WorldObjects.Capabilities
{
    /// <summary>A solid that falls over about its foot on a signal and lies where it lands: the tumba's log, a dead tree felled.</summary>
    public sealed class ToppleCapability : IWorldObjectCapability
    {
        public string Name { get { return "topple"; } }

        public bool DeclaredBy(SpriteModelBase model)
        {
            return model.Topples != null && model.Topples.Count > 0;
        }

        public void Apply(StillObject solid, SpriteModelBase model, Level level)
        {
            if (level != null)
            {
                solid.ConfigureTopples(model.Topples, level, model.Relief ?? true ? model.TextureName : null);
            }
        }

        public void Validate(SpriteModelBase model, string where, List<string> problems)
        {
            if (!DeclaredBy(model))
            {
                return;
            }

            //--- Only a plain solid draws and collides through the base, which is where the turn is.
            if (model.Intent != Intent.Still || (model is StillObjectModel still && (still.Depth > 0.0f && still.Depth != 1.0f || still.Tread || still.Tall)))
            {
                problems.Add(where + ": Topples needs a plain still on the line he walks; a " + model.Intent + " or a depth prop never falls");
            }

            for (int i = 0; i < model.Topples.Count; i++)
            {
                ToppleModel way = model.Topples[i];

                if (string.IsNullOrWhiteSpace(way.On))
                {
                    problems.Add(where + ": Topples[" + i + "] has no On, so it never falls");
                }

                if (System.Math.Abs(way.Degrees) > 180.0f)
                {
                    problems.Add(where + ": Topples[" + i + "] turns " + way.Degrees + " degrees; more than 180 is a wheel, not a fall");
                }
            }
        }

        public void DeclareSignals(SpriteModelBase model, ICapabilitySignals signals)
        {
            if (!DeclaredBy(model))
            {
                return;
            }

            foreach (ToppleModel way in model.Topples)
            {
                signals.Subscribes(way.On, "Topples.On");
                signals.Publishes(way.Lands, "Topples.Lands");
            }
        }
    }
}
