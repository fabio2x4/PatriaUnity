using System;
using System.Linq;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Models;
using PMGuanabo2x4.Services.Combat;
using PMGuanabo2x4.Sprites;

namespace PMGuanabo2x4.Creatures
{
    /// <summary>
    /// The great spider of the old church's crossing (L2), on its web. It hangs head down at its hub (Position), high in the dark of the
    /// vault, its legs shifting and its eyes catching the light; when he comes near, its front legs lift and feel the web. Whatever touches
    /// its web (Area) it feels and drops at; reaching him it rears over him and he lets go of the web, unhurt (Fabio, 2026-11-18: harmless
    /// but scarier), and it climbs back. While the thing hung in its web (Lure) moves, and a while after, it is at that and wraps it, and
    /// lets him be; a stone knocked down in its web draws it the same way, for less. Never off its web. Drawn as a rig: the body and eight
    /// legs of three segments each. The small ones of the nave (Scale under Small) are the same, slower, and Roams sends them about their webs.
    /// </summary>
    public sealed class Spider : Creature
    {
        private enum Mind { Waiting, Alert, Hunting, Wrapping, Back }

        /// <summary>Pixels a second along its web: dropping at something, and climbing back to its hub.</summary>
        private const float RunSpeed = 360.0f;
        private const float BackSpeed = 120.0f;

        /// <summary>How long it holds still, feeling the web, before it drops at what touched it.</summary>
        private const float Feel = 0.35f;

        /// <summary>How long it stays wrapping the lure once it has stopped moving; a stone holds it less.</summary>
        private const float Linger = 5.0f;
        private const float StoneLinger = 4.0f;

        /// <summary>Near enough to him to rear over him, and the rest after it has while it climbs back: short, so going straight back
        /// up its lines he meets it again.</summary>
        private const float StrikeReach = 70.0f;
        private const float StrikeRest = 0.4f;

        /// <summary>How high off the floor under its web he must be, not climbing, before it feels him there.</summary>
        private const float OffFloor = 150.0f;

        /// <summary>How near he must come along the floor before its front legs lift and feel for him.</summary>
        private const float Wary = 700.0f;

        /// <summary>Under this Scale a spider is one of the small ones: slower, and too light to shake him off its web.</summary>
        private const float Small = 0.3f;
        private const float SmallPace = 0.45f;

        /// <summary>The body picture's pivot (the pedicel) and the hips on its right side; the left is mirrored (church.py's
        /// SPIDER_PIVOT, SPIDER_HIPS).</summary>
        private static readonly Vector2 Pivot = new Vector2(90, 122);
        private static readonly Vector2[] Hips = { new Vector2(116, 52), new Vector2(122, 68), new Vector2(122, 84), new Vector2(116, 100) };

        /// <summary>Its eight eyes in the body picture, and how big a glint each throws.</summary>
        private static readonly Vector3[] Eyes =
        {
            new Vector3(84, 36, 2.4f), new Vector3(96, 36, 2.4f), new Vector3(75, 42, 1.7f), new Vector3(105, 42, 1.7f),
            new Vector3(81, 48, 1.4f), new Vector3(99, 48, 1.4f), new Vector3(71, 52, 1.3f), new Vector3(109, 52, 1.3f),
        };

        /// <summary>Each right leg out from the body, head up, in radians from its right: the femur, then the turn at the knee and at the
        /// ankle. The front two pairs reach forward, the back two back, each leg bowed a little as a spider's is.</summary>
        private static readonly float[] Spread = { -1.35f, -0.75f, 0.25f, 0.75f };
        private static readonly float[] Knee = { 0.6f, 0.5f, 0.2f, 0.4f };
        private static readonly float[] Ankle = { -0.3f, -0.2f, 0.2f, 0.3f };
        private const float FemurLength = 116.0f;
        private const float TibiaLength = 132.0f;

        private static readonly Color Silk = new Color(200, 198, 190);
        private static readonly Color Glint = new Color(214, 222, 236);

        private readonly Texture2D body, femur, tibia, tarsus;

        /// <summary>Picture pixels to each pixel counted here: church.py draws the spider SPIDER_D times the size its points are given in.</summary>
        private readonly float density;
        private readonly Rectangle area;
        private readonly Vector2 hub;
        private readonly Random random;

        private Mind mind = Mind.Waiting;
        private Vector2 at;
        private Vector2 target;
        private float heading = MathHelper.PiOver2;
        private float feel;
        private float busy;
        private float rest;
        private float gait;
        private float time;
        private float wary;
        private StillObject lure;
        private bool lureLooked;
        private Vector2 lureWas;

        /// <summary>The leg that is lifted and tapped down now and then while it waits, how far through the tap, and when the next is.</summary>
        private int tapLeg = -1;
        private float tap;
        private float nextTap = 1.5f;

        /// <summary>A blink of the glints: a moment where they go out, as the light leaves them.</summary>
        private float blink;
        private float nextBlink = 3.0f;

        /// <summary>When a roaming one next goes about its web on its own.</summary>
        private float nextRoam;

        public Spider(Level level, CreatureModel model)
            : base(level, model)
        {
            body = Load(string.IsNullOrWhiteSpace(model.TextureName) ? "BP806SPIDERBODY" : model.TextureName);
            femur = Load("BP807SPIDERFEMUR");
            tibia = Load("BP808SPIDERTIBIA");
            tarsus = Load("BP846SPIDERTARSUS");
            density = body.Width / 180.0f;
            int[] a = model.Area;
            area = a != null && a.Length == 4 ? new Rectangle(a[0], a[1], a[2], a[3]) : new Rectangle(model.Position.X - 400, model.Position.Y - 300, 800, 900);
            hub = new Vector2(model.Position.X, model.Position.Y);
            at = hub;
            random = new Random(model.Position.X ^ model.Position.Y);
            nextRoam = 1.5f + ((float)random.NextDouble() * 4.0f);
        }

        /// <summary>Not there until its HiddenUntil signal: the nave's small ones are inside the church, not seen from the street.</summary>
        public override bool Present
        {
            get { return string.IsNullOrWhiteSpace(model.HiddenUntil) || level.Events.HasFired(model.HiddenUntil); }
        }

        public override Rectangle Body
        {
            get { return new Rectangle((int)(at.X - (50 * Scale)), (int)(at.Y - (60 * Scale)), (int)(100 * Scale), (int)(120 * Scale)); }
        }

        public override Rectangle Bounds
        {
            get { return new Rectangle(area.X - 400, area.Y - 400, area.Width + 800, area.Height + 800); }
        }

        /// <summary>A kick only sends it back up its web for a moment.</summary>
        public override KickResult Kicked(int fromSide)
        {
            if (mind == Mind.Hunting)
            {
                rest = StrikeRest * 0.5f;
                mind = Mind.Back;
                Trace("kicked off him, back to its hub");
            }

            return KickResult.Missed;
        }

        /// <summary>A stone knocked down in its web: it goes to it and wraps it for a while.</summary>
        public override void Hear(Vector2 where)
        {
            if (mind == Mind.Wrapping && busy > StoneLinger)
            {
                return;
            }

            if (where.X < area.Left || where.X > area.Right || where.Y < area.Top - 40 || where.Y > area.Bottom + 60)
            {
                return;
            }

            target = Clamp(new Vector2(where.X, where.Y - 30.0f));
            busy = StoneLinger;
            mind = Mind.Wrapping;
            Trace("runs at the stone at " + (int)where.X + "," + (int)where.Y);
        }

        private Vector2 Clamp(Vector2 p)
        {
            float s = Math.Min(1.0f, Scale);
            return new Vector2(MathHelper.Clamp(p.X, area.Left + (30 * s), area.Right - (30 * s)), MathHelper.Clamp(p.Y, area.Top + (30 * s), area.Bottom - (50 * s)));
        }

        /// <summary>Where it takes hold of the lure: the top of the thing, in its web.</summary>
        private Vector2 LurePoint
        {
            get
            {
                Rectangle r = lure.CollisionRectangle;
                return new Vector2(r.Center.X, r.Top + 30);
            }
        }

        public override void Update(float elapsed, UserControlledSprite player)
        {
            if (elapsed <= 0.0f)
            {
                return;
            }

            time += elapsed;
            rest = Math.Max(0.0f, rest - elapsed);

            if (!lureLooked)
            {
                lureLooked = true;
                lure = string.IsNullOrWhiteSpace(model.Lure) ? null : level.StillObjects.FirstOrDefault(s => s.Id == model.Lure);

                if (lure != null)
                {
                    lureWas = LurePoint;
                }
            }

            //--- The lure moving shakes the web there: it goes to it, and stays a while after it has stopped.
            if (lure != null)
            {
                Vector2 now = LurePoint;
                bool moved = Vector2.DistanceSquared(now, lureWas) > 0.25f;
                lureWas = now;

                if (moved && area.Contains((int)now.X, (int)now.Y) && rest <= 0.0f)
                {
                    if (mind != Mind.Wrapping)
                    {
                        Trace("feels the lure move at " + (int)now.X + "," + (int)now.Y + " and goes to it");
                    }

                    mind = Mind.Wrapping;
                    busy = Linger;
                }

                if (mind == Mind.Wrapping && busy >= Linger - 0.001f)
                {
                    target = Clamp(now);
                }
            }

            //--- Only on its web: on the anchor lines, or up in it off the floor. Walking under it he is watched, never dropped on.
            Rectangle him = player.CollisionRectangle;
            bool touching = him.Intersects(area) && !player.IsDead() && (player.Climbing != null || him.Bottom < area.Bottom - OffFloor);
            Vector2 heart = new Vector2(him.Center.X, him.Center.Y - 20);

            switch (mind)
            {
                case Mind.Waiting:
                    if (touching && rest <= 0.0f)
                    {
                        mind = Mind.Alert;
                        feel = Feel;
                        Trace("feels him on its web at " + him.Center.X + "," + him.Center.Y);
                    }
                    else if (model.Roams && (nextRoam -= elapsed) <= 0.0f)
                    {
                        //--- Now and then it goes about its web on its own, works a while at something there, and climbs back.
                        target = Clamp(new Vector2(area.Left + ((float)random.NextDouble() * area.Width), area.Top + ((float)random.NextDouble() * area.Height)));
                        busy = 1.0f + ((float)random.NextDouble() * 2.5f);
                        nextRoam = 3.0f + ((float)random.NextDouble() * 6.0f);
                        mind = Mind.Wrapping;
                        Trace("goes about its web to " + (int)target.X + "," + (int)target.Y);
                        break;
                    }

                    target = hub;
                    break;

                case Mind.Alert:
                    feel -= elapsed;
                    if (!touching)
                    {
                        mind = Mind.Waiting;
                    }
                    else if (feel <= 0.0f)
                    {
                        mind = Mind.Hunting;
                    }

                    target = at;
                    break;

                case Mind.Hunting:
                    if (!touching)
                    {
                        mind = Mind.Back;
                        Trace("loses him, back to its hub");
                    }

                    target = Clamp(heart);
                    break;

                case Mind.Wrapping:
                    //--- Busy wrapping, counted down only once it is there and the lure is still.
                    if (Vector2.Distance(at, target) < 8.0f)
                    {
                        busy -= elapsed;
                    }

                    if (busy <= 0.0f)
                    {
                        mind = Mind.Back;
                        Trace("done wrapping, back to its hub");
                    }

                    break;

                case Mind.Back:
                    target = hub;
                    if (Vector2.Distance(at, hub) < 6.0f && rest <= 0.0f)
                    {
                        mind = Mind.Waiting;
                    }
                    else if (touching && rest <= 0.0f)
                    {
                        mind = Mind.Alert;
                        feel = Feel * 0.5f;
                        Trace("feels him on its web again at " + him.Center.X + "," + him.Center.Y);
                    }

                    break;
            }

            float speed = (mind == Mind.Back || mind == Mind.Waiting ? BackSpeed : RunSpeed) * (Scale < Small ? SmallPace : 1.0f);
            Vector2 to = target - at;
            float d = to.Length();
            float step = Math.Min(d, speed * elapsed);

            if (d > 0.5f)
            {
                at += to / d * step;
                gait += step / (26.0f * Scale);
                //--- Climbing back it keeps its head down, as a spider goes up its own line.
                float want = mind == Mind.Back ? MathHelper.PiOver2 : (float)Math.Atan2(to.Y, to.X);
                heading = Turn(heading, want, elapsed * 6.0f);
            }
            else if (mind == Mind.Waiting)
            {
                heading = Turn(heading, MathHelper.PiOver2, elapsed * 3.0f);
            }

            Root = at;

            //--- Waiting, it feels for him with its front legs as he comes near along the floor under it.
            float near = Math.Abs(him.Center.X - hub.X) < Wary && mind != Mind.Wrapping ? 1.0f : 0.0f;
            wary = Ease(wary, near, 2.0f, elapsed);
            UpdateTics(elapsed);

            //--- Reaching him it rears over him and he lets go of its web, unhurt; it climbs back to its hub.
            if (mind == Mind.Hunting && Vector2.Distance(at, heart) < StrikeReach * Math.Max(Scale, 0.4f))
            {
                int away = him.Center.X < at.X ? -1 : 1;
                Trace("rears over him at " + him.Center.X + "," + him.Center.Y + (Scale < Small ? "" : "; he lets go"));
                if (Scale >= Small)
                {
                    player.ThrowOffClimb(new Vector2(away * 260.0f, -140.0f));
                    Game2x4.PlayCue("Growl07");
                }

                rest = StrikeRest;
                mind = Mind.Back;
                Publish(model.WakeSignal);
            }
        }

        /// <summary>The small life of it at rest: a leg lifted and set down again now and then, the glints going out a moment.</summary>
        private void UpdateTics(float elapsed)
        {
            if (tapLeg >= 0)
            {
                tap += elapsed / 0.7f;
                if (tap >= 1.0f)
                {
                    tapLeg = -1;
                }
            }
            else if ((nextTap -= elapsed) <= 0.0f)
            {
                tapLeg = random.Next(8);
                tap = 0.0f;
                nextTap = 1.2f + ((float)random.NextDouble() * 3.5f);
            }

            blink = Math.Max(0.0f, blink - elapsed);
            if ((nextBlink -= elapsed) <= 0.0f)
            {
                blink = 0.18f;
                nextBlink = 2.5f + ((float)random.NextDouble() * 5.0f);
            }
        }

        private static float Turn(float from, float to, float rate)
        {
            float diff = MathHelper.WrapAngle(to - from);
            return from + (diff * Math.Min(1.0f, rate));
        }

        public override void Draw(SpriteBatch batch)
        {
            float s = Scale;
            float turn = heading + MathHelper.PiOver2;
            Color ink = Color.White;
            bool moving = Vector2.Distance(at, target) >= 8.0f && mind != Mind.Waiting;
            bool wrapping = mind == Mind.Wrapping && !moving;
            //--- The great one hangs behind its silk, half hidden; a small one is drawn over its web, so it shows against the silk.
            float d0 = (s < Small ? 0.1050f : 0.1450f) - (Serial % 9 * 0.00001f);

            //--- Its dragline back to the hub while it is away from it.
            Vector2 line = hub - at;
            if (line.Length() > 20.0f)
            {
                batch.Draw(CommonTextures.EmptyTexture4Line, at, null, Silk * 0.55f, (float)Math.Atan2(line.Y, line.X), new Vector2(0.0f, 0.5f), new Vector2(line.Length(), 1.0f), SpriteEffects.None, d0 + 0.0006f);
            }

            for (int side = -1; side <= 1; side += 2)
            {
                for (int k = 0; k < Hips.Length; k++)
                {
                    int leg = (k * 2) + (side > 0 ? 0 : 1);
                    Vector2 hip = Hips[k] - Pivot;
                    hip = new Vector2(hip.X * side, hip.Y);
                    Vector2 root = at + (Turn(hip, turn) * s);

                    //--- Walking, the legs step in two alternating sets; wrapping, they work quickly over the bundle; at rest they shift
                    //--- a little on their own clocks, one now and then lifted and set down, the front pair up and feeling once he is near.
                    float phase = gait + (((k + (side > 0 ? 0 : 1)) % 2) * MathHelper.Pi);
                    float swing = moving ? (float)Math.Sin(phase) * 0.2f
                        : wrapping ? (float)Math.Sin((time * 16.0f) + (k * 1.3f)) * 0.22f
                        : (float)Math.Sin((time * (0.7f + (0.13f * leg))) + (leg * 1.7f)) * 0.035f;
                    float lift = tapLeg == leg ? (float)Math.Sin(tap * MathHelper.Pi) * 0.35f : 0.0f;
                    if (k == 0 && !moving && !wrapping)
                    {
                        lift += wary * (0.28f + ((float)Math.Sin((time * 2.3f) + side) * 0.12f));
                    }

                    //--- A lifted leg swings its femur toward the head and folds at the knee, so the foot comes up off the web.
                    float local = Spread[k] + swing - (lift * 0.6f);
                    float knee = local + Knee[k] + (lift * 0.5f);
                    float ankle = knee + Ankle[k] - (lift * 0.8f);

                    float femurAngle = Outward(local, side) + turn;
                    float tibiaAngle = Outward(knee, side) + turn;
                    float tarsusAngle = Outward(ankle, side) + turn;
                    Vector2 kneeAt = root + (new Vector2((float)Math.Cos(femurAngle), (float)Math.Sin(femurAngle)) * FemurLength * s);
                    Vector2 ankleAt = kneeAt + (new Vector2((float)Math.Cos(tibiaAngle), (float)Math.Sin(tibiaAngle)) * TibiaLength * s);

                    Part(batch, femur, root, new Vector2(2 * density, femur.Height / 2.0f), femurAngle, side, d0 + 0.0003f + (leg * 0.000001f), ink, s / density);
                    Part(batch, tibia, kneeAt, new Vector2(2 * density, tibia.Height / 2.0f), tibiaAngle, side, d0 + 0.0004f + (leg * 0.000001f), ink, s / density);
                    Part(batch, tarsus, ankleAt, new Vector2(2 * density, tarsus.Height / 2.0f), tarsusAngle, side, d0 + 0.0005f + (leg * 0.000001f), ink, s / density);
                }
            }

            batch.Draw(body, at, null, ink, turn, Pivot * density, s / density, SpriteEffects.None, d0 + 0.0001f);

            //--- The eyes catch what light there is, faintly, and go out a moment now and then.
            float shine = blink > 0.0f ? 0.0f : 0.55f + (0.25f * (float)Math.Sin(time * 1.3f)) + (0.2f * wary);
            foreach (Vector3 eye in Eyes)
            {
                Vector2 e = at + (Turn(new Vector2(eye.X, eye.Y) - Pivot, turn) * s) + (Turn(new Vector2(-0.8f, -0.8f), turn) * s);
                float r = eye.Z * 0.8f * s;
                batch.Draw(CommonTextures.EmptyTexture4Line, e, null, Glint * shine, 0.0f, new Vector2(0.5f, 0.5f), new Vector2(r, r), SpriteEffects.None, d0);
            }
        }
    }
}
