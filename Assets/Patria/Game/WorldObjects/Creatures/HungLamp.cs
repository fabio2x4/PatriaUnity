using System;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Models;
using PMGuanabo2x4.Sprites;

namespace PMGuanabo2x4.Creatures
{
    /// <summary>A lamp hung from the roof on a chain (the ingenio's halls, tools/ballpen/ingenio.py's hall_lamp): it swings a little about the beam
    /// it hangs from, its light with it, and swings wide when a stone or his head knocks it. Position is its ring at rest, HangsFrom the beam's y.</summary>
    public sealed class HungLamp : Creature
    {
        private readonly Texture2D lamp, globe, link;
        private readonly Vector2 beam;
        private readonly float length, phase;

        //--- The chain's turn off straight down, and the lamp's own on the chain's end, which lags it.
        private Spring chain = new Spring(0.0f), tip = new Spring(0.0f);
        private float time, wasX = float.NaN, touched;
        private bool gone;

        /// <summary>In the lamp's picture: the ring the chain takes it by and the globe's middle (ingenio.HALL_LAMP_RING, HALL_LAMP_BULB).</summary>
        private static readonly Vector2 Ring = new Vector2(68, 14), Bulb = new Vector2(68, 80);

        private const float ChainDamping = 0.05f, TipHz = 1.1f, TipDamping = 0.12f, Draught = 0.011f, Farthest = 0.3f, Depth = 0.1467f;

        private static readonly Color Flame = new Color(255, 214, 140);

        public HungLamp(Level level, CreatureModel model)
            : base(level, model)
        {
            lamp = Load(model.TextureName);
            globe = Load("BP1909HALLGLOBE");
            link = Load("BP1910HALLLINK");
            beam = new Vector2(model.Position.X, model.HangsFrom);
            length = Math.Max(60.0f, model.Position.Y - model.HangsFrom);
            phase = model.Position.X * 0.013f;
        }

        public override bool Present { get { return !gone; } }

        private Vector2 End { get { return beam + (Turn(Vector2.UnitY, chain.Value) * length); } }

        private float Lean { get { return chain.Value + tip.Value; } }

        private Vector2 Light { get { return End + Turn((Bulb - Ring) * Scale, Lean); } }

        public override Rectangle Body
        {
            get
            {
                Vector2 at = Light;
                return new Rectangle((int)(at.X - (56 * Scale)), (int)(at.Y - (36 * Scale)), (int)(112 * Scale), (int)(66 * Scale));
            }
        }

        public override Rectangle Bounds
        {
            get
            {
                int wide = (int)(length * Farthest) + (int)model.Glow + 80;
                return new Rectangle((int)beam.X - wide, (int)beam.Y, wide * 2, (int)(length + model.Glow + 120));
            }
        }

        public override bool Reached(Rectangle reach) { return false; }

        public override KickResult Kicked(int fromSide) { return KickResult.Missed; }

        /// <summary>A stone rings off it and sets it swinging.</summary>
        public override bool Struck(Vector2 at)
        {
            Knock(at.X < Light.X ? 260.0f : -260.0f, "is struck by a stone");
            Game2x4.PlayCue("HT004SWRD");
            return true;
        }

        /// <summary>Pushed that many pixels a second, positive east.</summary>
        private void Knock(float push, string how)
        {
            chain.Speed -= push / length;
            tip.Speed -= push / 90.0f;
            Trace(how + " and swings");
        }

        public override void Update(float elapsed, UserControlledSprite player)
        {
            //--- Hung in a hall, it is there on the hall's side of the way in and nowhere else.
            level.SideCut(null, model.Inside, out gone, out _);

            if (elapsed <= 0.0f)
            {
                return;
            }

            time += elapsed;
            touched = Math.Max(0.0f, touched - elapsed);
            Rectangle him = player.CollisionRectangle;
            float moved = float.IsNaN(wasX) ? 0.0f : (him.Center.X - wasX) / elapsed;
            wasX = him.Center.X;

            if (touched <= 0.0f && him.Intersects(Body))
            {
                touched = 0.6f;
                Knock(Math.Abs(moved) > 40.0f ? MathHelper.Clamp(moved, -260.0f, 260.0f) : him.Center.X < Light.X ? 70.0f : -70.0f, "is brushed by him");
            }

            //--- The draught through the halls leans it one way and the other; the chain swings at the beat a chain that long has.
            float draught = Draught * (((float)Math.Sin((time * 0.71f) + phase) * 0.7f) + ((float)Math.Sin((time * 1.63f) + (phase * 2.3f)) * 0.3f));
            float hz = (float)Math.Sqrt(980.0f / length) / MathHelper.TwoPi;
            float before = chain.Speed;
            chain.Step(draught, hz, ChainDamping, elapsed);
            chain.Value = MathHelper.Clamp(chain.Value, -Farthest, Farthest);
            tip.Speed -= (chain.Speed - before) * 0.8f;
            tip.Step(0.0f, TipHz, TipDamping, elapsed);
        }

        public override void Draw(SpriteBatch batch)
        {
            Vector2 end = End, middle = new Vector2(link.Width / 2.0f, 0.0f);

            //--- Laid from the lamp up, so the cut link is the one lost in the roof.
            for (float at = length; at > 0.0f; at -= link.Height)
            {
                batch.Draw(link, beam + (Turn(Vector2.UnitY, chain.Value) * (at - link.Height + 4.0f)), null, Ink, chain.Value, middle, 1.0f, SpriteEffects.None, Depth + 0.00002f);
            }

            float flame = 0.93f + (0.04f * (float)Math.Sin((time * 7.0f) + phase)) + (0.03f * (float)Math.Sin((time * 17.0f) + (phase * 3.0f)));
            Vector2 light = Light;
            batch.Draw(globe, light, null, Color.Lerp(Flame, Color.White, flame - 0.6f), Lean, new Vector2(globe.Width, globe.Height) * 0.5f, Scale, SpriteEffects.None, Depth + 0.00001f);
            batch.Draw(lamp, end, null, Color.White, Lean, Ring, Scale, SpriteEffects.None, Depth);
            level.AddGlow(light, model.Glow, model.GlowStrength * flame);
        }
    }
}
