using System.Collections.Generic;

namespace PMGuanabo2x4.Models
{
    /// <summary>What an actor's attack repertoire can contain. The sprite maps each to a real animation.</summary>
    public enum AttackKind
    {
        Throw = 0,
        ThrowLow = 1,
        Jump = 2,
    }

    public enum BehaviorKind
    {
        Idle = 0,
        Patrol = 1,
        Watch = 2,
        Flee = 3,
        Follow = 4,
        RangedAttack = 5,
        Swoop = 6,
    }

    /// <summary>One entry in a brain. Fields not used by the chosen kind are ignored.</summary>
    public class BehaviorModel
    {
        public BehaviorKind Kind { get; set; }

        /// <summary>Published when this behaviour takes over. The chapter can then answer what an actor noticed.</summary>
        public string Signal { get; set; }

        /// <summary>Published every RepeatSeconds for as long as this behaviour keeps running.</summary>
        public string RepeatSignal { get; set; }

        /// <summary>How often RepeatSignal goes out. Zero publishes it once, with Signal.</summary>
        public float RepeatSeconds { get; set; }

        /// <summary>Inert until this signal has fired.</summary>
        public string After { get; set; }

        /// <summary>Inert once this signal has fired.</summary>
        public string Until { get; set; }

        /// <summary>Horizontal distance at which this behaviour takes over.</summary>
        public float Range { get; set; }

        public float VerticalSlack { get; set; } = 120.0f;

        /// <summary>Follow only: how close it gets before holding station.</summary>
        public float StopAt { get; set; } = 80.0f;

        /// <summary>Swoop only: how far above the player it waits between dives.</summary>
        public float Height { get; set; } = 220.0f;

        /// <summary>Swoop only: centre-to-centre gap that counts as a hit.</summary>
        public float Contact { get; set; } = 30.0f;

        /// <summary>Swoop only: seconds it hangs at the top before diving again.</summary>
        public float RestSeconds { get; set; } = 1.2f;

        /// <summary>RangedAttack only.</summary>
        public int CooldownMilliseconds { get; set; } = 1999;

        public List<AttackKind> Attacks { get; set; }
    }

    /// <summary>An ordered list of behaviours. The first whose conditions pass runs, so order is priority.</summary>
    public class BrainModel
    {
        public List<BehaviorModel> Behaviors { get; set; } = new List<BehaviorModel>();
    }
}
