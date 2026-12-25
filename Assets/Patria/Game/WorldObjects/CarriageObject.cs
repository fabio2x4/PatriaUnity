using System;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Models;
using PMGuanabo2x4.Sprites;

namespace PMGuanabo2x4
{
    /// <summary>A platform hung on chains from a trolley on a girder that falls to the east (tools/ballpen/winch.py): a wheel winds it west and up while
    /// he pulls and holds it while he holds on; let go, it rolls back down the girder, gathering speed, carrying whoever stands on it.</summary>
    public class CarriageObject : MovingObject
    {
        private readonly CarriageObjectModel model;
        private readonly Level level;
        private readonly Vector2 rest;
        private readonly float reach;
        private readonly float slope;
        private readonly Vector2 girder;
        private readonly Texture2D trolley;
        private readonly Texture2D chain;
        private readonly Rectangle link;
        private readonly float windSpeed;
        private readonly float rollAccel;
        private readonly float rollMax;
        private float velocity;

        private const float DefaultWindSpeed = 85.0f;
        private const float DefaultRollAccel = 70.0f;
        private const float DefaultRollMax = 150.0f;

        /// <summary>How far west of where it rests it is wound.</summary>
        public float Travel { get; private set; }

        /// <summary>The wheel that winds it, tied after every object is built.</summary>
        public WheelObject WoundBy { get; set; }

        public CarriageObject(Texture2D textureImage, Texture2D trolley, Texture2D chain, CarriageObjectModel model, UserControlledSprite player, Level level)
            : base(textureImage, new Vector2(model.Position.X, model.Position.Y), Vector2.Zero, model.Position, model.Scale > 0.0f ? model.Scale : 1.0f, player, true, level)
        {
            this.model = model;
            this.level = level;
            this.rest = new Vector2(model.Position.X, model.Position.Y);
            this.reach = model.Reach;
            this.slope = model.Slope;
            this.girder = model.Girder != null && model.Girder.Length == 2 ? new Vector2(model.Girder[0], model.Girder[1]) : rest;
            this.trolley = trolley;
            this.chain = chain;
            this.link = model.Link != null && model.Link.Length == 4 ? new Rectangle(model.Link[0], model.Link[1], model.Link[2], model.Link[3]) : Rectangle.Empty;
            this.windSpeed = model.WindSpeed > 0.0f ? model.WindSpeed : DefaultWindSpeed;
            this.rollAccel = model.RollAccel > 0.0f ? model.RollAccel : DefaultRollAccel;
            this.rollMax = model.RollMax > 0.0f ? model.RollMax : DefaultRollMax;
            FitBox(model.Box);
        }

        /// <summary>The girder's middle line at world x.</summary>
        private float GirderY(float x)
        {
            return girder.Y + ((x - girder.X) * slope);
        }

        public override void Update(GameTime gameTime)
        {
            float elapsed = (float)gameTime.ElapsedGameTime.TotalSeconds;
            Displacement = Vector2.Zero;

            if (elapsed <= 0.0f)
            {
                return;
            }

            bool held = WoundBy != null && WoundBy.Held;

            //--- Held, the wheel sets its pace or holds it; free, it runs down the girder.
            velocity = held ? WoundBy.Wind * windSpeed : Math.Max(-rollMax, velocity - (rollAccel * elapsed));
            float was = Travel;
            Travel = MathHelper.Clamp(Travel + (velocity * elapsed), 0.0f, reach);

            if (Travel >= reach && velocity > 0.0f)
            {
                velocity = 0.0f;
            }

            if (Travel <= 0.0f && velocity < 0.0f)
            {
                if (was > 0.0f)
                {
                    Game2x4.Trace?.WriteLine("    " + (Id ?? "carriage") + " comes to rest at the girder's foot at " + (int)(-velocity) + " px/s");

                    if (!string.IsNullOrWhiteSpace(model.Arrives))
                    {
                        level?.Events.Publish(model.Arrives);
                    }
                }

                velocity = 0.0f;
            }

            Vector2 before = Position;
            Vector2 next = new Vector2((float)Math.Round(rest.X - Travel), (float)Math.Round(rest.Y - (slope * Travel)));

            //--- What a rider follows is what it actually did this update.
            Speed = (next - before) / elapsed;
            Position = next;
            Displacement = next - before;
        }

        public override void Draw(GameTime gameTime, SpriteBatch spriteBatch)
        {
            base.Draw(gameTime, spriteBatch);

            if (Hidden || trolley == null)
            {
                return;
            }

            //--- The trolley on the girder over the deck's middle, and the chains from its hooks to the deck's eyes.
            Rectangle deck = CollisionRectangle;
            float middle = deck.Center.X;
            float[] hooks = model.Hooks ?? new float[] { 10, 66, 41 };
            float[] eyes = model.Eyes ?? new float[] { 30, 214, 13 };
            Vector2 at = new Vector2((float)Math.Round(middle - (trolley.Width * 0.5f)), (float)Math.Round(GirderY(middle) + 4.0f - model.TrolleyWheels));
            spriteBatch.Draw(trolley, at, null, Tint, 0.0f, Vector2.Zero, 1.0f, SpriteEffects.None, DrawDepth + 0.0002f);

            if (chain != null)
            {
                for (int k = 0; k < 2; k++)
                {
                    DrawChain(spriteBatch, chain, link, at + new Vector2(hooks[k], hooks[2]), Position + new Vector2(eyes[k], eyes[2]), DrawDepth + 0.0003f);
                }

                //--- The drive chain from the trolley back along the girder to the wheel's sheave.
                if (WoundBy != null && WoundBy.Sheave.HasValue)
                {
                    DrawChain(spriteBatch, chain, link, at + new Vector2(4.0f, model.TrolleyWheels - 2.0f), WoundBy.Sheave.Value, DrawDepth + 0.0003f);
                }
            }
        }

        /// <summary>A chain from a to b, link after link of the picture's one link, each turned along it.</summary>
        public static void DrawChain(SpriteBatch spriteBatch, Texture2D chain, Rectangle link, Vector2 a, Vector2 b, float depth)
        {
            Rectangle source = link.Width > 0 ? link : new Rectangle(0, 0, chain.Width, chain.Height);
            Vector2 along = b - a;
            float length = along.Length();
            float step = Math.Max(4.0f, source.Height - 3.0f);

            if (length < 1.0f)
            {
                return;
            }

            Vector2 dir = along / length;
            float turn = (float)Math.Atan2(dir.Y, dir.X) - MathHelper.PiOver2;
            Vector2 origin = new Vector2(source.Width * 0.5f, 0.0f);

            for (float d = 0.0f; d < length; d += step)
            {
                Rectangle part = source;
                part.Height = (int)Math.Min(source.Height, Math.Ceiling(length - d));
                spriteBatch.Draw(chain, a + (dir * d), part, Color.White, turn, origin, 1.0f, Microsoft.Xna.Framework.Graphics.SpriteEffects.None, depth);
            }
        }
    }
}
