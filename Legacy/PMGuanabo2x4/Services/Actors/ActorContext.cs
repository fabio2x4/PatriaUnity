using System;
using Microsoft.Xna.Framework;
using PMGuanabo2x4.Sprites;

namespace PMGuanabo2x4.Services.Actors
{
    /// <summary>What an actor wants this frame. Behaviours write it; the sprite's own action methods read it.</summary>
    public struct ActorIntent
    {
        public bool Throw;
        public bool ThrowLow;
        public bool Jump;

        /// <summary>-1 left, 0 hold, 1 right. Null leaves the sprite's own steering alone.</summary>
        public int? Move;

        /// <summary>-1 up, 0 hold, 1 down. Only a flier can act on it; anything else is held down by gravity.</summary>
        public int? MoveY;

        /// <summary>True turns to the player, false turns away, null leaves facing alone.</summary>
        public bool? FacePlayer;

        public void Clear()
        {
            Throw = false;
            ThrowLow = false;
            Jump = false;
            Move = null;
            MoveY = null;
            FacePlayer = null;
        }
    }

    /// <summary>Everything a behaviour is allowed to know. Perception lives here rather than in each sprite.</summary>
    public sealed class ActorContext
    {
        public Sprite Actor;
        public UserControlledSprite Player;
        public Level Level;

        /// <summary>Milliseconds since the last think, for cooldowns.</summary>
        public int ElapsedMilliseconds;

        public ActorIntent Intent;

        public float DistanceX
        {
            get { return Math.Abs(Player.Position.X - Actor.Position.X); }
        }

        public float DistanceY
        {
            get { return Math.Abs(Player.Position.Y - Actor.Position.Y); }
        }

        /// <summary>
        /// Horizontal gap between collider centres. Position is a sprite's top-left corner, so
        /// measuring from it leaves an actor visibly short of what the numbers call contact.
        /// </summary>
        public float CenterDistanceX
        {
            get { return Math.Abs(Center(Player).X - Center(Actor).X); }
        }

        /// <summary>Vertical gap between collider centres.</summary>
        public float CenterDistanceY
        {
            get { return Math.Abs(Center(Player).Y - Center(Actor).Y); }
        }

        /// <summary>The player's collider centre, for anything steering at the body rather than the corner.</summary>
        public Vector2 PlayerCenter
        {
            get { return Center(Player); }
        }

        /// <summary>This actor's own collider centre.</summary>
        public Vector2 ActorCenter
        {
            get { return Center(Actor); }
        }

        /// <summary>Straight-line distance between colliders' centres.</summary>
        public float Distance
        {
            get { return Vector2.Distance(Center(Actor), Center(Player)); }
        }

        /// <summary>-1 when the player is to the left, 1 when to the right.</summary>
        public int DirectionToPlayer
        {
            get { return Player.Position.X < Actor.Position.X ? -1 : 1; }
        }

        /// <summary>-1 when the player is above, 1 when below. Screen Y, so down is positive.</summary>
        public int DirectionToPlayerY
        {
            get { return Player.CollisionRectangle.Center.Y < Actor.CollisionRectangle.Center.Y ? -1 : 1; }
        }

        /// <summary>True when the player is roughly level, not on a ledge far above or below.</summary>
        public bool PlayerIsLevel(float slack)
        {
            //--- A huge slack means unconstrained; (int)float.MaxValue overflows and made this always false.
            if (slack >= 100000.0f)
            {
                return true;
            }

            Rectangle mine = Actor.CollisionRectangle;
            mine.Inflate(0, (int)MathHelper.Clamp(slack, 0.0f, 100000.0f));
            Rectangle theirs = Player.CollisionRectangle;

            return mine.Top <= theirs.Bottom && theirs.Top <= mine.Bottom;
        }

        /// <summary>True once that signal has fired in this chapter, so a behaviour can be gated on it.</summary>
        public bool HasFired(string signal)
        {
            return Level != null && Level.Events.HasFired(signal);
        }

        /// <summary>Publishes onto the level's bus, which is how an actor's perception reaches doors and reactions.</summary>
        public void Publish(string signal)
        {
            if (Level != null && !string.IsNullOrWhiteSpace(signal))
            {
                Level.Events.Publish(signal);
            }
        }

        private static Vector2 Center(Sprite s)
        {
            Rectangle r = s.CollisionRectangle;
            return new Vector2(r.Center.X, r.Center.Y);
        }
    }
}
