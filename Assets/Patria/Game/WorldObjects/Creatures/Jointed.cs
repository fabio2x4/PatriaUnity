using System;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Models;

namespace PMGuanabo2x4.Creatures
{
    /// <summary>A walking beast with jointed legs drawn from a cut-out rig (tools/ballpen/beasts.py), coming round head first by its Turning.</summary>
    /// <remarks>
    /// Its parts are drawn Density times the size seen. Moving, its legs swing by the gait; standing, its feet stay planted where they rest and
    /// the joints give to whatever its body does over them, so a lunge, a tug or a brace is made on its feet.
    /// </remarks>
    public abstract class Jointed : Walker
    {
        /// <summary>One frame of its body: tipped by Pitch, lowered by Drop and put forward by Shift (px seen), and how far its feet are Planted.</summary>
        protected struct Stance
        {
            public float Pitch, Drop, Shift, Planted;
        }

        /// <summary>One leg this frame: its parts, where it hangs, and the angles its gait asks for.</summary>
        protected struct Leg
        {
            public Texture2D Upper, Lower;
            public string UpperPart, LowerPart, At;
            /// <summary>Which side of its middle it stands off as it comes round, px seen.</summary>
            public float Side;
            /// <summary>The upper part's angle from the body and the fold at its joint, by the gait.</summary>
            public float Angle, Fold;
            /// <summary>Where its foot is set down from where it rests, px seen: a paw's scrape or a hop.</summary>
            public Vector2 Step;
        }

        private protected readonly RigFile rig;
        private protected readonly Turning turn;
        private readonly float density;
        private Stance now;

        private protected Jointed(Level level, CreatureModel model, string prefix, int facing, float turnSeconds)
            : base(level, model)
        {
            rig = new RigFile(prefix);
            density = Math.Max(1.0f, rig.Number("Density", 1.0f));
            turn = new Turning(facing, turnSeconds, 0.45f, (int)model.Position.X);
        }

        /// <summary>What one of its parts' pixels is in the world.</summary>
        protected float S { get { return Scale / density; } }

        /// <summary>The angle each kind of leg rests at, and the fold at its joint: the hind ones stand bent at the hock.</summary>
        private static (float Angle, float Fold) Rest(string part) { return part == "Hindleg" ? (0.3f, -0.35f) : (0.0f, 0.0f); }

        /// <summary>Half its body's length either side of the pivot, in its pixels: what u counts from its middle.</summary>
        private float Half(Texture2D body) { return Math.Max(rig["Body", "Origin"].X, body.Width - rig["Body", "Origin"].X); }

        private float half = 1.0f;

        /// <summary>Takes the frame's stance; everything drawn after is placed on it.</summary>
        protected void Stand(Texture2D body, Stance stance)
        {
            half = Half(body);
            now = stance;
        }

        protected float UOf(string point) { return (rig["Body", point].X - rig["Body", "Origin"].X) / half; }

        /// <summary>A vector in the world's size as seen at u along the body: shortened along the way it faces as it turns.</summary>
        protected Vector2 Seen(Vector2 v, float u) { return new Vector2(v.X * turn.East(u), v.Y); }

        /// <summary>A point of its body facing east, in px seen from the ground under its middle.</summary>
        private Vector2 Place(string point)
        {
            return (Turn(rig["Body", point] - rig["Body", "Origin"], now.Pitch) * S) + new Vector2(now.Shift, now.Drop);
        }

        /// <summary>The same, bent round by its turn.</summary>
        protected Vector2 OnBody(string point)
        {
            Vector2 v = Place(point);
            return new Vector2(turn.Along(v.X / S, half) * S, v.Y);
        }

        /// <summary>A point of a part whose pivot is at a place already seen, at an angle.</summary>
        protected Vector2 OnPart(string part, string point, Vector2 at, float angle, float u)
        {
            return at + Seen(Turn(rig.From(part, point) * S, angle), u);
        }

        /// <summary>A part at a place already seen: what lies along its way is shortened as it turns. hangs: it hangs down rather than lying along it.</summary>
        protected void DrawPart(SpriteBatch batch, Texture2D texture, Vector2 local, Vector2 origin, float angle, float layer, Color ink, float u, bool hangs = false)
        {
            float e = turn.East(u);
            float ac = Math.Abs(e);
            float sa = (float)Math.Sin(angle), ca = (float)Math.Cos(angle);
            Vector2 scale = new Vector2(S);
            if (ac < 0.999f)
            {
                if (hangs)
                {
                    angle = (float)Math.Atan2(sa * ac, ca);
                    scale.Y *= (float)Math.Sqrt((sa * sa * ac * ac) + (ca * ca));
                }
                else
                {
                    angle = (float)Math.Atan2(sa, ca * ac);
                    scale.X *= (float)Math.Sqrt((ca * ca * ac * ac) + (sa * sa));
                }
            }
            if (e >= 0.0f)
            {
                batch.Draw(texture, Root + local, null, ink, angle, origin, scale, SpriteEffects.None, layer);
            }
            else
            {
                batch.Draw(texture, Root + local, null, ink, -angle, new Vector2(texture.Width - origin.X, origin.Y), scale, SpriteEffects.FlipHorizontally, layer);
            }
        }

        protected void DrawBody(SpriteBatch batch, Texture2D body, Color ink, float layer)
        {
            TurnedPicture.Draw(batch, body, new Rectangle(0, 0, body.Width, body.Height), rig["Body", "Origin"], 1, turn, Root + new Vector2(now.Shift * turn.East(0.0f), now.Drop), S,
                               now.Pitch, ink, layer, 0.0000004f);
        }

        protected void DrawLeg(SpriteBatch batch, Leg leg, float layer, Color ink)
        {
            float u = UOf(leg.At);
            Vector2 thigh = rig.From(leg.UpperPart, "KneeAt") * S, shank = rig.From(leg.LowerPart, "FootAt") * S;
            float upper = leg.Angle + now.Pitch, lower = upper + leg.Fold;

            if (now.Planted > 0.001f)
            {
                //--- The foot where it rests, its sole on the ground; the two bones reach it from wherever the hip is.
                (float restAngle, float restFold) = Rest(leg.UpperPart);
                Vector2 hip = Place(leg.At);
                Vector2 foot = (rig["Body", leg.At] - rig["Body", "Origin"]) * S;
                foot += Turn(thigh, restAngle) + Turn(shank, restAngle + restFold);
                foot.Y = -((leg.Lower.Height - Margin) * S) + (rig[leg.LowerPart, "FootAt"].Y * S);
                foot += leg.Step;

                Vector2 to = foot - hip;
                float a = thigh.Length(), b = shank.Length();
                float d = MathHelper.Clamp(to.Length(), Math.Abs(a - b) + 0.5f, a + b - 0.05f);
                float bend = (float)Math.Acos(MathHelper.Clamp(((a * a) + (d * d) - (b * b)) / (2.0f * a * d), -1.0f, 1.0f));
                float way = (float)Math.Atan2(to.Y, to.X) + (leg.UpperPart == "Hindleg" ? bend : -bend);
                Vector2 knee = new Vector2((float)Math.Cos(way), (float)Math.Sin(way)) * a;
                Vector2 rest = to - knee;
                float up = way - (float)Math.Atan2(thigh.Y, thigh.X);
                float low = (float)Math.Atan2(rest.Y, rest.X) - (float)Math.Atan2(shank.Y, shank.X);
                upper = MathHelper.Lerp(upper, MathHelper.WrapAngle(up), now.Planted);
                lower = MathHelper.Lerp(lower, MathHelper.WrapAngle(low), now.Planted);
            }

            Vector2 top = OnBody(leg.At);
            top.X -= leg.Side * Scale * turn.Toward(u);
            Vector2 joint = top + Seen(Turn(thigh, upper), u);
            //--- The lower part under the upper's end, which goes over the joint.
            DrawPart(batch, leg.Lower, joint, rig[leg.LowerPart, "Origin"], lower, layer + 0.0000002f, ink, u, true);
            DrawPart(batch, leg.Upper, top, rig[leg.UpperPart, "Origin"], upper, layer, ink, u, true);
        }

        /// <summary>The clear paper round each part's drawing, in its pixels, under a sole.</summary>
        private const float Margin = 24.0f;

        protected void DrawBlot(SpriteBatch batch, float width, float height, float layer)
        {
            Texture2D blot = Game2x4.DropShadow;
            if (blot == null)
            {
                return;
            }

            float ac = Math.Max(0.35f, Math.Abs(turn.East(0.0f)));
            batch.Draw(blot, Root + new Vector2(now.Shift * turn.East(0.0f) * 0.5f, 2.0f), null, Color.Black * 0.35f, 0.0f, new Vector2(blot.Width * 0.5f, blot.Height * 0.5f),
                       new Vector2(width * Scale * ac / blot.Width, height * Scale / blot.Height), SpriteEffects.None, layer);
        }
    }
}
