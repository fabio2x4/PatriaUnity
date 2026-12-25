using System;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Models;
using PMGuanabo2x4.Sprites;

namespace PMGuanabo2x4
{
    /// <summary>Walked into and taken: life back, a cue and a signal. Hops out of a crate when it is revealed by one.</summary>
    public class PickupObject : StillObject
    {
        private readonly Level level;
        private readonly int health;
        private readonly string cue;
        private readonly string item;
        private readonly string page;
        private readonly bool stone;
        private readonly bool endless;
        private readonly bool renews;

        /// <summary>Taken, and waiting for him to be out of view to grow back.</summary>
        private bool gone;

        /// <summary>How far off he must be before a renewing pickup is back: out of the view either way.</summary>
        private const float RenewDistance = 900.0f;
        private float clock;

        /// <summary>Taken and on its way to his hand: the seconds since, negative when it is not.</summary>
        private float flying = -1.0f;
        private const float FlySeconds = 0.24f, FlyRise = 26.0f;
        private float hopSpeed;
        private bool hopping;

        /// <summary>What a checkpoint remembers it was taken by.</summary>
        public string Signal { get; private set; }

        private const float HopLaunch = 320.0f;
        private const float HopGravity = 1500.0f;
        private const float BobPixels = 2.0f;

        public PickupObject(Texture2D textureImage, PickupObjectModel model, int modelIndex, UserControlledSprite player, Level level)
            : base(textureImage, new Vector2(model.Position.X, model.Position.Y), model.Scale > 0.0f ? model.Scale : 1.0f, player, Intent.Pickup)
        {
            this.level = level;
            this.health = model.Health;
            this.cue = model.Cue;
            this.item = model.Item;
            this.page = model.Page;
            this.stone = model.Stone;
            this.endless = model.Endless;
            this.renews = model.Renews;
            this.Signal = string.IsNullOrWhiteSpace(model.Signal) ? "taken." + (model.Id ?? "pickup " + modelIndex) : model.Signal;
            this.Passable = true;
        }

        /// <summary>Thrown up out of a crate that broke somewhere else than its author meant: from there, not from where it was written.</summary>
        public void SpillFrom(Rectangle crate)
        {
            position = new Vector2(crate.Center.X - (Texture.Width * scale * 0.5f), crate.Bottom - (Texture.Height * scale));
            Pop();
        }

        /// <summary>Thrown up out of whatever was holding it, to land on the ground beneath.</summary>
        public void Pop()
        {
            hopping = true;
            hopSpeed = -HopLaunch;
        }

        public override void Update(GameTime gameTime)
        {
            float elapsed = (float)gameTime.ElapsedGameTime.TotalSeconds;
            clock += elapsed;

            if (Hidden || Broken)
            {
                return;
            }

            if (gone)
            {
                Regrow();
                return;
            }

            if (flying >= 0.0f)
            {
                flying += elapsed;
                if (flying >= FlySeconds)
                {
                    flying = -1.0f;
                    gone = renews;
                    Broken = !renews;
                }

                return;
            }

            if (hopping)
            {
                hopSpeed += HopGravity * elapsed;
                float next = position.Y + (hopSpeed * elapsed);
                float ground = level.GroundBelow(CollisionRectangle.Center.X, position.Y + (Texture.Height * scale * 0.5f));

                if (hopSpeed > 0.0f && next + (Texture.Height * scale) >= ground)
                {
                    next = ground - (Texture.Height * scale);
                    hopping = false;
                }

                position.Y = (float)Math.Round(next);
            }

            //--- A stone is stooped for with D (Level.TakeStoneAt); anything else is taken on touch.
            if (Player != null && !hopping && !stone && Player.CollisionRectangle.Intersects(CollisionRectangle))
            {
                Take();
            }
        }

        /// <summary>A stone to stoop for: a heap, or one lying alone.</summary>
        public bool IsStone { get { return stone && !hopping && !Hidden && !Broken; } }

        /// <summary>Gives up one stone: a heap stays where it is, a single stone is gone.</summary>
        public void GiveStone()
        {
            if (!endless)
            {
                Take();
            }
        }

        private void Take()
        {
            //--- A spent thing the jolongo has no room for stays where it lies.
            bool spent = Services.Backpack.Item(item)?.Spent == true;

            if (spent && !level.GrantItem(item))
            {
                return;
            }

            //--- A stone is already in his hand; anything else goes to it.
            flying = stone ? -1.0f : 0.0f;
            gone = stone && renews;
            Broken = stone && !renews;
            Player.Heal(health);

            if (!string.IsNullOrWhiteSpace(cue))
            {
                Game2x4.PlayCue(cue);
            }

            if (!spent)
            {
                level.GrantItem(item);
            }

            level.FindPage(page);
            level.Events.Publish(Signal);

            if (Game2x4.Trace != null)
            {
                Game2x4.Trace.WriteLine("    took " + (Id ?? "pickup") + (health > 0 ? ", " + health + " life" : string.Empty));
            }
        }

        /// <summary>Back where it was once he is far enough off not to see it come.</summary>
        private void Regrow()
        {
            if (Player == null || Math.Abs(Player.CollisionRectangle.Center.X - CollisionRectangle.Center.X) < RenewDistance)
            {
                return;
            }

            gone = false;

            if (Game2x4.Trace != null)
            {
                Game2x4.Trace.WriteLine("    " + (Id ?? "pickup") + " grew back");
            }
        }

        public override void Draw(GameTime gameTime, SpriteBatch spriteBatch)
        {
            if (gone)
            {
                return;
            }

            if (flying >= 0.0f)
            {
                float t = MathHelper.Clamp(flying / FlySeconds, 0.0f, 1.0f);
                Vector2 half = new Vector2(Texture.Width, Texture.Height) / 2.0f;
                Vector2 to = Player.CollisionRectangle.Center.ToVector2();
                Vector2 at = Vector2.Lerp(position + (half * scale), to, t * t) - new Vector2(0.0f, (float)Math.Sin(t * MathHelper.Pi) * FlyRise);
                spriteBatch.Draw(textureImage, at, null, Color.White, 0.0f, half, scale * (1.0f - (0.5f * t * t)), SpriteEffects.None, DrawDepth);
                return;
            }

            //--- A slow bob, so something to take reads apart from the scenery around it.
            Vector2 bob = hopping || stone ? Vector2.Zero : new Vector2(0.0f, (float)Math.Round(Math.Sin(clock * 3.0f) * BobPixels));
            spriteBatch.Draw(textureImage, position + bob, null, Color.White, 0.0f, Vector2.Zero, scale, SpriteEffects.None, DrawDepth);
        }
    }
}
