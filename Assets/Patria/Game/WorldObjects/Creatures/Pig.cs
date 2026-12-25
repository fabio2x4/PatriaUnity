using System;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Models;
using PMGuanabo2x4.Services.Combat;
using PMGuanabo2x4.Sprites;

namespace PMGuanabo2x4.Creatures
{
    /// <summary>
    /// The pig of a sitio as a cut-out rig (TextureName prefix + its parts, and prefix.rig.json; drawn by
    /// tools/ballpen/beasts.py). A mango or an orange lying within its reach takes it from anything else: it trots there, eats, and roots
    /// where it lay, and rooting in a Digs span opens that span's hollow ("El puerco se lleva la naranja"). Loose, it roots about its yard
    /// between MinX and MaxX and harms no one.
    /// Tied (Chain, the rope's length from the stake at its Position), it is L10's furious boar: it roots at the stake, stands and paws
    /// when he comes near, and charges whatever comes inside its rope's reach, butting him back for its Damage; the rope stops it, and
    /// while it eats he walks by. Too heavy for a kick to move.
    /// Before a charge it paws the ground, head low, and at a butt it tosses its head up under him.
    /// Wild (no rope, MinX to MaxX), a jabalí of the monte: it charges as the tied one does, but an overrun leaves it stumbling and slow to
    /// turn, its body no longer in his way, so a dodged charge is the way by. He never strikes it (Fabio, 2026-12-15); food takes it, and
    /// wasps send it bolting out of the chapter.
    /// </summary>
    public sealed class Pig : Jointed
    {
        private enum Mind { Rooting, Wandering, Wary, Charging, Going, Eating, Digging, Fleeing }

        private static readonly string[] Food = { "mango", "orange" };

        private const float Notice = 520.0f;
        private const float Wariness = 420.0f;
        private const float EatSeconds = 5.0f;
        private const float DigSeconds = 3.0f;
        /// <summary>How long it stands after a butt before it charges again.</summary>
        private const float RecoverSeconds = 0.6f;

        /// <summary>How long it paws the ground, head low, before it goes at him: the warning.</summary>
        private const float PawSeconds = 0.7f;

        /// <summary>The toss of its head at a butt, up under him and down again.</summary>
        private const float TossSeconds = 0.55f;

        /// <summary>How long it takes to come round when he has got behind its head in a charge.</summary>
        private const float TurnSeconds = 0.5f;

        /// <summary>A wild one's stumble after an overrun: the moment to get by it.</summary>
        private const float StumbleSeconds = 1.8f;

        private bool gone;
        private float fled;

        /// <summary>How near its snout must be to the food to eat it.</summary>
        private const float Mouth = 26.0f;

        private const string StakePicture = "BP1524STAKE";

        /// <summary>The stake's foot and the rope's knot in its picture.</summary>
        private static readonly Vector2 StakeFoot = new Vector2(21, 98);
        private static readonly Vector2 StakeKnot = new Vector2(21, 36);

        private readonly Texture2D body, head, headOpen, ear, tail, fore, foreLow, hind, hindLow, stake;
        private readonly Random random;
        private readonly bool[] dug;
        private readonly float walk, trot, charge, knockback, knockUp;

        /// <summary>Its body's length and the height of its back, seen, for his contact and the jump over it; and a stride's half.</summary>
        private readonly float length, tall;
        private const float HalfStride = 15.0f;
        private readonly float stakeX;
        private readonly float lo, hi;

        private Mind mind = Mind.Rooting;
        private float clock;
        private float next = 2.0f;
        private float goal;
        private string meal = "mango";
        private float gait;
        private float speed;
        private float time;
        private float cooldown;
        private float stakeY = float.NaN;
        private int facing;

        /// <summary>Since it last butted him, and since it overran and braked; how far down it is on its forehand, and hauled back.</summary>
        private float tossed = 9.0f, braked = 9.0f;
        private float brace, haul, scrape, shakeIn = 4.0f, shaken = 9.0f;
        private bool pawing;
        private int strokes;
        private Spring dip;
        private float tailAngle;
        private readonly float[] earAngle = { 0.0f, 0.0f };
        private readonly float[] earIn = { 1.0f, 1.7f };

        public Pig(Level level, CreatureModel model)
            : base(level, model, PrefixOf(model), model.FlipX ? -1 : 1, 0.32f)
        {
            string prefix = PrefixOf(model);
            body = Load(prefix + "BODY");
            head = Load(prefix + "HEAD");
            headOpen = Load(prefix + "HEADOPEN");
            ear = Load(prefix + "EAR");
            tail = Load(prefix + "TAIL");
            fore = Load(prefix + "FORELEG");
            foreLow = Load(prefix + "FORELOW");
            hind = Load(prefix + "HINDLEG");
            hindLow = Load(prefix + "HINDLOW");
            length = rig.Number("Long", 118.0f) * Scale;
            tall = rig.Number("Tall", 59.0f) * Scale;
            walk = rig.Number("Walk", 34.0f);
            trot = rig.Number("Trot", 130.0f);
            charge = model.Pace > 0.0f ? model.Pace : rig.Number("Charge", 300.0f);
            knockback = rig.Number("Knockback", 460.0f);
            knockUp = rig.Number("KnockUp", 230.0f);

            random = new Random((int)model.Position.X);
            facing = model.FlipX ? -1 : 1;
            dug = new bool[model.Digs?.Count ?? 0];
            stakeX = model.Position.X;

            if (Tied)
            {
                stake = Load(StakePicture);
                lo = stakeX - model.Chain;
                hi = stakeX + model.Chain;
            }
            else
            {
                lo = model.MaxX > model.MinX ? model.MinX : model.Position.X - 200.0f;
                hi = model.MaxX > model.MinX ? model.MaxX : model.Position.X + 200.0f;
            }

            //--- A hollow dug before the last checkpoint is still there.
            for (int i = 0; i < dug.Length; i++)
            {
                dug[i] = level.Events.HasFired(model.Digs[i].Signal);
            }

            Root.X = MathHelper.Clamp(Root.X + (facing * 60.0f), lo, hi);
            dip = new Spring(0.5f);
        }

        private static string PrefixOf(CreatureModel model)
        {
            string name = string.IsNullOrWhiteSpace(model.TextureName) ? "BP1916JABALIBODY" : model.TextureName;
            return name.EndsWith("BODY") ? name.Substring(0, name.Length - 4) : name;
        }

        /// <summary>Tied to its stake by a rope: the furious one.</summary>
        private bool Tied { get { return model.Chain > 0.0f; } }

        /// <summary>Tied or wild: it charges whatever comes into its reach.</summary>
        private bool Angry { get { return Tied || model.Wild; } }

        /// <summary>Stumbling from an overrun: it stands in nobody's way.</summary>
        private bool Open { get { return model.Wild && mind == Mind.Wary && clock < 0.0f; } }

        public override bool Present { get { return !gone; } }

        /// <summary>Its back, standing.</summary>
        protected override float Height { get { return tall; } }

        public override Rectangle Body
        {
            get
            {
                int w = (int)(length * 0.8f), h = (int)tall;
                return new Rectangle((int)Root.X - (w / 2), (int)Root.Y - h, w, h);
            }
        }

        public override Rectangle Bounds
        {
            get
            {
                float a = Math.Min(Root.X, stakeX) - 160.0f, b = Math.Max(Root.X, stakeX) + 160.0f;
                return new Rectangle((int)a, (int)Root.Y - 200, (int)(b - a), 230);
            }
        }

        /// <summary>Its snout, at the front of it near the ground.</summary>
        private Vector2 Snout
        {
            get { return new Vector2(Root.X + (facing * length * 0.62f), Root.Y); }
        }

        /// <summary>What its butt reaches: from its shoulder to a little past its snout, up to his knees and more.</summary>
        private Rectangle Butt
        {
            get
            {
                int w = (int)(70 * Scale), h = (int)(80 * Scale);
                int x = facing > 0 ? (int)(Root.X + (length * 0.2f)) : (int)(Root.X - (length * 0.2f)) - w;
                return new Rectangle(x, (int)Root.Y - h, w, h);
            }
        }

        /// <summary>A kick is nothing to it: it grunts, and tied or wild, it comes at him.</summary>
        public override KickResult Kicked(int fromSide)
        {
            Trace("grunts at the kick and does not move");
            if (Angry && mind != Mind.Eating && mind != Mind.Going && mind != Mind.Fleeing)
            {
                mind = Mind.Charging;
            }
            return KickResult.Glanced;
        }

        public override bool Stingable { get { return model.Wild && mind != Mind.Fleeing; } }

        public override void Stung(float fromX)
        {
            Trace("is stung and bolts");
            Bolt();
        }

        public override bool Struck(Vector2 at)
        {
            Trace("squeals at what struck it");
            return true;
        }

        private void Bolt()
        {
            if (mind == Mind.Fleeing)
            {
                return;
            }

            mind = Mind.Fleeing;
            fled = 0.0f;
            Publish(model.FleeSignal);
        }

        public override void Hear(Vector2 at)
        {
            if (mind != Mind.Going && mind != Mind.Eating && Math.Abs(at.X - Root.X) <= Notice)
            {
                Trace("lifts its head at the knock at " + (int)at.X);
            }
        }

        public override void Update(float elapsed, UserControlledSprite player)
        {
            if (elapsed <= 0.0f || gone)
            {
                return;
            }

            clock += elapsed;
            time += elapsed;
            float was = Root.X;
            cooldown = Math.Max(0.0f, cooldown - elapsed);
            tossed += elapsed;
            braked += elapsed;
            shaken += elapsed;
            Rectangle him = player.CollisionRectangle;
            float hx = him.Center.X;

            //--- Food lying in its reach takes it from anything but eating.
            if (mind != Mind.Eating && mind != Mind.Digging && mind != Mind.Fleeing && FoodInReach(out float food, out string kind))
            {
                if (mind != Mind.Going || Math.Abs(goal - food) > 1.0f)
                {
                    Trace("goes for the " + kind + " at " + (int)food);
                }

                mind = Mind.Going;
                goal = food;
                meal = kind;
            }

            float want = 0.0f, dipWant = 0.4f;
            switch (mind)
            {
                case Mind.Going:
                    want = trot;
                    dipWant = 0.15f;
                    if (Step(MathHelper.Clamp(goal - (facing * length * 0.62f), lo, hi), trot, elapsed) || Math.Abs(Snout.X - goal) <= Mouth)
                    {
                        if (level.Eat(meal, Snout, Mouth + 50.0f))
                        {
                            mind = Mind.Eating;
                            clock = 0.0f;
                            Trace("eats the " + meal + " at " + (int)Root.X);
                        }
                        else
                        {
                            mind = Mind.Rooting;
                            clock = 0.0f;
                        }
                    }
                    break;

                case Mind.Eating:
                    dipWant = 0.95f + (0.08f * (float)Math.Sin(time * 9.0f));
                    if (clock >= EatSeconds)
                    {
                        mind = Mind.Digging;
                        clock = 0.0f;
                        Trace("roots where the " + meal + " lay, at " + (int)Snout.X);
                    }
                    break;

                case Mind.Digging:
                    dipWant = 0.8f + (0.2f * Math.Abs((float)Math.Sin(clock * 7.0f)));
                    if (clock >= DigSeconds)
                    {
                        Dig(Snout.X);
                        mind = Mind.Rooting;
                        clock = 0.0f;
                        next = 3.0f;
                    }
                    break;

                case Mind.Fleeing:
                    //--- Away from him at its full charge, out of its ground and out of the picture.
                    want = charge;
                    dipWant = 0.2f;
                    fled += elapsed;
                    facing = hx >= Root.X ? -1 : 1;
                    gait += Math.Abs(Stride(facing * charge * elapsed)) / (HalfStride * Scale);
                    if (Math.Abs(hx - Root.X) > 1500.0f || fled > 7.0f)
                    {
                        gone = true;
                        Trace("bolts into the monte at " + (int)Root.X);
                    }
                    break;

                case Mind.Charging:
                    want = charge;
                    dipWant = 0.2f;
                    if (!InReach(hx) || player.IsDead())
                    {
                        mind = Mind.Wary;
                        clock = 0.0f;
                        Trace("stops at the rope's end at " + (int)Root.X);
                        break;
                    }

                    //--- Gone over it or past it, he is behind its head: it overruns, then stands and turns before it comes again.
                    if ((hx - Root.X) * facing < 0.0f && speed > trot)
                    {
                        mind = Mind.Wary;
                        clock = model.Wild ? -StumbleSeconds : -TurnSeconds;
                        speed = 0.0f;
                        braked = 0.0f;
                        level.Blow(Snout, facing * 90.0f);
                        Trace("overruns him at " + (int)Root.X + " and turns");
                        break;
                    }

                    Step(MathHelper.Clamp(hx, lo, hi), charge, elapsed);
                    //--- Only what is before its head, and not over its back: a jump that clears it, or comes down past its middle, is not butted.
                    if (cooldown <= 0.0f && Butt.Intersects(him) && him.Bottom > Body.Top + 12 && (him.Center.X - Root.X) * facing > 0.0f && !player.IsInvulnerable)
                    {
                        cooldown = 1.2f;
                        tossed = 0.0f;
                        level.Blow(Snout, facing * 60.0f);
                        Trace("butts him at " + (int)Root.X + "," + (int)Root.Y + ", him at " + (int)hx);
                        player.TakeHit(new DamageInfo
                        {
                            Amount = model.Damage,
                            Direction = new Vector2(facing, -0.5f),
                            Knockback = knockback,
                            KnockUp = knockUp,
                            HitStopFrames = 4,
                        });
                        //--- It stands its ground where it butted him, head up, and comes again.
                        mind = Mind.Wary;
                        clock = -RecoverSeconds;
                        speed = 0.0f;
                    }
                    break;

                case Mind.Wary:
                    //--- Head up at him, pawing the mud; wild and stumbling, head down, slow to come round.
                    dipWant = Open ? 0.6f : Angry && clock >= 0.0f && InReach(hx) ? 0.35f + (0.1f * (float)Math.Sin(time * 9.0f)) : -0.15f + (0.05f * (float)Math.Sin(time * 5.0f));
                    if (!Open)
                    {
                        facing = hx >= Root.X ? 1 : -1;
                    }
                    if (Angry && InReach(hx) && clock >= PawSeconds && !player.IsDead())
                    {
                        mind = Mind.Charging;
                        Trace("charges at him at " + (int)hx + " from " + (int)Root.X);
                    }
                    else if (Math.Abs(hx - Root.X) > Wariness + 80.0f)
                    {
                        mind = Mind.Rooting;
                        clock = 0.0f;
                    }
                    break;

                case Mind.Wandering:
                    want = walk;
                    dipWant = 0.3f;
                    if (Step(goal, walk, elapsed))
                    {
                        mind = Mind.Rooting;
                        clock = 0.0f;
                        next = 2.0f + ((float)random.NextDouble() * 4.0f);
                    }
                    break;

                default:
                    dipWant = 0.55f + (0.3f * Math.Abs((float)Math.Sin(clock * 2.3f)));
                    if (clock >= next && hi > lo)
                    {
                        mind = Mind.Wandering;
                        goal = MathHelper.Lerp(lo, hi, (float)random.NextDouble());
                    }
                    break;
            }

            //--- Tied, him near takes it from rooting or wandering.
            if (Angry && (mind == Mind.Rooting || mind == Mind.Wandering) && Math.Abs(hx - Root.X) < Wariness && !player.IsDead())
            {
                mind = Mind.Wary;
                clock = 0.0f;
                Trace("lifts its head and paws at him at " + (int)hx);
            }

            Block(player, was);
            Settle(elapsed);
            speed = Ease(speed, want, 8.0f, elapsed);
            turn.Face(facing);
            turn.Step(elapsed);
            Act(elapsed, hx);
            dip.Step(dipWant, 2.2f, 0.8f, elapsed);

            for (int k = 0; k < 2; k++)
            {
                earIn[k] -= elapsed;
                if (earIn[k] <= 0.0f)
                {
                    earIn[k] = 0.5f + ((float)random.NextDouble() * 3.0f);
                    earAngle[k] = ((float)random.NextDouble() - 0.4f) * 0.6f;
                }
            }

            float tailWant = mind == Mind.Charging ? -0.6f : 0.25f * (float)Math.Sin(time * (mind == Mind.Eating ? 11.0f : 3.0f));
            tailAngle = Ease(tailAngle, tailWant, 10.0f, elapsed);
        }

        /// <summary>What it does on its feet: the paw's strokes and their dust, the brake of an overrun, the toss, and a shake of itself now and then at rest.</summary>
        private void Act(float elapsed, float hx)
        {
            pawing = Angry && mind == Mind.Wary && clock >= 0.0f && InReach(hx) && !turn.Busy;
            scrape = pawing ? scrape + (elapsed * 2.9f) : 0.0f;
            int stroke = (int)(scrape + 0.35f);
            if (pawing && stroke != strokes && stroke > 0)
            {
                level.Blow(new Vector2(Root.X + (facing * 26.0f * Scale), Root.Y), -facing * 110.0f);
            }
            strokes = stroke;

            bool braking = braked < 0.6f;
            brace = Ease(brace, braking ? 1.0f : pawing ? 0.5f : tossed < 0.14f ? 0.8f : 0.0f, 12.0f, elapsed);
            haul = Ease(haul, tossed < 0.1f ? 12.0f : braking ? 9.0f : pawing ? -4.0f : 0.0f, 16.0f, elapsed);

            if (mind == Mind.Rooting || Open)
            {
                shakeIn -= elapsed;
                if (shakeIn <= 0.0f)
                {
                    shakeIn = 3.5f + ((float)random.NextDouble() * 4.0f);
                    shaken = 0.0f;
                }
            }
            //--- It comes out of an overrun shaking its head.
            if (Open && braked > 0.6f && braked - elapsed <= 0.6f)
            {
                shaken = 0.0f;
            }
        }

        /// <summary>How its head goes at a butt: 1 low before it, down to -1 thrown up under him, back to 0.</summary>
        private float Toss
        {
            get
            {
                if (tossed >= TossSeconds)
                {
                    return 0.0f;
                }

                float t = tossed / TossSeconds;
                return t < 0.12f ? 0.6f * (1.0f - (t / 0.12f)) : -(float)Math.Sin(MathHelper.Pi * Math.Min(1.0f, (t - 0.12f) / 0.88f));
            }
        }

        /// <summary>
        /// Tied and not at its food, its body stands in his way as the watchers' do: he is put back out on his own side of it, so a butt's
        /// moment of grace is no way through. Over it is: a jump that clears its back goes by.
        /// </summary>
        private void Block(UserControlledSprite player, float was)
        {
            Rectangle body = Body, him = player.CollisionRectangle;
            if (!Angry || Open || mind == Mind.Eating || mind == Mind.Digging || mind == Mind.Fleeing || player.IsDead() || !body.Intersects(him) || him.Bottom <= body.Top + 12)
            {
                return;
            }

            int side = him.Center.X >= Root.X ? 1 : -1;
            float touch = (him.Width / 2.0f) + (body.Width / 2.0f);

            //--- Its own step into him is taken back first, so he is never pushed into something behind him.
            if ((Root.X - was) * side > 0.0f)
            {
                Root.X = side > 0 ? Math.Max(was, Math.Min(Root.X, him.Center.X - touch)) : Math.Min(was, Math.Max(Root.X, him.Center.X + touch));
            }

            float overlap = touch - Math.Abs(him.Center.X - Root.X);
            if (overlap > 0.0f)
            {
                player.Position = new Vector2(player.Position.X + (side * overlap), player.Position.Y);
            }
        }

        /// <summary>Within the reach of its rope (or its yard), with its body's half-length either side.</summary>
        private bool InReach(float x)
        {
            float half = length * 0.6f;
            return x >= lo - half && x <= hi + half;
        }

        private bool FoodInReach(out float x, out string kind)
        {
            foreach (string k in Food)
            {
                if (level.LyingNear(k, Root.X, Math.Max(Notice, hi - lo + 100.0f), out Vector2 at) && InReach(at.X))
                {
                    x = at.X;
                    kind = k;
                    return true;
                }
            }

            x = 0.0f;
            kind = null;
            return false;
        }

        /// <summary>A step toward x along the ground; true once it is there.</summary>
        private bool Step(float x, float pace, float elapsed)
        {
            float dx = x - Root.X;
            float step = Math.Max(speed, pace * 0.3f) * elapsed;

            if (Math.Abs(dx) <= step)
            {
                Stride(dx);
                return true;
            }

            facing = Math.Sign(dx);
            float went = Math.Abs(Stride(facing * step));
            gait += went / (HalfStride * Scale);
            return Blocked;
        }

        /// <summary>Rooted at x: a Digs span there opens its hollow, once.</summary>
        private void Dig(float x)
        {
            for (int i = 0; i < dug.Length; i++)
            {
                DigModel span = model.Digs[i];

                if (!dug[i] && x >= span.MinX && x <= span.MaxX)
                {
                    dug[i] = true;
                    Trace("has dug a hollow at " + (int)x);
                    Publish(span.Signal);
                }
            }
        }

        public override void Draw(SpriteBatch batch)
        {
            //--- A wild one is before whatever stands on his line, so its charge is never behind a heap.
            float layer = model.Wild ? 0.1305f : 0.1462f + (model.Back * 0.000016f);
            Color ink = Ink, far = Color.Lerp(Ink, Color.Black, 0.35f);

            //--- The stake and the rope to its neck, slack while it roots and taut at the rope's end.
            if (Tied)
            {
                if (float.IsNaN(stakeY))
                {
                    float g = level.TerrainBelow(stakeX, model.Position.Y - 80.0f);
                    stakeY = g < float.MaxValue ? g : model.Position.Y;
                }

                batch.Draw(stake, new Vector2(stakeX, stakeY + 8.0f), null, ink, 0.0f, StakeFoot, 1.0f, SpriteEffects.None, layer + 0.00002f);
            }

            //--- The stride: diagonal pairs together, quicker and wider in the charge; the body bobs over them.
            float pace = MathHelper.Clamp(speed / Math.Max(1.0f, charge), 0.0f, 1.0f);
            float moving = MathHelper.Clamp(speed / Math.Max(1.0f, walk * 0.5f), 0.0f, 1.0f);
            float swing = moving * (0.4f + (0.3f * pace));
            float gallop = MathHelper.SmoothStep(0.0f, 1.0f, MathHelper.Clamp((pace - 0.4f) / 0.4f, 0.0f, 1.0f));
            float bob = moving * (1.0f + (4.0f * pace)) * Math.Abs((float)Math.Cos(gait));
            float toss = Toss;
            //--- A shake runs through it from the head back.
            float shake = shaken < 0.7f ? (float)Math.Sin(shaken * 38.0f) * (1.0f - (shaken / 0.7f)) : 0.0f;
            float pitch = (dip.Value * 0.07f) + (0.07f * brace) + (0.13f * toss) + (moving * gallop * 0.07f * (float)Math.Sin(gait + 0.6f)) + (0.02f * shake);

            //--- Each leg's phase: near fore, far fore, near hind, far hind; pairs at a trot, bounds at the charge.
            float[] phase = { gait, gait + MathHelper.Lerp(MathHelper.Pi, 0.5f, gallop), gait + MathHelper.Pi, gait + MathHelper.Lerp(0.0f, MathHelper.Pi + 0.5f, gallop) };
            Stand(body, new Stance { Pitch = pitch, Drop = ((5.0f * brace) - bob) * Scale, Shift = haul * Scale, Planted = 1.0f - Math.Min(1.0f, moving * 1.6f) });

            Leg Of(bool front, string at, float side, int k)
            {
                Vector2 step = front ? new Vector2(braked < 0.6f ? 10.0f * brace : 0.0f, toss < 0.0f ? 7.0f * toss : 0.0f) : new Vector2(braked < 0.6f ? 12.0f * brace : 0.0f, 0.0f);
                if (k == 0 && pawing)
                {
                    //--- The near forefoot lifted out in front of it and raked back along the ground.
                    float t = scrape - (float)Math.Floor(scrape);
                    step += t < 0.4f ? new Vector2(MathHelper.Lerp(-12.0f, 13.0f, t / 0.4f), -11.0f * (float)Math.Sin(MathHelper.Pi * t / 0.4f))
                                     : new Vector2(MathHelper.Lerp(13.0f, -12.0f, (t - 0.4f) / 0.6f), 0.0f);
                }

                float fold = moving * (front ? 1.1f : 0.85f) * (0.6f + (0.4f * pace)) * Math.Max(0.0f, -(float)Math.Cos(phase[k]));
                return new Leg
                {
                    Upper = front ? fore : hind, Lower = front ? foreLow : hindLow, UpperPart = front ? "Foreleg" : "Hindleg", LowerPart = front ? "ForeLow" : "HindLow",
                    At = at, Side = side, Step = step * Scale, Angle = (front ? 0.0f : 0.3f) + (swing * (float)Math.Sin(phase[k])), Fold = (front ? 0.0f : -0.35f) + fold,
                };
            }

            Vector2 neck = OnBody("HeadAt");
            float headTurn = pitch + (dip.Value * 0.55f) + (0.75f * toss) + (0.16f * shake);
            Vector2 OnHead(string point) { return OnPart("Head", point, neck, headTurn, 1.0f); }
            //--- Its jaws: open at the toss and running from the wasps, champing at its food and as it paws.
            bool open = (toss < -0.15f) || (mind == Mind.Fleeing && Math.Sin(time * 7.0f) > -0.2f) || (mind == Mind.Eating && Math.Sin(time * 13.0f) > 0.2f) || (pawing && Math.Sin(time * 8.0f) > 0.6f);
            float laid = (mind == Mind.Charging ? -0.5f : 0.0f) + (0.4f * shake);

            DrawPart(batch, ear, OnHead("FarEarAt"), rig["Ear", "Origin"], headTurn + earAngle[1] + laid, layer + 0.000009f, far, 1.0f);
            DrawLeg(batch, Of(false, "FarHindAt", -7.0f, 3), layer + 0.0000078f, far);
            DrawLeg(batch, Of(true, "FarForeAt", -7.0f, 1), layer + 0.0000074f, far);
            DrawPart(batch, tail, OnBody("TailAt"), rig["Tail", "Origin"], tailAngle, layer + 0.000007f, ink, -1.0f);
            DrawBody(batch, body, ink, layer + 0.000005f);
            DrawLeg(batch, Of(false, "HindAt", 7.0f, 2), layer + 0.000004f, ink);
            DrawLeg(batch, Of(true, "ForeAt", 7.0f, 0), layer + 0.0000035f, ink);
            DrawPart(batch, open ? headOpen : head, neck, rig["Head", "Origin"], headTurn, layer + 0.000002f, ink, 1.0f);
            DrawPart(batch, ear, OnHead("EarAt"), rig["Ear", "Origin"], headTurn + earAngle[0] + laid, layer + 0.000001f, ink, 1.0f);

            if (Tied)
            {
                Vector2 from = new Vector2(stakeX, stakeY + 8.0f) + (StakeKnot - StakeFoot);
                Vector2 to = Root + neck + Seen(new Vector2(-4.0f, 8.0f) * Scale, 1.0f);
                float span = Math.Abs(to.X - from.X);
                float sag = MathHelper.Clamp((model.Chain - span) * 0.3f, 2.0f, 40.0f);
                Vector2 prev = from;
                for (int k = 1; k <= 8; k++)
                {
                    float t = k / 8.0f;
                    Vector2 p = Vector2.Lerp(from, to, t) + new Vector2(0.0f, sag * 4.0f * t * (1.0f - t));
                    //--- Behind its body, to the collar on the far side of its neck.
                    Rope(batch, prev, p, layer + 0.0000062f);
                    prev = p;
                }
            }

            DrawBlot(batch, length * 0.85f, 12.0f, layer + 0.0000098f);
        }

        private static void Rope(SpriteBatch batch, Vector2 a, Vector2 b, float layer)
        {
            Vector2 along = b - a;
            float angle = (float)Math.Atan2(along.Y, along.X);
            batch.Draw(CommonTextures.EmptyTexture4Line, a, null, new Color(40, 30, 20), angle, new Vector2(0.0f, 0.5f), new Vector2(along.Length(), 3.4f), SpriteEffects.None, layer + 0.0000002f);
            batch.Draw(CommonTextures.EmptyTexture4Line, a, null, new Color(150, 118, 70), angle, new Vector2(0.0f, 0.5f), new Vector2(along.Length(), 1.6f), SpriteEffects.None, layer);
        }
    }
}
