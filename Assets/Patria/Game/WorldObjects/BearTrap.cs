using System.Linq;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Sprites;

namespace PMGuanabo2x4.WorldObjects
{
    /// <summary>
    /// A trap that holds the player instead of hurting him. Everything else in the catalogue either
    /// damages him or is a wall he collides with; this one takes his movement away, which only the
    /// rope has done before — and where the rope is something he chooses to take, this one takes him.
    /// </summary>
    /// <remarks>
    /// It lives beside the solid rather than inside it, because a trap is state a plain
    /// <see cref="StillObject"/> has no business carrying and because the next capability that needs
    /// a per-frame life of its own — buoyancy — will want the same shape.
    /// </remarks>
    public sealed class BearTrap : IHolds
    {
        private readonly StillObject owner;
        private readonly Level level;

        /// <summary>Seconds of grip it closes with, before any struggling.</summary>
        private readonly float holdsFor;

        private readonly string snapSignal;
        private readonly string freedSignal;

        //--- The two faces of it. A trap whose jaws never visibly close reads as a trap that is broken.
        private readonly Texture2D setArt;
        private readonly Texture2D shutArt;

        /// <summary>Seconds a fresh press takes off the grip. Mashing frees him in about a third of the time.</summary>
        private const float StruggleBite = 0.28f;

        /// <summary>Grip left. Above zero it has him; at or below zero it is open again.</summary>
        private float grip;

        /// <summary>True once it has closed on him, until he is clear of it and it can set again.</summary>
        private bool sprung;

        /// <summary>Seconds it has actually had him, so the trace can show what struggling was worth.</summary>
        private float held;

        public BearTrap(StillObject owner, SpriteModelBase model, Level level)
        {
            this.owner = owner;
            this.level = level;
            this.holdsFor = model.HoldsFor;
            this.snapSignal = model.SnapSignal;
            this.freedSignal = model.FreedSignal;

            this.setArt = owner.Texture;
            this.shutArt = level == null || string.IsNullOrWhiteSpace(model.ShutTexture)
                ? null
                : level.TexturesRepository.FirstOrDefault(t => t.Name == model.ShutTexture);
        }

        /// <summary>True while it has hold of him, which is what the player's physics asks.</summary>
        public bool Holding { get { return grip > 0.0f; } }

        /// <summary>True while it is set and waiting. Drawn open; anything else is drawn shut.</summary>
        public bool IsOpen { get { return !sprung; } }

        /// <summary>
        /// Watches for a foot. It only closes on someone standing in it, not on someone passing over
        /// it in the air — a trap you can jump is a trap, and one that catches a jump is a ceiling.
        /// </summary>
        public void Update(UserControlledSprite player)
        {
            if (player == null || player.IsDead())
            {
                return;
            }

            //--- Made safe, by a stone sprung in it or by its own snap, it lies shut for good: a lazo does not set itself again.
            if (!owner.IsArmed && !Holding)
            {
                if (!sprung)
                {
                    sprung = true;
                    owner.ShowTexture(shutArt);
                    Trace("    trap " + Name + " lies sprung");
                }

                return;
            }

            bool inside = Touches(player);

            //--- Once he is out of it and clear, it sets again. That is what makes it a puzzle object
            //--- rather than a one-shot: shove it somewhere else and it works a second time.
            if (sprung && !Holding && !inside)
            {
                sprung = false;
                owner.ShowTexture(setArt);

                if (Game2x4.Trace != null)
                {
                    Game2x4.Trace.WriteLine("    trap " + Name + " set again");
                }
            }

            if (sprung || Holding || !inside || !player.OnGround || !owner.IsArmed)
            {
                return;
            }

            Snap(player);
        }

        private void Snap(UserControlledSprite player)
        {
            sprung = true;
            grip = holdsFor;
            held = 0.0f;
            owner.ShowTexture(shutArt);

            player.CaughtIn(this);
            Announce(snapSignal);

            if (Game2x4.Trace != null)
            {
                Game2x4.Trace.WriteLine("    trap " + Name + " closed on the player for " + holdsFor.ToString("F1") + "s");
            }
        }

        /// <summary>
        /// One frame of being held. He is pinned where the trap is and cannot walk or jump out of it;
        /// gravity is left alone, so a trap whose ground has gone does not leave him hanging in air.
        /// </summary>
        public void Hold(UserControlledSprite player, float elapsed, bool struggled)
        {
            grip -= elapsed;
            held += elapsed;

            if (struggled)
            {
                grip -= StruggleBite;
            }

            //--- Pinned by the middle, so he is held at the trap and not merely slowed down in it.
            Rectangle jaws = owner.CollisionRectangle;
            Rectangle body = player.CollisionRectangle;

            player.Position = new Vector2(
                jaws.Center.X - (body.Width * 0.5f) - (body.X - player.Position.X),
                player.Position.Y);

            if (grip > 0.0f)
            {
                return;
            }

            grip = 0.0f;
            player.BreakFree();
            Announce(freedSignal);

            if (Game2x4.Trace != null)
            {
                Game2x4.Trace.WriteLine("    trap " + Name + " let the player go after " + held.ToString("F2") + "s of " + holdsFor.ToString("F2"));
            }
        }

        /// <summary>A skin, because collision has already pushed him to exactly touching and touching reads as apart.</summary>
        private bool Touches(UserControlledSprite player)
        {
            Rectangle jaws = owner.CollisionRectangle;
            jaws.Inflate(2, 2);

            return jaws.Intersects(player.CollisionRectangle);
        }

        private void Announce(string signal)
        {
            if (!string.IsNullOrWhiteSpace(signal) && level != null)
            {
                level.Events.Publish(signal);
            }
        }

        private static void Trace(string line)
        {
            Game2x4.Trace?.WriteLine(line);
        }

        private string Name
        {
            get { return owner.Id ?? owner.Intent.ToString(); }
        }
    }
}
