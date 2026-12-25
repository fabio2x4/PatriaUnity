using System.Collections.Generic;
using PMGuanabo2x4.Models;

namespace PMGuanabo2x4.Services.Actors
{
    /// <summary>An ordered list of behaviours. First match wins, so the list is a priority order.</summary>
    public sealed class Brain
    {
        private readonly List<Behavior> behaviors = new List<Behavior>();

        public IReadOnlyList<Behavior> Behaviors
        {
            get { return behaviors; }
        }

        public void Add(Behavior behavior)
        {
            behaviors.Add(behavior);
        }

        /// <summary>Which behaviour ran last, so a change of mind is an event rather than a state.</summary>
        private int running = -1;

        /// <summary>Seconds the running behaviour has held, which is what paces its RepeatSignal.</summary>
        private float held;

        /// <summary>What the brain chose last, for the debug console. "none" when nothing applied.</summary>
        public string RunningBehavior { get; private set; } = "none";

        /// <summary>Clears last frame's intent, then lets the first applicable behaviour set this frame's.</summary>
        public void Think(ActorContext ctx)
        {
            ctx.Intent.Clear();

            for (int i = 0; i < behaviors.Count; i++)
            {
                if (!behaviors[i].Applies(ctx))
                {
                    continue;
                }

                //--- Published on the change, not every frame an actor keeps watching: a guard
                //--- noticing you is a moment, and the bus would otherwise carry it sixty times a second.
                if (i != running)
                {
                    running = i;
                    held = 0.0f;
                    ctx.Publish(behaviors[i].Signal);

                    //--- Only a timed repeat announces itself on takeover. One a behaviour publishes
                    //--- itself, like a swoop's strike, must wait until it has actually happened.
                    if (behaviors[i].RepeatSeconds > 0.0f)
                    {
                        ctx.Publish(behaviors[i].RepeatSignal);
                    }
                }
                else if (behaviors[i].RepeatSeconds > 0.0f)
                {
                    held += ctx.ElapsedMilliseconds / 1000.0f;

                    if (held >= behaviors[i].RepeatSeconds)
                    {
                        held = 0.0f;
                        ctx.Publish(behaviors[i].RepeatSignal);
                    }
                }

                RunningBehavior = behaviors[i].GetType().Name;
                behaviors[i].Run(ctx);
                return;
            }

            running = -1;
            held = 0.0f;
            RunningBehavior = "none";
        }

        /// <summary>Builds a brain from data. An absent or empty model gives the old evolved-foe behaviour.</summary>
        public static Brain FromModel(BrainModel model)
        {
            Brain brain = new Brain();

            if (model == null || model.Behaviors == null || model.Behaviors.Count == 0)
            {
                return Default();
            }

            foreach (BehaviorModel m in model.Behaviors)
            {
                Behavior b = Create(m);
                if (b != null)
                {
                    b.Signal = m.Signal;
                    b.RepeatSignal = m.RepeatSignal;
                    b.RepeatSeconds = m.RepeatSeconds;
                    b.After = m.After;
                    b.Until = m.Until;
                    brain.Add(b);
                }
            }

            //--- A brain that can fall through to nothing would freeze the actor.
            if (brain.behaviors.Count == 0 || !(brain.behaviors[brain.behaviors.Count - 1] is IdleBehavior || brain.behaviors[brain.behaviors.Count - 1] is PatrolBehavior))
            {
                brain.Add(new PatrolBehavior());
            }

            return brain;
        }

        /// <summary>Exactly what EvolvedAutomatedSprite did before brains existed: attack within 500, otherwise walk.</summary>
        public static Brain Default()
        {
            Brain brain = new Brain();

            brain.Add(new RangedAttackBehavior
            {
                Range = 500.0f,
                VerticalSlack = float.MaxValue,
                CooldownMilliseconds = 1999,
                Attacks = new List<AttackKind> { AttackKind.Throw, AttackKind.ThrowLow, AttackKind.Jump },
            });

            brain.Add(new PatrolBehavior());

            return brain;
        }

        private static Behavior Create(BehaviorModel m)
        {
            switch (m.Kind)
            {
                case BehaviorKind.Idle:
                    return new IdleBehavior();

                case BehaviorKind.Patrol:
                    return new PatrolBehavior();

                case BehaviorKind.Watch:
                    return new WatchBehavior { Range = m.Range, VerticalSlack = m.VerticalSlack };

                case BehaviorKind.Flee:
                    return new FleeBehavior { Range = m.Range, VerticalSlack = m.VerticalSlack };

                case BehaviorKind.Follow:
                    return new FollowBehavior { Range = m.Range, VerticalSlack = m.VerticalSlack, StopAt = m.StopAt };

                case BehaviorKind.Swoop:
                    return new SwoopBehavior
                    {
                        Range = m.Range,
                        VerticalSlack = m.VerticalSlack,
                        Height = m.Height,
                        Contact = m.Contact,
                        RestSeconds = m.RestSeconds,
                    };

                case BehaviorKind.RangedAttack:
                    return new RangedAttackBehavior
                    {
                        Range = m.Range,
                        VerticalSlack = m.VerticalSlack,
                        CooldownMilliseconds = m.CooldownMilliseconds,
                        Attacks = m.Attacks ?? new List<AttackKind>(),
                    };

                default:
                    return null;
            }
        }
    }
}
