using System;
using System.Collections.Generic;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Models;
using PMGuanabo2x4.Services.Combat;
using PMGuanabo2x4.Sprites;
using PMGuanabo2x4.WorldObjects;

namespace PMGuanabo2x4.Creatures
{
    /// <summary>
    /// The majá, a Cuban boa, lying along the path. Come near and it rears and turns to him; left in peace
    /// a while after, it lies down and creeps off to its hole (BurrowX). Inside its reach it winds up and
    /// strikes; a bite coils it round him until he struggles free, and after a strike its head lies a moment
    /// on the ground, the only time a kick hurts it. Past it four ways: wait for it to go, a stone knocked
    /// down near it (it goes to cover), two kicks on the stuck head (it flees), or a strike baited short and
    /// a run past while it recovers. A body of lengths following the head's trail, posed in code.
    /// </summary>
    public sealed class Boa : Walker, IHolds
    {
        private enum Mind { Rest, Creep, Rear, WindUp, Strike, Coil, Stuck, Recoil, Flee, Sink, Gone }

        private const int Lengths = 20;
        private const float Spacing = 17.0f;
        private const float Radius = 13.0f;

        private const float CreepSpeed = 22.0f;
        private const float FleeSpeed = 110.0f;
        private const float SinkSpeed = 60.0f;

        /// <summary>He disturbs it inside Notice of any part of it, or HeadNotice of its head.</summary>
        private const float Notice = 190.0f;
        private const float HeadNotice = 260.0f;

        /// <summary>How far off he must stay, and for how long, before it lies down and creeps on.</summary>
        private const float CalmSeconds = 3.0f;

        /// <summary>The lunge: how far the head goes, and how near he must be for it to try.</summary>
        private const float StrikeReach = 150.0f;
        private const float StrikeFrom = 250.0f;

        private const float WindUpSeconds = 0.45f;
        private const float StrikeSeconds = 0.12f;
        private const float StuckSeconds = 0.7f;
        private const float RecoilSeconds = 0.35f;
        private const float Cooldown = 0.6f;

        private const float RearHeight = 72.0f;

        /// <summary>The coils: seconds of grip, what a fresh press takes off it, and a squeeze every so often.</summary>
        private const float CoilSeconds = 2.4f;
        private const float StruggleBite = 0.28f;
        private const float SqueezeSeconds = 1.1f;
        private const int CoilLengths = 10;

        /// <summary>After letting him go, a longer breath before it strikes again: his chance to get past.</summary>
        private const float SpentSeconds = 1.8f;

        /// <summary>Lengths of neck that rise with the head.</summary>
        private const int Neck = 7;

        /// <summary>A stone knocked down this near its head sends it to cover.</summary>
        private const float HearRange = 360.0f;

        private static readonly Vector2 HeadOrigin = new Vector2(4, 18);
        private static readonly Vector2 HeadOpenOrigin = new Vector2(4, 28);
        private static readonly Vector2 LengthOrigin = new Vector2(18, 15);
        private static readonly Vector2 TailOrigin = new Vector2(40, 15);
        private static readonly Vector2 HoleOrigin = new Vector2(20, 3);

        private readonly Texture2D head, headOpen, lengthA, lengthB, tail, hole;

        /// <summary>Where the head has been, newest first: the body lies along it.</summary>
        private readonly List<Vector2> trail = new List<Vector2>();
        private readonly Vector2[] at = new Vector2[Lengths];
        private readonly float[] near = new float[Lengths];
        private readonly List<Vector2> path = new List<Vector2>();

        private Mind mind = Mind.Rest;
        private float clock;
        private float time;
        private float calm;
        private float cooldown;
        private float rear;
        private float ext;
        private float flinch;
        private int facing;
        private int hurts;
        private bool bit;
        private bool woke;
        private bool kickOnHead;
        private bool spent;
        private float grip;
        private float squeeze;
        private Rectangle held;
        private float holeY = float.NaN;

        public Boa(Level level, CreatureModel model)
            : base(level, model)
        {
            head = Load("BP009BOAHEAD");
            headOpen = Load("BP010BOAHEADOPEN");
            lengthA = Load("BP011BOASEGMENT");
            lengthB = Load("BP012BOASEGMENTB");
            tail = Load("BP013BOATAIL");
            hole = Load("PR044CRABHOLE");

            //--- Laid out straight back from the head, away from its hole, on the ground there.
            int back = model.BurrowX >= Root.X ? -1 : 1;
            facing = -back;
            float length = (Lengths * Spacing) + 20.0f;

            for (float d = 0.0f; d <= length; d += 4.0f)
            {
                float x = Root.X + (back * d);
                trail.Add(new Vector2(x, GroundAt(x, Root.Y) - Radius));
            }

            Root = trail[0];
            Lay();
        }

        public override bool Present { get { return mind != Mind.Gone; } }

        /// <summary>Lying along the ground: its body's thickness. Its head goes up whatever a rearing length reaches (GroundAt).</summary>
        protected override float Height { get { return Radius * 2.0f; } }

        private Rectangle HeadBox
        {
            get { return new Rectangle(facing > 0 ? (int)at[0].X - 4 : (int)at[0].X - 56, (int)at[0].Y - 20, 60, 40); }
        }

        public override Rectangle Body { get { return HeadBox; } }

        public override Rectangle Bounds
        {
            get
            {
                float l = float.MaxValue, r = float.MinValue, t = float.MaxValue;
                for (int i = 0; i < Lengths; i++)
                {
                    l = Math.Min(l, at[i].X);
                    r = Math.Max(r, at[i].X);
                    t = Math.Min(t, at[i].Y);
                }

                return new Rectangle((int)l - 60, (int)t - 60, (int)(r - l) + 120, (int)(Root.Y - t) + 120);
            }
        }

        /// <summary>The head, or any length of it.</summary>
        public override bool Reached(Rectangle reach)
        {
            kickOnHead = HeadBox.Intersects(reach);

            if (kickOnHead)
            {
                return true;
            }

            for (int i = 1; i < Lengths; i++)
            {
                if (new Rectangle((int)at[i].X - 12, (int)at[i].Y - 14, 24, 28).Intersects(reach))
                {
                    return true;
                }
            }

            return false;
        }

        /// <summary>Its head on the ground after a strike is hurt by a kick; anything else only angers it.</summary>
        public override KickResult Kicked(int fromSide)
        {
            if (mind == Mind.Stuck && kickOnHead)
            {
                hurts++;
                flinch = 0.25f;
                Publish(model.HurtSignal);
                Trace("is kicked on the head, " + hurts + " of " + Math.Max(1, model.Hits));

                if (hurts >= Math.Max(1, model.Hits))
                {
                    Flee("gives up");
                }
                else
                {
                    Go(Mind.Recoil);
                }

                return KickResult.Hurt;
            }

            if (mind == Mind.Rest || mind == Mind.Creep || mind == Mind.Rear)
            {
                Rear();
                cooldown = 0.0f;
            }

            return KickResult.Missed;
        }

        /// <summary>A stone knocked down near its head: it goes to cover.</summary>
        public override void Hear(Vector2 knock)
        {
            if (mind != Mind.Flee && mind != Mind.Sink && mind != Mind.Gone && Math.Abs(knock.X - trail[0].X) < HearRange)
            {
                Flee("feels the knock at " + (int)knock.X);
            }
        }

        public override bool Struck(Vector2 stone)
        {
            Hear(stone);
            return true;
        }

        private void Go(Mind next)
        {
            mind = next;
            clock = 0.0f;
        }

        private void Rear()
        {
            if (!woke)
            {
                woke = true;
                Publish(model.WakeSignal);
            }

            Game2x4.PlayCue("Hiss");
            calm = 0.0f;
            Trace("rears at " + (int)trail[0].X);
            Go(Mind.Rear);
        }

        private void Flee(string why)
        {
            Trace(why + " and goes to its hole at " + (int)model.BurrowX);
            Publish(model.FleeSignal);
            Go(Mind.Flee);
        }

        public override void Update(float elapsed, UserControlledSprite player)
        {
            if (elapsed <= 0.0f || mind == Mind.Gone)
            {
                return;
            }

            time += elapsed;
            clock += elapsed;
            cooldown = Math.Max(0.0f, cooldown - elapsed);
            flinch = Math.Max(0.0f, flinch - elapsed);

            Rectangle him = player.CollisionRectangle;
            float near = Nearest(him);
            float toHead = Math.Abs(him.Center.X - trail[0].X) - (him.Width / 2.0f);
            bool sameLevel = Math.Abs(him.Bottom - (trail[0].Y + Radius)) < 220.0f;
            bool disturbs = sameLevel && !player.IsDead() && (near < Notice || toHead < HeadNotice);

            switch (mind)
            {
                case Mind.Rest:
                    if (disturbs)
                    {
                        Rear();
                    }

                    break;

                case Mind.Creep:
                    if (disturbs)
                    {
                        Rear();
                        break;
                    }

                    Crawl(CreepSpeed, elapsed);
                    break;

                case Mind.Rear:
                    facing = him.Center.X >= trail[0].X ? 1 : -1;
                    calm = disturbs ? 0.0f : calm + elapsed;

                    if (calm >= CalmSeconds)
                    {
                        Trace("lies down and creeps on");
                        Go(Mind.Creep);
                    }
                    else if (cooldown <= 0.0f && sameLevel && toHead < StrikeFrom && !player.IsDead())
                    {
                        Game2x4.PlayCue("Hiss");
                        Go(Mind.WindUp);
                    }

                    break;

                case Mind.WindUp:
                    if (clock >= WindUpSeconds)
                    {
                        bit = false;
                        Trace("strikes toward " + (int)him.Center.X);
                        Go(Mind.Strike);
                    }

                    break;

                case Mind.Strike:
                    if (!bit && Jaws.Intersects(him) && !player.IsInvulnerable && !player.IsDead() && player.HeldBy == null)
                    {
                        bit = true;
                        Trace("bites him at " + (int)him.Center.X + " and coils round him");
                        player.TakeHit(new DamageInfo { Amount = model.Damage, Direction = new Vector2(facing, 0.0f), HitStopFrames = 3 });
                        player.CaughtIn(this);
                        held = player.CollisionRectangle;
                        grip = CoilSeconds;
                        squeeze = SqueezeSeconds;
                        Go(Mind.Coil);
                        break;
                    }

                    if (clock >= StrikeSeconds)
                    {
                        Go(Mind.Stuck);
                    }

                    break;

                case Mind.Stuck:
                    if (clock >= StuckSeconds)
                    {
                        Go(Mind.Recoil);
                    }

                    break;

                case Mind.Coil:
                    //--- Let go if the hold was taken off him another way, by a death or a respawn.
                    if (player.HeldBy != this)
                    {
                        Release();
                    }

                    break;

                case Mind.Recoil:
                    if (clock >= RecoilSeconds)
                    {
                        cooldown = spent ? SpentSeconds : Cooldown;
                        spent = false;
                        Go(Mind.Rear);
                    }

                    break;

                case Mind.Flee:
                    Crawl(FleeSpeed, elapsed);
                    break;

                case Mind.Sink:
                    Advance(trail[0] + new Vector2(0.0f, SinkSpeed * elapsed));

                    //--- Gone once its tail is under the ground at the hole.
                    Lay();
                    if (at[Lengths - 1].Y > HoleY + 30.0f)
                    {
                        Trace("is gone into its hole");
                        Publish(model.HideSignal);
                        Go(Mind.Gone);
                    }

                    break;
            }

            Pose(elapsed);
            Lay();
            Root = trail[0];
        }

        /// <summary>One frame of the coils round him: pinned where it bit him, squeezed now and then, his presses loosening it.</summary>
        public void Hold(UserControlledSprite player, float elapsed, bool struggled)
        {
            grip -= elapsed + (struggled ? StruggleBite : 0.0f);
            squeeze -= elapsed;

            Rectangle body = player.CollisionRectangle;
            player.Position = new Vector2(held.Center.X - (body.Width * 0.5f) - (body.X - player.Position.X), player.Position.Y);

            if (squeeze <= 0.0f && !player.IsDead())
            {
                squeeze = SqueezeSeconds;
                Trace("squeezes");
                player.TakeHit(new DamageInfo { Amount = Math.Max(1, model.Damage / 2), Direction = new Vector2(facing, 0.0f), HitStopFrames = 2 });
            }

            if (grip <= 0.0f || player.IsDead())
            {
                player.BreakFree();
                Release();
            }
        }

        private void Release()
        {
            if (mind != Mind.Coil)
            {
                return;
            }

            Trace("lets him go at " + (int)held.Center.X);
            spent = true;
            Go(Mind.Recoil);
        }

        /// <summary>The head along the ground toward its hole, the body after it; at the hole it goes down.</summary>
        private void Crawl(float speed, float elapsed)
        {
            Vector2 lead = trail[0];
            float gap = model.BurrowX - lead.X;

            if (Math.Abs(gap) < 2.0f)
            {
                Trace("reaches its hole");
                Go(Mind.Sink);
                return;
            }

            float x = lead.X + (Math.Sign(gap) * Math.Min(Math.Abs(gap), speed * elapsed));
            Vector2 next = new Vector2(x, GroundAt(x, lead.Y + Radius) - Radius);

            Advance(next);

            facing = Math.Sign(gap);
        }

        /// <summary>The head to a new place: the newest point slides until it is a little way on, then a point is laid behind it.</summary>
        private void Advance(Vector2 next)
        {
            if (trail.Count > 1 && Vector2.Distance(trail[1], trail[0]) < 2.0f)
            {
                trail[0] = next;
            }
            else
            {
                trail.Insert(0, next);
                Trim();
            }
        }

        private void Trim()
        {
            float total = 0.0f;

            for (int i = 1; i < trail.Count; i++)
            {
                total += Vector2.Distance(trail[i - 1], trail[i]);

                if (total > (Lengths * Spacing) + 40.0f)
                {
                    trail.RemoveRange(i + 1, trail.Count - i - 1);
                    return;
                }
            }
        }

        //--- The pose each part eases toward, by what the mind is doing.
        private void Pose(float elapsed)
        {
            float wantRear = 0.0f, wantExt = 0.0f, rate = 8.0f;

            switch (mind)
            {
                case Mind.Rear: wantRear = 1.0f; break;
                case Mind.WindUp: wantRear = 1.1f; wantExt = -0.25f; rate = 10.0f; break;
                case Mind.Strike: wantRear = 0.45f; wantExt = 1.0f; rate = 40.0f; break;
                case Mind.Stuck: wantRear = 0.0f; wantExt = 1.0f; rate = 14.0f; break;
                case Mind.Recoil: wantRear = 1.0f; wantExt = 0.0f; rate = 9.0f; break;
                case Mind.Coil: wantRear = 0.0f; wantExt = 0.0f; rate = 6.0f; break;
            }

            rear = Ease(rear, wantRear, rate, elapsed);
            ext = Ease(ext, wantExt, rate, elapsed);
        }

        /// <summary>Each length's place: along the trail, then the neck raised and thrown by the pose.</summary>
        private void Lay()
        {
            int k = 0;
            float walked = 0.0f;
            int coiled = mind == Mind.Coil ? CoilLengths : 0;

            for (int i = 0; i < coiled; i++)
            {
                //--- Rings round his middle, the head over his shoulder; the near half of each ring in front of him.
                float theta = (i * 0.55f) + (time * 0.4f);
                float pulse = squeeze < 0.2f ? 0.88f : 1.0f;
                at[i] = i == 0
                    ? new Vector2(held.Center.X - (facing * 6.0f), held.Top + 24.0f)
                    : new Vector2(held.Center.X + ((float)Math.Cos(theta) * 30.0f * pulse), held.Top + 40.0f + (i * 4.0f) + ((float)Math.Sin(theta) * 9.0f));
                near[i] = i > 0 && Math.Sin(theta) > 0.0 ? 1.0f : 0.0f;
            }

            //--- Coiled, the rest runs from the lowest ring down to where it lay; otherwise it lies along the trail.
            path.Clear();
            if (coiled > 0)
            {
                path.Add(at[coiled - 1]);
            }

            path.AddRange(trail);

            for (int i = coiled; i < Lengths; i++)
            {
                near[i] = 0.0f;
                float want = (i - coiled + (coiled > 0 ? 1 : 0)) * Spacing;

                while (k < path.Count - 2 && walked + Vector2.Distance(path[k], path[k + 1]) < want)
                {
                    walked += Vector2.Distance(path[k], path[k + 1]);
                    k++;
                }

                float span = Vector2.Distance(path[k], path[k + 1]);
                float t = span > 0.0f ? MathHelper.Clamp((want - walked) / span, 0.0f, 1.0f) : 0.0f;
                Vector2 p = Vector2.Lerp(path[k], path[k + 1], t);

                if (i < Neck && coiled == 0)
                {
                    float w = (float)Math.Pow((Neck - i) / (float)Neck, 1.5);
                    float bulge = (float)Math.Sin(Math.PI * i / Neck);
                    p += new Vector2((-facing * 30.0f * rear * bulge) + (facing * ext * StrikeReach * (float)Math.Pow((Neck - i) / (float)Neck, 1.2)), -RearHeight * rear * w);
                }

                at[i] = p;
            }

            if (flinch > 0.0f)
            {
                at[0] += new Vector2(-facing * 10.0f, -6.0f);
            }
        }

        /// <summary>What its open mouth closes on, at the head.</summary>
        private Rectangle Jaws
        {
            get { return new Rectangle(facing > 0 ? (int)at[0].X : (int)at[0].X - 56, (int)at[0].Y - 26, 56, 52); }
        }

        /// <summary>His nearest edge to any length of it, across.</summary>
        private float Nearest(Rectangle him)
        {
            float best = float.MaxValue;

            for (int i = 0; i < Lengths; i++)
            {
                float dx = at[i].X < him.Left ? him.Left - at[i].X : at[i].X > him.Right ? at[i].X - him.Right : 0.0f;
                best = Math.Min(best, dx);
            }

            return best;
        }

        private float GroundAt(float x, float y)
        {
            float g = GroundFrom(x, y - 60.0f);
            return g == float.MaxValue ? y : g;
        }

        private float HoleY
        {
            get
            {
                if (float.IsNaN(holeY))
                {
                    holeY = GroundAt(model.BurrowX, model.Position.Y);
                }

                return holeY;
            }
        }

        private float Taper(int i)
        {
            float t = i / (float)(Lengths - 1);
            return t < 0.35f ? 0.75f + (0.3f * (float)Math.Sin(t / 0.35f * MathHelper.PiOver2)) : 1.05f - (0.55f * (float)Math.Pow((t - 0.35f) / 0.65f, 1.3f));
        }

        public override void Draw(SpriteBatch batch)
        {
            float s = Scale;
            Color ink = Color.White;

            batch.Draw(hole, new Vector2(model.BurrowX, HoleY), null, ink, 0.0f, HoleOrigin, 1.4f * s, SpriteEffects.None, 0.131f);

            //--- Tail first, so each length toward the head lies over the one behind it.
            for (int i = Lengths - 1; i >= 1; i--)
            {
                Vector2 to = at[i - 1] - at[i];
                float angle = (float)Math.Atan2(to.Y, to.X);
                Texture2D picture = i == Lengths - 1 ? tail : i % 2 == 0 ? lengthA : lengthB;
                Vector2 origin = i == Lengths - 1 ? TailOrigin : LengthOrigin;
                Lie(batch, picture, at[i], origin, angle, Taper(i) * s, near[i] > 0.0f ? 0.015f + (i * 0.00001f) : 0.1452f + (i * 0.00001f), ink);
            }

            bool open = mind == Mind.WindUp || mind == Mind.Strike || (mind == Mind.Rear && Math.Sin(time * 3.0f) > 0.85);
            Texture2D face = open ? headOpen : head;
            Vector2 neck = at[0] - at[1];
            float look = rear > 0.3f || ext > 0.3f || mind == Mind.Coil ? (facing > 0 ? 0.0f : MathHelper.Pi) : (float)Math.Atan2(neck.Y, neck.X);
            Lie(batch, face, at[0], open ? HeadOpenOrigin : HeadOrigin, look, s, mind == Mind.Coil ? 0.014f : 0.1451f, ink);

            //--- The tongue, flicked now and then while it is not striking.
            if (!open && mind != Mind.Sink && (time % 1.6f) < 0.18f)
            {
                Vector2 dir = new Vector2((float)Math.Cos(look), (float)Math.Sin(look));
                Vector2 tip = at[0] + (dir * 58.0f * s) + new Vector2(0.0f, 4.0f);
                Tongue(batch, tip, tip + Turn(dir, 0.35f) * 9.0f);
                Tongue(batch, tip - (dir * 10.0f), tip);
                Tongue(batch, tip, tip + Turn(dir, -0.35f) * 9.0f);
            }
        }

        /// <summary>A part laid along a world angle; pointing left, the picture is flipped so its back stays up.</summary>
        private static void Lie(SpriteBatch batch, Texture2D texture, Vector2 at, Vector2 origin, float angle, float scale, float depth, Color ink)
        {
            if (Math.Cos(angle) >= 0.0)
            {
                batch.Draw(texture, at, null, ink, angle, origin, scale, SpriteEffects.None, depth);
            }
            else
            {
                batch.Draw(texture, at, null, ink, angle - MathHelper.Pi, new Vector2(texture.Width - origin.X, origin.Y), scale, SpriteEffects.FlipHorizontally, depth);
            }
        }

        private static void Tongue(SpriteBatch batch, Vector2 a, Vector2 b)
        {
            Vector2 along = b - a;
            batch.Draw(CommonTextures.EmptyTexture4Line, a, null, new Color(120, 24, 20), (float)Math.Atan2(along.Y, along.X), new Vector2(0.0f, 0.5f), new Vector2(along.Length(), 1.5f), SpriteEffects.None, 0.1450f);
        }
    }
}
