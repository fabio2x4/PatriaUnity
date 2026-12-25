using System;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Models;
using PMGuanabo2x4.Sprites;

namespace PMGuanabo2x4.Creatures
{
    /// <summary>
    /// Mosquitoes over the cenagal, or bees on the road when the level gives it a sheet: a cloud that hangs
    /// over its stretch, finds his head while he is in it, and every few seconds makes him flinch; with
    /// FollowSeconds it stays on him wherever he goes for that long, then flies off for good. A kick
    /// through the cloud swats a few; swat them all and it is over. Says WakeSignal as it finds him,
    /// HideSignal as it lets him go and FleeSignal when the last is swatted.
    /// </summary>
    public sealed class Swarm : Creature
    {
        private const int Specks = 28;
        private const float FlinchEvery = 2.8f;

        /// <summary>A cloud of bees is fewer and bigger than one of mosquitoes.</summary>
        private const int Bees = 9;
        private const float BeeScale = 0.5f;

        /// <summary>The bee sheet: frames side by side, one row, square to its height or wider.</summary>
        private readonly Texture2D sheet;
        private readonly int frames;

        /// <summary>How many a kick through the cloud swats.</summary>
        private const int SwatBees = 3;
        private const int SwatSpecks = 9;

        private int alive;

        /// <summary>Following him out of its stretch, and how long it has; then leaving, and how long it has been going.</summary>
        private bool following;
        private float followLeft;
        private bool leaving;
        private float gone;

        /// <summary>Seconds a leaving swarm is still drawn as it climbs away.</summary>
        private const float LeaveSeconds = 4.0f;

        private readonly Vector2 home;
        private readonly float[] phase = new float[Specks];
        private readonly float[] radius = new float[Specks];
        private Vector2 centre;
        private float time;
        private float bite;
        private bool onHim;

        public Swarm(Level level, CreatureModel model)
            : base(level, model)
        {
            home = new Vector2(model.Position.X, model.Position.Y - 120.0f);
            centre = home;

            if (!string.IsNullOrEmpty(model.TextureName))
            {
                sheet = Load(model.TextureName);
                frames = Math.Max(1, sheet.Width / 50);
            }

            alive = sheet != null ? Bees : Specks;

            for (int i = 0; i < Specks; i++)
            {
                phase[i] = (float)Game2x4.rnd.NextDouble() * MathHelper.TwoPi;
                radius[i] = 10.0f + ((float)Game2x4.rnd.NextDouble() * 34.0f);
            }
        }

        public override bool Present { get { return alive > 0; } }

        public override Rectangle Body { get { return Rectangle.Empty; } }

        public override bool Reached(Rectangle reach) { return alive > 0 && reach.Intersects(Bounds); }

        public override Rectangle Bounds
        {
            get { return new Rectangle((int)centre.X - 60, (int)centre.Y - 60, 120, 120); }
        }

        public override KickResult Kicked(int fromSide)
        {
            alive = Math.Max(0, alive - (sheet != null ? SwatBees : SwatSpecks));
            Trace("swatted, " + alive + " left");

            if (alive == 0)
            {
                Publish(model.FleeSignal);
            }

            return KickResult.Hurt;
        }

        public override void Update(float elapsed, UserControlledSprite player)
        {
            if (elapsed <= 0.0f || alive == 0)
            {
                return;
            }

            time += elapsed;
            Rectangle him = player.CollisionRectangle;

            if (leaving)
            {
                //--- Up and away, the way it was last going, until it is out of the picture.
                gone += elapsed;
                centre += new Vector2(Math.Sign(centre.X - him.Center.X + 0.5f) * 160.0f, -120.0f) * elapsed;

                if (gone >= LeaveSeconds)
                {
                    alive = 0;
                }

                return;
            }

            bool inside = following || (him.Center.X >= model.MinX && him.Center.X <= model.MaxX);

            if (inside && !following && model.FollowSeconds > 0.0f)
            {
                following = true;
                followLeft = model.FollowSeconds;
            }

            if (following)
            {
                followLeft -= elapsed;

                if (followLeft <= 0.0f)
                {
                    leaving = true;
                    Trace("leaves him at " + him.Center.X);
                    Publish(model.HideSignal);
                    return;
                }
            }

            Vector2 want = inside ? new Vector2(him.Center.X, him.Top + 10.0f) : home;

            if (inside != onHim)
            {
                onHim = inside;
                bite = FlinchEvery * 0.6f;
                Trace(inside ? "finds him at " + him.Center.X : "goes back to its stretch");
                Publish(inside ? model.WakeSignal : model.HideSignal);
            }

            centre += (want - centre) * Math.Min(1.0f, elapsed * (inside ? 3.5f : 1.2f));

            if (inside)
            {
                bite -= elapsed;
                if (bite <= 0.0f && !model.Harmless)
                {
                    bite = FlinchEvery;
                    Trace("bites him");
                    level.FlinchPlayer();
                }
            }
        }

        public override void Draw(SpriteBatch batch)
        {
            if (sheet != null)
            {
                DrawBees(batch);
                return;
            }

            Texture2D flat = CommonTextures.EmptyTexture4Line;

            for (int i = 0; i < alive; i++)
            {
                float a = phase[i] + (time * (2.0f + (i % 5)));
                float r = radius[i] * (0.8f + (0.2f * (float)Math.Sin((time * 3.0f) + i)));
                Vector2 at = centre + new Vector2((float)Math.Cos(a) * r, (float)Math.Sin(a * 1.3f) * r * 0.6f);
                batch.Draw(flat, new Rectangle((int)at.X, (int)at.Y, 3, 2), null, new Color(20, 17, 14), 0.0f, Vector2.Zero, SpriteEffects.None, Depths.Link(0.01f - (Serial % 16 * 0.00001f), i));
            }
        }

        /// <summary>Each bee on its own loop round the cloud's middle, wings beating, facing the way it is going.</summary>
        private void DrawBees(SpriteBatch batch)
        {
            int w = sheet.Width / frames;

            for (int i = 0; i < alive; i++)
            {
                float speed = 1.6f + (i % 4) * 0.35f;
                float a = phase[i] + (time * speed);
                float r = 18.0f + radius[i];
                Vector2 at = centre + new Vector2((float)Math.Cos(a) * r, (float)Math.Sin(a * 1.3f) * r * 0.55f);
                bool left = Math.Sin(a) > 0.0;
                int frame = (int)((time * 18.0f) + i) % frames;
                Rectangle part = new Rectangle(frame * w, 0, w, sheet.Height);
                batch.Draw(sheet, at, part, Color.White, 0.0f, new Vector2(w / 2.0f, sheet.Height / 2.0f), BeeScale * Scale, left ? SpriteEffects.FlipHorizontally : SpriteEffects.None, Depths.Link(0.01f - (Serial % 16 * 0.00001f), i));
            }
        }
    }
}
