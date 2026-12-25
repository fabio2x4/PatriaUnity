using System;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Services;
using PMGuanabo2x4.Services.Events;
using PMGuanabo2x4.Sprites;

namespace PMGuanabo2x4
{
    public class MovingObject : StillObject, IMotorised, IYieldsToLoad
    {
        public Vector2 Speed { get; set; }
        public bool ActiveForMotion { get; set; }

        /// <summary>Stops at the end of its run instead of turning back.</summary>
        public bool Once { get; set; }
        private int Left;
        private int Right;
        private int Top;
        private int Bottom;

        //--- Needed to ask what is over a rider's head before carrying it there. Optional so a
        //--- platform built without one simply carries as it always did.
        private readonly Level level;

        /// <summary>True while a rider's head is against something, so the trace says it once rather than every frame.</summary>
        private bool riderBlocked;

        public MovingObject(Texture2D textureImage, Vector2 position, Vector2 speed, Point displacementTo, float scale, UserControlledSprite player, bool active = false, Level level = null)
            : base(textureImage, position, scale, player, Intent.Moving)
        {
            this.level = level;
            this.Speed = speed;
            this.ActiveForMotion = active;
            Left = (int)Math.Min(position.X, displacementTo.X);
            Right = (int)Math.Max(position.X, displacementTo.X);
            Top = (int)Math.Min(position.Y, displacementTo.Y);
            Bottom = (int)Math.Max(position.Y, displacementTo.Y);
        }

        public override void Update(GameTime gameTime)
        {
            Displacement = Vector2.Zero;

            if (ActiveForMotion)
            {
                float elapsed = (float)gameTime.ElapsedGameTime.TotalSeconds;
                Vector2 before = Position;

                // Apply velocity.
                Vector2 next = Position + (Speed * elapsed);
                next = new Vector2((float)Math.Round(next.X), (float)Math.Round(next.Y));

                //--- Two solids never share space: coming down onto a body that is not riding it, the platform turns back.
                if (Speed.Y > 0.0f && BodyBelow((int)(next.Y - Position.Y)))
                {
                    Speed *= new Vector2(1, -1);
                    next = Position;
                }

                Position = next;

                //--- What the platform actually did, which is what a rider must follow. Read rather than
                //--- recomputed from Speed, so a rider cannot drift away from the thing it stands on.
                Displacement = Position - before;

                if (Left != Right && ((CollisionRectangle.X <= Left && Speed.X < 0) || (CollisionRectangle.X >= Right && Speed.X > 0)))
                {
                    Speed *= new Vector2(-1, 1);
                    ActiveForMotion = !Once && ActiveForMotion;
                }

                if (Top != Bottom && ((CollisionRectangle.Y <= Top && Speed.Y < 0) || (CollisionRectangle.Y >= Bottom && Speed.Y > 0)))
                {
                    Speed *= new Vector2(1, -1);
                }
            }
        }

        //--- Reused by BodyBelow, so the check does not allocate every frame.
        private readonly System.Collections.Generic.List<StillObject> below = new System.Collections.Generic.List<StillObject>();

        /// <summary>True when a pushable body that is not riding this platform lies in the space it is about to come down into.</summary>
        private bool BodyBelow(int drop)
        {
            if (level == null || drop <= 0)
            {
                return false;
            }

            Rectangle mine = CollisionRectangle;
            Rectangle swept = new Rectangle(mine.X, mine.Bottom, mine.Width, drop);
            level.QuerySolids(swept, below);

            for (int i = 0; i < below.Count; i++)
            {
                PushableObject body = below[i] as PushableObject;

                if (body != null && body.IsSolid && !body.Broken && !ReferenceEquals(body.Support, this)
                    && body.CollisionRectangle.Top >= mine.Bottom - 1 && swept.Intersects(body.CollisionRectangle))
                {
                    if (Game2x4.Trace != null)
                    {
                        Game2x4.Trace.WriteLine("    platform at " + (int)position.X + "," + (int)position.Y + " turned back by " + (body.Id ?? "a body") + " under it");
                    }

                    return true;
                }
            }

            return false;
        }

        /// <summary>Dangerous only while it is actually moving. A stopped platform is a ledge.</summary>
        public override bool HazardActive { get { return Displacement != Vector2.Zero; } }

        /// <summary>Turns the platform round early, for a load it carries that has run into something.</summary>
        public void TurnBackVertically()
        {
            if (Speed.Y < 0.0f)
            {
                Speed *= new Vector2(1, -1);
            }
        }

        public override void HandleCollisions(Sprite sprite, float elapsed = 0, CollisionAxis axis = CollisionAxis.Both)
        {
            if (!ActiveInScreen || !IsSolid)
            {
                return;
            }

            if (!CollisionRectangle.Intersects(sprite.CollisionRectangle))
            {
                return;
            }

            //--- A moving ledge jumped up through, as a still one: a floor only to a body coming down onto its top (a tram's roof).
            if (OneWay && (axis == CollisionAxis.Horizontal || !LandsOnOneWay(sprite)))
            {
                return;
            }

            Vector2 depth = GeometryExtensions.GetIntersectionDepth(sprite.CollisionRectangle, CollisionRectangle);
            if (depth == Vector2.Zero)
            {
                return;
            }

            if (OneWay)
            {
                axis = CollisionAxis.Vertical;
                (sprite as UserControlledSprite)?.NoteOneWayFooting();
            }

            switch (axis)
            {
                case CollisionAxis.Horizontal:
                    // See StillObject: a shallow vertical overlap is a step, not a wall.
                    if (Math.Abs(depth.Y) > sprite.StepHeight)
                    {
                        RideHorizontal(sprite, depth, elapsed);
                    }
                    break;

                case CollisionAxis.Vertical:
                    //--- Pushed into its side by what carries him (a tram's deck against its end wall): not lifted onto its top, kept beside it.
                    if (depth.Y < 0.0f && sprite.previousBottom > CollisionRectangle.Top + sprite.StepHeight && Math.Abs(depth.Y) > Math.Abs(depth.X))
                    {
                        RideHorizontal(sprite, depth, elapsed);
                    }
                    else
                    {
                        RideVertical(sprite, depth, elapsed);
                    }
                    break;

                default:
                    if (Math.Abs(depth.Y) < Math.Abs(depth.X))
                    {
                        RideVertical(sprite, depth, elapsed);
                    }
                    else
                    {
                        RideHorizontal(sprite, depth, elapsed);
                    }
                    break;
            }
        }

        /// <summary>
        /// Separates along Y and carries the rider with the platform.
        /// </summary>
        private void RideVertical(Sprite sprite, Vector2 depth, float elapsed)
        {
            if (sprite.previousBottom <= CollisionRectangle.Top)
            {
                sprite.UpdateGroundState(CollisionType.RectangleRectangle, collisionRectangle: this.CollisionRectangle);
            }

            // Only a body resting on top is carried; one pushed down by the underside is not. A platform waiting for its signal carries nothing.
            bool ridingOnTop = depth.Y < 0.0f;
            Vector2 carry = ridingOnTop && ActiveForMotion ? Speed * elapsed : Vector2.Zero;

            //--- A rider has a head, and the platform may not drive it through a ceiling. Same rule the
            //--- crate follows: the rise is clamped and the platform turns back, so platform, rider and
            //--- lid stack as solid blocks rather than the rider being squeezed out sideways.
            if (ridingOnTop && carry.Y < 0.0f && level != null)
            {
                Rectangle head = sprite.CollisionRectangle;
                head.Y += (int)depth.Y;

                int wanted = (int)Math.Ceiling(-carry.Y);
                int room = level.ClearanceAbove(head, wanted, null, this);

                if (room < wanted)
                {
                    if (Game2x4.Trace != null && !riderBlocked)
                    {
                        Game2x4.Trace.WriteLine("    platform at " + (int)position.X + "," + (int)position.Y + " turned back by a rider under a ceiling");
                    }

                    carry.Y = -room;
                    TurnBackVertically();
                }

                riderBlocked = room < wanted;
            }

            //--- Coming down on a body that is standing on something, the platform gives way; otherwise it drove him into the ground.
            if (!ridingOnTop && Speed.Y > 0.0f && sprite.OnGround)
            {
                if (Game2x4.Trace != null)
                {
                    Game2x4.Trace.WriteLine("    platform at " + (int)position.X + "," + (int)position.Y + " turned back by a body standing under it");
                }

                Speed *= new Vector2(1, -1);
            }

            sprite.Position = new Vector2(
                sprite.Position.X + carry.X,
                sprite.Position.Y + depth.Y + carry.Y);
            sprite.ReportVerticalContact(depth.Y);

            if (ridingOnTop && BoardedSignal != null && level != null && sprite is UserControlledSprite && !level.Events.HasFired(BoardedSignal))
            {
                level.Events.Publish(BoardedSignal);
            }
        }

        /// <summary>Published once when he first stands on it (MovingObjectModel.BoardedSignal).</summary>
        public string BoardedSignal { get; set; }

        private void RideHorizontal(Sprite sprite, Vector2 depth, float elapsed)
        {
            //--- Its own speed added only when it comes into him; going away from him, it left him a hair inside it and the vertical pass lifted him on top.
            float push = ActiveForMotion && Math.Sign(Speed.X) == Math.Sign(depth.X) ? Speed.X * elapsed : 0.0f;
            sprite.Position = new Vector2(sprite.Position.X + depth.X + push, sprite.Position.Y);
            sprite.ReportHorizontalContact(depth.X);
        }

        /// <summary>Where a rope from the middle of its top runs up to, a hoist's sheave; none draws no rope.</summary>
        public Vector2? HangsFrom { get; set; }

        /// <summary>The rod it rises on, drawn under the middle of its picture down to RamFoot, where it goes into the ground.</summary>
        public Texture2D Ram { get; set; }
        public float RamFoot { get; set; }

        //--- Fixed to the deck, so its marks rise with it; only as much shows as has come up out of the ground, behind the deck.
        private void DrawRam(SpriteBatch spriteBatch)
        {
            if (Ram == null || Hidden)
            {
                return;
            }

            float top = Position.Y + (Height - 6) * scale;
            int rows = Math.Min(Ram.Height, (int)((RamFoot - top) / scale));
            if (rows <= 0)
            {
                return;
            }

            Vector2 at = new Vector2(Position.X + (Width - Ram.Width) * scale / 2.0f, top);
            spriteBatch.Draw(Ram, at, new Rectangle(0, 0, Ram.Width, rows), Tint * Presence, 0.0f, Vector2.Zero, scale, SpriteEffects.None, DrawDepth + 0.000001f);
        }

        public override void Draw(GameTime gameTime, SpriteBatch spriteBatch)
        {
            base.Draw(gameTime, spriteBatch);
            DrawRam(spriteBatch);
            Texture2D line = CommonTextures.EmptyTexture4Line;

            if (HangsFrom == null || line == null || Hidden)
            {
                return;
            }

            Rectangle deck = CollisionRectangle;
            Vector2 from = HangsFrom.Value;
            Vector2 along = new Vector2(deck.Center.X, deck.Top) - from;
            spriteBatch.Draw(line, from, null, new Color(20, 17, 14), (float)Math.Atan2(along.Y, along.X), Vector2.Zero,
                new Vector2(along.Length(), 3.0f), SpriteEffects.None, DrawDepth + 0.001f);
        }
    }
}
