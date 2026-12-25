using System;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Models;
using PMGuanabo2x4.Sprites;

namespace PMGuanabo2x4
{
    /// <summary>A vine, a ladder or a net: a picture and the volume he can climb in. Never solid. A ladder may stand leaning, to be pushed over onto what it is for.</summary>
    public class ClimbableObject : StillObject
    {
        private readonly Point size;
        private readonly ClimbableObjectModel model;
        private readonly Level level;

        /// <summary>He can move across it as well as up; otherwise it holds him to its middle.</summary>
        public bool Wide { get; private set; }

        /// <summary>A ladder: he climbs it facing it, his back to the view, not in profile as on a vine or a rope.</summary>
        public bool Ladder { get; private set; }

        //--- A leaning ladder: its angle now, where it goes, how fast it is turning, how long he has leant on it.
        private readonly bool leans;
        private float angle;
        private float angleTo;
        private float turnSpeed;
        private bool falling;
        private float pushedFor;

        /// <summary>How long he must lean into it before it goes, and how long it takes to come over.</summary>
        private const float PushSeconds = 0.45f;
        private const float OverSeconds = 1.0f;

        /// <summary>How far from his hands the ladder may be and still be leant on.</summary>
        private const int PushReach = 14;

        public ClimbableObject(Texture2D textureImage, ClimbableObjectModel model, UserControlledSprite player, Level level = null)
            : base(textureImage, new Vector2(model.Position.X, model.Position.Y), model.Scale > 0.0f ? model.Scale : 1.0f, player, Intent.Climbable)
        {
            this.size = model.Size;
            this.model = model;
            this.level = level;
            this.Wide = model.Wide;
            this.Passable = true;
            string picture = model.TextureName ?? string.Empty;
            this.Ladder = !model.Wide && (model.Ladder ?? (picture.Contains("LADDER", StringComparison.OrdinalIgnoreCase) || picture.Contains("RUNG", StringComparison.OrdinalIgnoreCase)));

            leans = model.Lean != 0.0f || model.LeansTo != 0.0f;
            angle = MathHelper.ToRadians(model.Lean);
            angleTo = MathHelper.ToRadians(model.LeansTo);

            //--- A vine's volume is its drawing's; an authored Size and a leaning ladder's rails keep their own.
            if (!leans && (size.X <= 0 || size.Y <= 0))
            {
                FitBox(model.Box);
            }

            //--- Pushed over before the last checkpoint: lying where it came to rest.
            if (leans && level != null && !string.IsNullOrWhiteSpace(model.Rests) && level.Events.HasFired(model.Rests))
            {
                angle = angleTo;
            }
        }

        /// <summary>True when he can climb it: always, unless it is a ladder still standing where it was left.</summary>
        public bool Climbable
        {
            get { return !leans || (!falling && angle == angleTo); }
        }

        /// <summary>The middle of its foot, in the world, which a leaning ladder turns about.</summary>
        private Vector2 Foot
        {
            get { return position + new Vector2(textureImage.Width * scale * 0.5f, textureImage.Height * scale); }
        }

        /// <summary>Where along x its middle is at a height: straight up for a vine, along the rails for a leaning ladder.</summary>
        public float CentreXAt(float y)
        {
            if (!leans)
            {
                return CollisionRectangle.Center.X;
            }

            return Foot.X + ((Foot.Y - y) * (float)Math.Tan(angle));
        }

        public override void Update(GameTime gameTime)
        {
            if (!leans)
            {
                return;
            }

            float elapsed = (float)gameTime.ElapsedGameTime.TotalSeconds;

            if (falling)
            {
                //--- Over about its foot, gathering speed as a falling thing does, until it lies against what it was pushed onto.
                float left = Math.Abs(angleTo - angle);
                turnSpeed += 2.0f * Math.Abs(angleTo - MathHelper.ToRadians(model.Lean)) / (OverSeconds * OverSeconds) * elapsed;
                float step = Math.Min(left, turnSpeed * elapsed);
                angle += Math.Sign(angleTo - angle) * step;

                if (step >= left)
                {
                    angle = angleTo;
                    falling = false;
                    Game2x4.Trace?.WriteLine("    " + (Id ?? "ladder") + " comes to rest at " + (int)model.LeansTo + " degrees");
                    level?.Events.Publish(model.Rests);
                }

                return;
            }

            if (angle == angleTo || Player == null)
            {
                return;
            }

            //--- He leans into it at the height of his hands, on the side it is to go away from, pressing that way.
            int side = Math.Sign(angleTo - angle);
            Rectangle body = Player.CollisionRectangle;
            float rail = CentreXAt(body.Top + 50);
            float front = side > 0 ? body.Right : body.Left;
            bool touching = Math.Abs(front - rail) <= PushReach && body.Bottom >= Foot.Y - 20 && body.Bottom <= Foot.Y + 20;
            bool pressing = touching && Player.OnGround && Controls.Held(side > 0 ? Act.Right : Act.Left) && Player.FreeToPry;

            if (!pressing)
            {
                pushedFor = 0.0f;

                if (ReferenceEquals(Player.PushingOver, this))
                {
                    Player.StopPushingOver();
                }

                return;
            }

            Player.PushOver(this, side);
            pushedFor += elapsed;

            if (pushedFor >= PushSeconds)
            {
                falling = true;
                turnSpeed = 0.0f;
                Player.StopPushingOver();
                Game2x4.Trace?.WriteLine("    " + (Id ?? "ladder") + " pushed over " + (side > 0 ? "east" : "west"));
                level?.Events.Publish(model.Pushed);
            }
        }

        /// <summary>Drawn only as far down as it can be climbed, the picture repeated if the climb is longer, so a vine never shows below where his hands can take it.</summary>
        public override void Draw(GameTime gameTime, SpriteBatch spriteBatch)
        {
            if (leans)
            {
                spriteBatch.Draw(textureImage, Foot, null, Color.White, angle, new Vector2(textureImage.Width * 0.5f, textureImage.Height), scale, SpriteEffects.None, DrawDepth);
                return;
            }

            if (size.Y <= 0)
            {
                base.Draw(gameTime, spriteBatch);
                return;
            }

            int drawn = 0;
            int tall = (int)(textureImage.Height * scale);

            while (drawn < size.Y && tall > 0)
            {
                int piece = System.Math.Min(tall, size.Y - drawn);
                Rectangle part = new Rectangle(0, 0, textureImage.Width, (int)System.Math.Ceiling(piece / scale));
                spriteBatch.Draw(textureImage, position + new Vector2(0, drawn), part, Color.White, 0.0f, Vector2.Zero, scale, SpriteEffects.None, DrawDepth);
                drawn += piece;
            }
        }

        public override Rectangle CollisionRectangle
        {
            get
            {
                if (leans)
                {
                    //--- The box round its rails as it leans now: what is climbed, and what is culled by.
                    float length = textureImage.Height * scale;
                    Vector2 top = Foot + (length * new Vector2((float)Math.Sin(angle), -(float)Math.Cos(angle)));
                    float half = textureImage.Width * scale * 0.5f;
                    int x0 = (int)Math.Floor(Math.Min(Foot.X, top.X) - half);
                    int x1 = (int)Math.Ceiling(Math.Max(Foot.X, top.X) + half);
                    return new Rectangle(x0, (int)Math.Floor(top.Y), x1 - x0, (int)Math.Ceiling(Foot.Y - top.Y));
                }

                return size.X > 0 && size.Y > 0
                    ? new Rectangle((int)position.X, (int)position.Y, size.X, size.Y)
                    : base.CollisionRectangle;
            }
        }
    }
}
