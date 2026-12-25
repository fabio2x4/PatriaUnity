using System.Collections.Generic;

namespace PMGuanabo2x4.WorldObjects.Capabilities
{
    /// <summary>
    /// A solid a shot or a signal can destroy. Toughness is the damage it absorbs, BreaksOn breaks it
    /// outright, and BreakSignal is what the level hangs the crash, the dust and the shake off; the
    /// break itself is bookkeeping the combat pass already had in hand.
    /// </summary>
    public sealed class BreakableCapability : IWorldObjectCapability
    {
        public string Name { get { return "breakable"; } }

        public bool DeclaredBy(SpriteModelBase model)
        {
            return model.Toughness != 0 || !string.IsNullOrWhiteSpace(model.BreakSignal) || !string.IsNullOrWhiteSpace(model.BreaksOn)
                || model.BreaksUnder > 0.0f || model.BreaksOnLanding > 0.0f;
        }

        public void Apply(StillObject solid, SpriteModelBase model, Level level)
        {
            solid.Toughness = model.Toughness;
            solid.BreakSignal = model.BreakSignal;
            solid.BreaksInto = model.BreaksInto;
            solid.BreaksUnder = model.BreaksUnder;
            solid.BreaksOnLanding = model.BreaksOnLanding;

            //--- Broken before the last checkpoint by a blow or a weight: its own signal is remembered, so it stays broken
            //--- rather than standing whole round what it held.
            if (level != null && !string.IsNullOrWhiteSpace(model.BreakSignal) && level.Events.HasFired(model.BreakSignal))
            {
                solid.Broken = true;

                if (Game2x4.Trace != null)
                {
                    Game2x4.Trace.WriteLine("    " + (model.Id ?? model.TextureName) + " already broken");
                }

                return;
            }

            if (string.IsNullOrWhiteSpace(model.BreaksOn) || level == null)
            {
                return;
            }

            //--- Already broken by the last checkpoint: gone without a second burst.
            if (level.Events.HasFired(model.BreaksOn))
            {
                solid.Broken = true;
                return;
            }

            level.Events.Subscribe(model.BreaksOn, () => level.BreakOnSignal(solid));
        }

        public void Validate(SpriteModelBase model, string where, List<string> problems)
        {
            if (model.Toughness < 0)
            {
                problems.Add(where + ": Toughness is " + model.Toughness + "; it is the damage it absorbs and cannot be negative");
            }

            if (model.Toughness <= 0 && string.IsNullOrWhiteSpace(model.BreaksOn) && model.BreaksUnder <= 0.0f && model.BreaksOnLanding <= 0.0f
                && !string.IsNullOrWhiteSpace(model.BreakSignal))
            {
                problems.Add(where + ": BreakSignal is set but Toughness is " + model.Toughness + " and there is no BreaksOn, BreaksUnder or BreaksOnLanding, so nothing can ever break it");
            }

            if (model.BreaksUnder < 0.0f || model.BreaksOnLanding < 0.0f)
            {
                problems.Add(where + ": BreaksUnder and BreaksOnLanding are drops in pixels and cannot be negative");
            }

            //--- Only a crate falls; anything else never lands, so the field would be silence.
            if (model.BreaksOnLanding > 0.0f && !(model is PushableObjectModel))
            {
                problems.Add(where + ": BreaksOnLanding only means something on a \"pushable\"; nothing else falls");
            }

            //--- Passable and breakable together is deliberate, not a mistake: a thicket is walked
            //--- through and shot apart, and a shot stops at anything breakable whether or not a body
            //--- would. Nothing to refuse here — the pairing is the whole of that mechanism.
        }

        public void DeclareSignals(SpriteModelBase model, ICapabilitySignals signals)
        {
            signals.Publishes(model.BreakSignal, "BreakSignal");
            signals.Subscribes(model.BreaksOn, "BreaksOn");
        }
    }
}
