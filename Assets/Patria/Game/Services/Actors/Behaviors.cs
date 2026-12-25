using System.Collections.Generic;
using PMGuanabo2x4.Models;

namespace PMGuanabo2x4.Services.Actors
{
    /// <summary>One thing an actor can be doing. The brain runs the first whose Applies passes.</summary>
    public abstract class Behavior
    {
        /// <summary>How near the player must be. Zero means the behaviour does not care.</summary>
        public float Range;

        /// <summary>How far above or below the player may be and still count as near.</summary>
        public float VerticalSlack = 120.0f;

        /// <summary>Published when this behaviour takes over, so what an actor notices can drive the chapter.</summary>
        public string Signal;

        /// <summary>
        /// Published over and over while this behaviour holds, unlike Signal, which is the moment it
        /// took over. What a creature keeps doing to you is a state, and a state has to keep saying so.
        /// </summary>
        public string RepeatSignal;

        /// <summary>Seconds between repeats. Zero means RepeatSignal goes out once, with Signal.</summary>
        public float RepeatSeconds;

        /// <summary>Inert until this signal has fired. The same gate a trigger has, pointed at an actor.</summary>
        public string After;

        /// <summary>Inert once this signal has fired, which is how an actor is told to stop doing something.</summary>
        public string Until;

        /// <summary>
        /// Sealed on purpose. The chapter's gate is checked here so no behaviour can be written that
        /// forgets it; what each one actually wants goes in <see cref="Wants"/>.
        /// </summary>
        public bool Applies(ActorContext ctx)
        {
            if (!string.IsNullOrWhiteSpace(After) && !ctx.HasFired(After))
            {
                return false;
            }

            if (!string.IsNullOrWhiteSpace(Until) && ctx.HasFired(Until))
            {
                return false;
            }

            return Wants(ctx);
        }

        protected abstract bool Wants(ActorContext ctx);

        public abstract void Run(ActorContext ctx);

        /// <summary>Shared proximity test, so no behaviour rolls its own and drifts.</summary>
        protected bool PlayerIsNear(ActorContext ctx)
        {
            return ctx.DistanceX <= Range && ctx.PlayerIsLevel(VerticalSlack);
        }
    }

    /// <summary>
    /// Holds still. It used to leave steering alone, which is Patrol's job and meant an actor kept
    /// whatever velocity it happened to have — a flier, with no ground and so no edge to turn it
    /// around, simply drifted out of the chapter and stopped being updated.
    /// </summary>
    public sealed class IdleBehavior : Behavior
    {
        protected override bool Wants(ActorContext ctx) { return true; }

        public override void Run(ActorContext ctx)
        {
            ctx.Intent.Move = 0;
            ctx.Intent.MoveY = 0;
        }
    }

    /// <summary>Walks its beat. The sprite's own edge handling turns it around, so this only asks to keep moving.</summary>
    public sealed class PatrolBehavior : Behavior
    {
        protected override bool Wants(ActorContext ctx) { return true; }

        public override void Run(ActorContext ctx) { }
    }

    /// <summary>Stops and turns to face the player. A whole character can be built from this alone.</summary>
    public sealed class WatchBehavior : Behavior
    {
        protected override bool Wants(ActorContext ctx) { return PlayerIsNear(ctx); }

        public override void Run(ActorContext ctx)
        {
            ctx.Intent.FacePlayer = true;
            ctx.Intent.Move = 0;
            ctx.Intent.MoveY = 0;
        }
    }

    /// <summary>Turns away and leaves. Not every actor that notices you wants to fight you.</summary>
    public sealed class FleeBehavior : Behavior
    {
        protected override bool Wants(ActorContext ctx) { return PlayerIsNear(ctx); }

        public override void Run(ActorContext ctx)
        {
            ctx.Intent.FacePlayer = false;
            ctx.Intent.Move = -ctx.DirectionToPlayer;

            //--- Away and up: a bird that has finished with you leaves over your head, not past your feet.
            ctx.Intent.MoveY = -1;
        }
    }

    /// <summary>Closes to StopAt and holds there.</summary>
    public sealed class FollowBehavior : Behavior
    {
        public float StopAt = 80.0f;

        protected override bool Wants(ActorContext ctx) { return PlayerIsNear(ctx); }

        public override void Run(ActorContext ctx)
        {
            ctx.Intent.FacePlayer = true;
            ctx.Intent.Move = ctx.DistanceX > StopAt ? ctx.DirectionToPlayer : 0;

            //--- Vertical too, for anything that can act on it. A flier that only closes horizontally
            //--- hangs at the altitude it was authored at and never actually reaches the player.
            ctx.Intent.MoveY = ctx.DistanceY > StopAt ? ctx.DirectionToPlayerY : 0;
        }
    }


    /// <summary>
    /// Dives at the player, strikes, climbs back out of reach and comes again. A creature that
    /// simply closes and holds ends up glued to whatever it caught, striking every frame it stays
    /// there; an attack has to be a round trip so that arriving and leaving are both visible.
    /// </summary>
    public sealed class SwoopBehavior : Behavior
    {
        /// <summary>How far above the player it waits between dives.</summary>
        public float Height = 220.0f;

        /// <summary>Centre-to-centre gap that counts as a hit. Small, because centres overlap on contact.</summary>
        public float Contact = 30.0f;

        /// <summary>Seconds it hangs at the top before the next dive.</summary>
        public float RestSeconds = 1.2f;

        private enum Phase
        {
            Climb,
            Rest,
            Dive,
        }

        private Phase phase = Phase.Climb;

        private float resting;

        protected override bool Wants(ActorContext ctx) { return PlayerIsNear(ctx); }

        public override void Run(ActorContext ctx)
        {
            ctx.Intent.FacePlayer = true;

            switch (phase)
            {
                case Phase.Climb:
                    Climb(ctx);
                    break;

                case Phase.Rest:
                    Rest(ctx);
                    break;

                case Phase.Dive:
                    Dive(ctx);
                    break;
            }
        }

        //--- Back to station: straight up, drifting along to stay over the player rather than
        //--- above where he was when it struck.
        private void Climb(ActorContext ctx)
        {
            float wanted = ctx.PlayerCenter.Y - Height;

            ctx.Intent.MoveY = ctx.ActorCenter.Y > wanted ? -1 : 0;
            ctx.Intent.Move = ctx.CenterDistanceX > 40.0f ? ctx.DirectionToPlayer : 0;

            if (ctx.ActorCenter.Y <= wanted)
            {
                phase = Phase.Rest;
                resting = RestSeconds;
            }
        }

        //--- Hangs there, so the dive reads as a decision rather than a drift.
        private void Rest(ActorContext ctx)
        {
            ctx.Intent.Move = 0;
            ctx.Intent.MoveY = 0;

            resting -= ctx.ElapsedMilliseconds / 1000.0f;

            if (resting <= 0.0f)
            {
                phase = Phase.Dive;
            }
        }

        //--- Aimed at the body, not the corner: it ends up inside the player's frame, which is the
        //--- only distance at which a peck looks like one.
        private void Dive(ActorContext ctx)
        {
            ctx.Intent.Move = ctx.CenterDistanceX > 4.0f ? ctx.DirectionToPlayer : 0;
            ctx.Intent.MoveY = ctx.CenterDistanceY > 4.0f ? ctx.DirectionToPlayerY : 0;

            if (ctx.Distance <= Contact)
            {
                ctx.Publish(RepeatSignal);
                phase = Phase.Climb;
            }
        }
    }

    /// <summary>Picks one of its attacks. The host owns the cooldown, because an attack's own animation decides when it is over.</summary>
    public sealed class RangedAttackBehavior : Behavior
    {
        /// <summary>Read by the host to set its attack delay; this behaviour never times anything itself.</summary>
        public int CooldownMilliseconds = 1999;

        public List<AttackKind> Attacks = new List<AttackKind>();

        protected override bool Wants(ActorContext ctx)
        {
            return PlayerIsNear(ctx);
        }

        public override void Run(ActorContext ctx)
        {
            ctx.Intent.FacePlayer = true;

            if (Attacks.Count == 0)
            {
                return;
            }

            switch (Attacks[Game2x4.rnd.Next(Attacks.Count)])
            {
                case AttackKind.Throw:
                    ctx.Intent.Throw = true;
                    break;
                case AttackKind.ThrowLow:
                    ctx.Intent.ThrowLow = true;
                    break;
                case AttackKind.Jump:
                    ctx.Intent.Jump = true;
                    break;
            }
        }
    }
}
