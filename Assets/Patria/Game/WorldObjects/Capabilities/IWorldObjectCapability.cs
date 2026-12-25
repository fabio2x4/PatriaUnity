using System.Collections.Generic;

namespace PMGuanabo2x4.WorldObjects.Capabilities
{
    /// <summary>
    /// One thing any world object can be authored to do, kept in a single place: how it is spelt in
    /// the level file, what it wires when the chapter is built, what the validator refuses, and which
    /// of its fields name signals. Hazards, breakables and passables were each spread across the
    /// model, the solid, the builder and the validator, and the fourth of those is the one that gets
    /// forgotten — a misspelt signal that nothing catches is invisible until someone plays it.
    /// </summary>
    /// <remarks>
    /// The line is <b>any</b>. A capability is something every kind of world object may have, so it
    /// lives on <see cref="SpriteModelBase"/> and is wired here. A field only one kind understands —
    /// a door's OpensOn, a crate's FallsOn, a platform's StartsOn — belongs to that kind and stays
    /// where it is built.
    /// </remarks>
    public interface IWorldObjectCapability
    {
        /// <summary>Name for the trace and for what the validator calls it. One lower-case word.</summary>
        string Name { get; }

        /// <summary>True when the level file actually asked for this, so nothing is wired by default.</summary>
        bool DeclaredBy(SpriteModelBase model);

        /// <summary>Puts the capability on a built solid and subscribes whatever it listens for.</summary>
        void Apply(StillObject solid, SpriteModelBase model, Level level);

        /// <summary>
        /// Whatever would be silent at runtime. Every mistake in this layer plays as nothing
        /// happening, so a rule here is the only way it is ever seen.
        /// </summary>
        void Validate(SpriteModelBase model, string where, List<string> problems);

        /// <summary>Names the signals this capability publishes and listens for, for the cross-check.</summary>
        void DeclareSignals(SpriteModelBase model, ICapabilitySignals signals);
    }

    /// <summary>
    /// Where a capability reports its signal wiring. The validator matches every publisher against every
    /// subscriber; a capability names the field, and the sink knows which world object it is on.
    /// </summary>
    public interface ICapabilitySignals
    {
        /// <summary>This field puts a signal on the bus.</summary>
        void Publishes(string signal, string field);

        /// <summary>This field answers a signal, which something in this chapter has to publish.</summary>
        void Subscribes(string signal, string field);

        /// <summary>
        /// This field only reads whether a signal has ever fired, so any chapter may be the one that
        /// publishes it — a door left open behind you two chapters ago.
        /// </summary>
        void Reads(string signal, string field);
    }
}
