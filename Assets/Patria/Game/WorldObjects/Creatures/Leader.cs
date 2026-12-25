using System;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Models;
using PMGuanabo2x4.Services.Sheets;
using PMGuanabo2x4.Sprites;

namespace PMGuanabo2x4.Creatures
{
    /// <summary>A leader on the plane from his own sheet (Gómez in the cave, at his house, the boat, Tavera's, Dos Ríos): standing and turning to Martí, or asleep on his Bed until WakesOn.</summary>
    public sealed class Leader : Creature
    {
        /// <summary>One breath, and how far it lifts a sleeper.</summary>
        private const float BreathSeconds = 4.6f, BreathLift = 0.022f;

        /// <summary>Each LieDown frame played back as he gets up.</summary>
        private const float RiseFrameSeconds = 0.16f;

        /// <summary>How near Martí comes before a standing leader turns to him, and how far past him he must go before he turns again.</summary>
        private const float FaceReach = 520.0f, FaceSlack = 40.0f;

        private const int LieFrames = 7;

        private readonly SheetFigure figure;
        private readonly Texture2D bed;
        private readonly float tilt;
        private bool facingLeft;
        private float breath;
        private float rising = -1.0f;
        private bool up;

        public Leader(Level level, CreatureModel model)
            : base(level, model)
        {
            figure = new SheetFigure(SheetPages.Load(level.Content, model.TextureName ?? "SS004GOMEZ"));
            facingLeft = model.FlipX;
            tilt = MathHelper.ToRadians(model.Tilt) * (facingLeft ? 1.0f : -1.0f);
            breath = (float)(new Random(Services.StableHash.Of(Id)).NextDouble() * BreathSeconds);
            bed = string.IsNullOrWhiteSpace(model.Bed) ? null : Load(model.Bed);
            up = model.Pose != "Asleep";

            if (!string.IsNullOrWhiteSpace(model.EmbracesOn))
            {
                level.Events.Subscribe(model.EmbracesOn, () => { embracing = 0.0f; Trace("embraces him"); });
            }

            if (up)
            {
                return;
            }

            figure.Hold(SpriteState.LieDown, LieFrames - 1);

            if (!string.IsNullOrWhiteSpace(model.WakesOn))
            {
                if (level.Events.HasFired(model.WakesOn))
                {
                    up = true;
                    figure.Release();
                }
                else
                {
                    level.Events.Subscribe(model.WakesOn, () => { if (!up && rising < 0.0f) { rising = 0.0f; Trace("wakes and gets up"); } });
                }
            }
        }

        public override bool Present { get { return true; } }

        public override Rectangle Body { get { return Rectangle.Empty; } }

        public override Rectangle Bounds
        {
            get { return new Rectangle((int)Root.X - 260, (int)Root.Y - 300, 520, 340); }
        }

        public override KickResult Kicked(int fromSide) { return KickResult.Missed; }

        /// <summary>Seconds into an embrace, or below zero.</summary>
        private float embracing = -1.0f;

        public override void Update(float elapsed, UserControlledSprite player)
        {
            breath += elapsed;

            if (embracing >= 0.0f && up)
            {
                embracing += elapsed;
                if (player != null)
                {
                    facingLeft = player.CollisionRectangle.Center.X < Root.X;
                }

                if (embracing >= model.EmbraceSeconds || !figure.Has(SpriteState.Embrace))
                {
                    embracing = -1.0f;
                    figure.Release();
                }
                else
                {
                    figure.Hold(SpriteState.Embrace, Embraces.Frame(embracing, model.EmbraceSeconds, figure.Length(SpriteState.Embrace)));
                }

                figure.Update(elapsed, false);
                return;
            }

            if (rising >= 0.0f)
            {
                //--- LieDown run backwards is the getting up; the stand takes over from its first frame.
                rising += elapsed;
                int frame = LieFrames - 1 - (int)(rising / RiseFrameSeconds);

                if (frame < 0)
                {
                    rising = -1.0f;
                    up = true;
                    figure.Release();
                }
                else
                {
                    figure.Hold(SpriteState.LieDown, frame);
                }
            }
            else if (up && player != null)
            {
                float his = player.CollisionRectangle.Center.X;

                if (Math.Abs(his - Root.X) < FaceReach && Math.Abs(his - Root.X) > FaceSlack)
                {
                    facingLeft = his < Root.X;
                }
            }

            figure.Update(elapsed, false);
        }

        public override void Draw(SpriteBatch batch)
        {
            //--- In front of the scenery he stands against (stills draw at 0.132-0.14, over the creatures' band), behind the player at 0.
            float layer = 0.125f + (model.Back * 0.000016f);
            //--- Lying, the plane slants and shortens him; getting up, the slant comes off with the frames.
            float lying = up ? 0.0f : rising < 0.0f ? 1.0f : MathHelper.Clamp(1.0f - (rising / (RiseFrameSeconds * LieFrames)), 0.0f, 1.0f);
            float breathing = up ? 0.0f : BreathLift * (0.5f + (0.5f * (float)Math.Sin(breath * MathHelper.TwoPi / BreathSeconds)));
            float squash = MathHelper.Lerp(1.0f, model.Squash, lying);
            Vector2 scale = new Vector2(Scale, Scale * squash * (1.0f + breathing));

            //--- His bed is his own picture under him: a still would draw in front of every creature and bury him.
            if (bed != null)
            {
                batch.Draw(bed, Root + new Vector2(0.0f, model.BedSink), null, Color.White, tilt, new Vector2(bed.Width / 2.0f, bed.Height), 1.0f,
                    model.FlipX ? SpriteEffects.FlipHorizontally : SpriteEffects.None, layer + 0.00001f);
            }

            figure.Draw(batch, Root, scale, facingLeft, Inks.Leader, layer, tilt * lying);
        }
    }
}
