using System;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Models;
using PMGuanabo2x4.Services.Combat;
using PMGuanabo2x4.Sprites;

namespace PMGuanabo2x4.Creatures
{
    /// <summary>
    /// The dog of the farm they skirted ("Ladeando un sitio"), chained to a post in the yard. It lies
    /// asleep until he comes near, then stands and barks, strains to the end of its chain at him, and
    /// bites whatever comes into reach for its Damage and throws it back: the yard is the way that costs,
    /// the rail above it the way that does not. Given Bites, it gives up after that many and trots back to lie down. A jointed pen rig (BP1772DOG, tools/ballpen/beasts.py): it lies curled
    /// asleep, gets up, trots and gallops, barks with its jaw dropped, crouches snarling before it comes in, and comes round head first (Turning).
    /// A bite on his feet takes hold: it shakes and tugs at his leg, braced, until he is torn loose.
    /// Wild, a perro jíbaro: no post, it wakes as he comes near, comes in to bite and backs off to bark. He never strikes it (Fabio,
    /// 2026-12-15): a stone's knock sends it barking there, and left far off it lies down again; wasps loosed near it send it off for good.
    /// </summary>
    public sealed class FarmDog : Jointed
    {
        private enum Mind { Asleep, Up, Done, Fled }

        private const string Prefix = "BP1772DOG";

        private const float Notice = 520.0f;
        private const float Speed = 230.0f;
        private const float Standing = 30.0f;
        private const float Lying = 10.0f;

        private readonly Texture2D body, neck, head, headOpen, headSnarl, ear, tail, fore, foreLow, hind, hindLow, collar, post;
        private readonly float postX;
        private float speed, tailAngle;

        /// <summary>How long a stone knocked down in its reach keeps it barking there and not at him.</summary>
        private const float BusySeconds = 6.0f;

        /// <summary>How long a bite carries him back, how fast, and how long it then stands where it bit him.</summary>
        private const float ThrowSeconds = 0.35f;
        private const float ThrowSpeed = 800.0f;
        private const float HoldSeconds = 1.2f;

        /// <summary>How long it keeps hold of his leg, how fast it shakes it, and how hard he is jerked.</summary>
        private const float GripSeconds = 0.5f;
        private const float ShakeRate = 34.0f;
        private const float TugSpeed = 90.0f;

        /// <summary>How long before it comes in it crouches to it.</summary>
        private const float CoilSeconds = 0.4f;

        /// <summary>Its hold on him: seconds left, where it took him; and since a bite began, for the lunge and the letting go.</summary>
        private float grip;
        private float gripX;
        private float bitten = 9.0f;

        /// <summary>0 upright, 1 down on its elbows, its haunches up; the jerk of a bark; how far its body is put toward him or hauled back.</summary>
        private float crouch, kick, haul;

        private readonly Random idle;
        private float twitchIn = 1.0f, twitch;

        private Mind mind = Mind.Asleep;
        private float throwing;
        private int throwSide;
        private float holding;
        private int bites;
        private float busy;
        private float busyX;
        private float time;
        private float barkIn;
        private float mouthOpen;
        private float cooldown;
        private float gait;
        private float lift = Lying;
        private int facing = -1;
        private float postY = float.NaN;

        /// <summary>Wild: the moment it backs off after a bite, and once stung, how long it has been running.</summary>
        private float standoff;
        private float fled;
        private bool gone;

        /// <summary>How far a wild dog keeps off him while it barks between bites, and how long.</summary>
        private const float StandoffReach = 210.0f;

        /// <summary>Its body on its feet, chest to haunch either side of its middle, and how high its back stands: what he cannot walk
        /// through, only jump over (Fabio, 2026-12-21: the dogs ran into his legs and he through them).</summary>
        private const float CoreHalf = 45.0f, BackHeight = 60.0f;

        /// <summary>From its middle to where it stands off him at a bite: the muzzle at his leg, its body clear of his.</summary>
        private const float BiteStand = 70.0f;
        private const float StandoffSeconds = 1.6f;

        /// <summary>How long a wild dog barks at where a stone fell; and how far off he must be by then for it to lie down again.</summary>
        private const float WildBusySeconds = 8.0f;
        private const float GiveUp = 700.0f;

        /// <summary>How far a wild dog hears a stone's knock, and how long it stands off barking as it first wakes.</summary>
        private const float WildHearing = 1100.0f;
        private const float WakeBark = 1.8f;

        public override float Hearing { get { return model.Wild ? WildHearing : 0.0f; } }

        /// <summary>How far one of a wild pack's waking carries to the others.</summary>
        private const float PackReach = 500.0f;

        /// <summary>One of its pack woke: a wild dog asleep gets up with it and stands off barking.</summary>
        public override void Alarm(float fromX)
        {
            if (model.Wild && mind == Mind.Asleep)
            {
                mind = Mind.Up;
                barkIn = 0.0f;
                standoff = WakeBark;
                Trace("wakes with its pack");
                Publish(model.WakeSignal);
            }
        }

        public FarmDog(Level level, CreatureModel model)
            : base(level, model, Prefix, -1, 0.4f)
        {
            body = Load(Prefix + "BODY");
            neck = Load(Prefix + "NECK");
            head = Load(Prefix + "HEAD");
            headOpen = Load(Prefix + "HEADOPEN");
            headSnarl = Load(Prefix + "HEADSNARL");
            collar = Load(Prefix + "COLLAR");
            ear = Load(Prefix + "EAR");
            tail = Load(Prefix + "TAIL");
            fore = Load(Prefix + "FORELEG");
            foreLow = Load(Prefix + "FORELOW");
            hind = Load(Prefix + "HINDLEG");
            hindLow = Load(Prefix + "HINDLOW");
            post = Load("PR109POST");
            postX = Root.X;
            idle = new Random((int)model.Position.X);
        }

        private float Chain { get { return model.Chain > 0.0f ? model.Chain : 180.0f; } }

        /// <summary>Unchained: it lies where it is until WakesOn fires, then runs at him anywhere between MinX and MaxX.</summary>
        private bool Loose { get { return model.Wild || !string.IsNullOrWhiteSpace(model.WakesOn); } }

        private const float LooseSpeed = 400.0f;

        public override bool Present { get { return !gone; } }

        /// <summary>Its back, standing.</summary>
        protected override float Height { get { return 70.0f * Scale; } }

        public override Rectangle Body
        {
            get { return new Rectangle((int)(Root.X - (45 * Scale)), (int)(Root.Y - ((lift + 30) * Scale)), (int)(90 * Scale), (int)(30 * Scale)); }
        }

        public override Rectangle Bounds
        {
            get { return Loose ? new Rectangle((int)Root.X - 120, (int)Root.Y - 140, 240, 160) : new Rectangle((int)Math.Min(Root.X - 120, postX - 30), (int)Root.Y - 140, (int)(Math.Abs(Root.X - postX) + 260), 160); }
        }

        /// <summary>A kick only makes it bark the harder.</summary>
        public override KickResult Kicked(int fromSide)
        {
            barkIn = 0.0f;
            return KickResult.Missed;
        }

        public override bool Stingable { get { return model.Wild && (mind == Mind.Up || mind == Mind.Asleep); } }

        public override void Stung(float fromX)
        {
            Trace("is stung and runs");
            Flee();
        }

        private void Flee()
        {
            if (mind == Mind.Fled)
            {
                return;
            }

            mind = Mind.Fled;
            fled = 0.0f;
            Publish(model.FleeSignal);
        }

        /// <summary>A stone knocked down near the yard: up if it was asleep, and off to the end of its chain at the sound.</summary>
        public override void Hear(Vector2 at)
        {
            if (Math.Abs(at.X - (model.Wild ? Root.X : postX)) > (model.Wild ? WildHearing : Notice) || (Loose && !model.Wild && mind == Mind.Asleep) || mind == Mind.Done || mind == Mind.Fled)
            {
                return;
            }

            if (mind == Mind.Asleep)
            {
                mind = Mind.Up;
                Publish(model.WakeSignal);
            }

            busy = model.Wild ? WildBusySeconds : BusySeconds;
            busyX = model.Wild ? MathHelper.Clamp(at.X, model.MinX, model.MaxX) : at.X;
            barkIn = 0.0f;
            Trace("runs barking at the stone at " + (int)at.X);
        }

        /// <summary>Hit, it only barks the harder at him. A wild one is never a mark: the stone flies on, and only its knock counts.</summary>
        public override bool Struck(Vector2 at)
        {
            if (model.Wild)
            {
                return false;
            }

            barkIn = 0.0f;
            busy = 0.0f;
            return true;
        }

        /// <summary>What its jaws reach: in front of its head, from the ground up to the height of its head.</summary>
        private Rectangle Reach
        {
            get
            {
                int w = (int)(70 * Scale);
                return new Rectangle(facing > 0 ? (int)Root.X + (int)(30 * Scale) : (int)Root.X - (int)(30 * Scale) - w, (int)(Root.Y - (95 * Scale)), w, (int)(95 * Scale));
            }
        }

        public override void Update(float elapsed, UserControlledSprite player)
        {
            if (elapsed <= 0.0f || gone)
            {
                return;
            }

            time += elapsed;
            cooldown = Math.Max(0.0f, cooldown - elapsed);
            busy = Math.Max(0.0f, busy - elapsed);
            mouthOpen = Math.Max(0.0f, mouthOpen - elapsed);
            holding = Math.Max(0.0f, holding - elapsed);
            bitten += elapsed;
            if (grip > 0.0f)
            {
                grip -= elapsed;
                bool held = player.Tugged(gripX, TugSpeed * (float)Math.Sin(bitten * ShakeRate));
                if (!held || grip <= 0.0f)
                {
                    grip = 0.0f;
                    Trace(held ? "lets him go" : "loses its hold of him");
                    Throw(player);
                }
            }
            else if (throwing > 0.0f)
            {
                throwing -= elapsed;
                player.Carry(throwSide * ThrowSpeed);
            }

            Rectangle him = player.CollisionRectangle;
            float dx = him.Center.X - Root.X;

            if (mind == Mind.Asleep && model.Wild && Math.Abs(dx) < Notice)
            {
                mind = Mind.Up;
                barkIn = 0.0f;
                standoff = WakeBark;
                Trace("wild, wakes at him at " + (int)Math.Abs(dx));
                Publish(model.WakeSignal);
                level.AlarmCreatures(this, him.Center.X, PackReach);
            }

            if (mind == Mind.Asleep && !model.Wild && Loose && level.Events.HasFired(model.WakesOn))
            {
                mind = Mind.Up;
                barkIn = 0.0f;
                Trace("is let loose at " + (int)Root.X + ", him at " + him.Center.X);
                Publish(model.WakeSignal);
            }

            if (mind == Mind.Asleep && !Loose && Math.Abs(him.Center.X - postX) < Notice)
            {
                mind = Mind.Up;
                barkIn = 0.0f;
                Trace("wakes and barks at " + (int)Math.Abs(dx) + ", standing at " + (int)Root.X + "," + (int)Root.Y);
                Publish(model.WakeSignal);
            }

            float before = Root.X;

            //--- Bitten him enough: once it has stood over the last bite it gives up for good.
            if (mind == Mind.Up && model.Bites > 0 && bites >= model.Bites && holding <= 0.0f)
            {
                mind = Mind.Done;
                Trace("gives up after " + bites + " bites at " + (int)Root.X);
                Publish(model.FleeSignal);
            }

            standoff = Math.Max(0.0f, standoff - elapsed);

            //--- A wild one that has lost him, at a stone's knock or the end of its ground, lies down again where it is.
            if (model.Wild && mind == Mind.Up && busy <= 0.0f && holding <= 0.0f && Math.Abs(dx) > GiveUp)
            {
                mind = Mind.Asleep;
                Trace("loses him and lies down at " + (int)Root.X);
            }

            if (mind == Mind.Fled)
            {
                //--- Away from him at its full run, tail down, until it is well out of the picture.
                fled += elapsed;
                facing = dx > 0.0f ? -1 : 1;
                Stride(facing * LooseSpeed * elapsed);
                if (Math.Abs(dx) > 1400.0f || fled > 7.0f)
                {
                    gone = true;
                    Trace("runs off and is gone at " + (int)Root.X);
                }
            }

            if (mind == Mind.Done)
            {
                //--- Back to where it lay, at a trot, and down again there.
                float home = model.BurrowX > 0.0f ? model.BurrowX : postX;
                if (Math.Abs(home - Root.X) > 1.0f)
                {
                    facing = home - Root.X >= 0 ? 1 : -1;
                    if (Math.Abs(home - Root.X) <= Speed * elapsed)
                    {
                        Trace("lies down again at " + (int)home);
                    }
                }
                Stride(Math.Sign(home - Root.X) * Math.Min(Math.Abs(home - Root.X), Speed * elapsed));
            }

            if (mind == Mind.Up)
            {
                //--- At him, or at where the stone fell while that lasts, to the end of its chain and no further.
                float at = busy > 0.0f ? busyX : him.Center.X;
                facing = at - Root.X >= 0 ? 1 : -1;
                //--- A wild one backs off between bites and barks from there, each of a pack its own way off.
                float close = busy > 0.0f ? 50.0f : (him.Width / 2.0f) + (BiteStand * Scale);
                float keep = model.Wild && standoff > 0.0f && busy <= 0.0f ? StandoffReach + model.Lead : close;
                //--- Standing off it does not stand still: it prowls in and out, each of a pack in its own time.
                float prowl = keep > close && standoff > CoilSeconds ? 34.0f * (float)Math.Sin((time * 2.1f) + model.Lead) : 0.0f;
                float want = holding > 0.0f ? Root.X : Loose ? MathHelper.Clamp(at - (facing * (keep + prowl)), model.MinX, model.MaxX) : MathHelper.Clamp(at - (facing * close), postX - Chain, postX + Chain);
                Stride(Math.Sign(want - Root.X) * Math.Min(Math.Abs(want - Root.X), (Loose ? LooseSpeed : Speed) * elapsed));

                barkIn -= elapsed;
                if (barkIn <= 0.0f && grip <= 0.0f)
                {
                    kick = 1.0f;
                    barkIn = 0.75f + ((float)Game2x4.rnd.NextDouble() * 0.5f);
                    mouthOpen = 0.22f;
                    Game2x4.PlayCue("Growl0" + (2 + Game2x4.rnd.Next(3)));
                }

                if (busy <= 0.0f && cooldown <= 0.0f && Reach.Intersects(him) && !player.IsDead() && !player.IsInvulnerable)
                {
                    cooldown = 1.0f;
                    mouthOpen = 0.3f;
                    throwSide = facing;
                    bitten = 0.0f;
                    //--- It hurts and throws him back but never kills: being caught puts him back nowhere.
                    player.TakeHit(new DamageInfo
                    {
                        Amount = Math.Max(0, Math.Min(model.Damage, UserControlledSprite.CurrentLife - 1)),
                        Direction = new Vector2(facing, -0.4f),
                        HitStopFrames = 4,
                    });
                    gripX = player.Position.X;
                    grip = player.Tugged(gripX, 0.0f) ? GripSeconds : 0.0f;
                    Trace((grip > 0.0f ? "bites and shakes him at " : "snaps at him at ") + (int)Root.X + "," + (int)Root.Y);
                    Game2x4.PlayCue("Growl0" + (2 + Game2x4.rnd.Next(3)));
                    if (grip <= 0.0f)
                    {
                        Throw(player);
                    }
                    holding = HoldSeconds;
                    standoff = HoldSeconds + StandoffSeconds;
                    bites++;
                }
            }

            //--- From a step over its feet, so the yard rail above it is never taken for its ground.
            Settle(elapsed);
            Block(player);
            //--- A stride is about 60 px at a trot, 110 at a gallop; turning on the spot it steps its feet round.
            float moved = Math.Abs(Root.X - before);
            speed = Ease(speed, moved / elapsed, 10.0f, elapsed);
            gait += moved * MathHelper.TwoPi / MathHelper.Lerp(60.0f, 110.0f, Pace);
            turn.Face(facing);
            turn.Step(elapsed);
            Pose(elapsed, dx, moved);
            if (turn.Busy && moved < 1.0f && mind != Mind.Asleep)
            {
                gait += elapsed * 9.0f * turn.Stepping;
            }
            bool lain = mind == Mind.Done && moved < 1.0f && !turn.Busy;
            lift = Ease(lift, mind == Mind.Up || mind == Mind.Fled || (mind == Mind.Done && !lain) ? Standing : Lying, 6.0f, elapsed);
            //--- Tail down going back, as a dog that has had enough.
            float tailWant = mind == Mind.Asleep || lain ? -0.35f - (0.12f * twitch) : mind == Mind.Fled ? -0.5f : mind == Mind.Done ? -0.05f : speed > 40.0f ? 0.55f + (0.12f * (float)Math.Sin(gait)) : 0.95f + (0.25f * (float)Math.Sin(time * 16.0f));
            tailAngle = Ease(tailAngle, tailWant, 10.0f, elapsed);
        }

        /// <summary>He is torn loose or knocked back, up and away from it.</summary>
        private void Throw(UserControlledSprite player)
        {
            player.Flung(new Vector2(throwSide * (model.Wild ? ThrowSpeed * 0.5f : ThrowSpeed), -320.0f));
            throwing = model.Wild ? ThrowSeconds * 0.4f : ThrowSeconds;
        }

        /// <summary>What its body does over its feet: down on its elbows to threaten and before it comes in, jerked by each bark, thrown at him and hauled back by its hold.</summary>
        private void Pose(float elapsed, float dx, float moved)
        {
            bool up = mind == Mind.Up;
            bool threat = up && holding <= 0.0f && standoff > 0.0f && moved < 1.6f && (standoff < CoilSeconds || (barkIn > 0.3f && mouthOpen <= 0.0f));
            bool hold = grip > 0.0f;
            crouch = Ease(crouch, hold ? 0.55f : threat ? 1.0f : 0.0f, hold ? 14.0f : 7.0f, elapsed);
            kick = Math.Max(0.0f, kick - (elapsed * 5.0f));
            //--- In at him at the bite, then back on its haunches against his weight, and a last jerk as he comes loose.
            float want = bitten < 0.07f ? 20.0f : hold ? -7.0f + (4.0f * (float)Math.Sin(bitten * ShakeRate * 0.5f)) : bitten < GripSeconds + 0.12f ? -12.0f : 0.0f;
            haul = Ease(haul, up ? want : 0.0f, bitten < 0.07f ? 40.0f : 12.0f, elapsed);

            //--- An ear flicked, asleep or up, and asleep the tail with it.
            twitch = Math.Max(0.0f, twitch - (elapsed * 4.0f));
            twitchIn -= elapsed;
            if (twitchIn <= 0.0f)
            {
                twitchIn = 0.8f + ((float)idle.NextDouble() * 3.2f);
                twitch = 1.0f;
            }
        }

        /// <summary>Its head shaken with him in it: side to side, dying down after he is loose.</summary>
        private float Shaking
        {
            get { return bitten < GripSeconds + 0.35f ? MathHelper.Clamp((GripSeconds + 0.35f - bitten) / 0.35f, 0.0f, 1.0f) * (float)Math.Sin(bitten * ShakeRate) : 0.0f; }
        }

        /// <summary>On its feet it is a body: walking into it he stops at its side, the side he came from; a jump clears its back.</summary>
        private void Block(UserControlledSprite player)
        {
            if (mind != Mind.Up || throwing > 0.0f || grip > 0.0f || lift < Standing - 2.0f || player.IsDead())
            {
                return;
            }

            Rectangle him = player.CollisionRectangle;
            float core = CoreHalf * Scale;
            if (him.Bottom <= Root.Y - (BackHeight * Scale) || him.Right <= Root.X - core || him.Left >= Root.X + core)
            {
                return;
            }

            float side = him.Center.X < Root.X ? -1.0f : 1.0f;
            float shift = side < 0.0f ? (Root.X - core) - him.Right : (Root.X + core) - him.Left;
            player.Position = new Vector2(player.Position.X + shift, player.Position.Y);
            player.Carry(0.0f);
        }

        /// <summary>0 at a walk, 1 at its full run.</summary>
        private float Pace { get { return MathHelper.Clamp(speed / LooseSpeed, 0.0f, 1.0f); } }

        /// <summary>0 standing, 1 lying down: how far it has got up or lain down.</summary>
        private float Down { get { return MathHelper.Clamp((Standing - lift) / (Standing - Lying), 0.0f, 1.0f); } }

        public override void Draw(SpriteBatch batch)
        {
            float s = Scale;
            Color ink = Ink;
            Color far = Color.Lerp(ink, Color.Black, 0.3f);
            //--- Loose or wild it is before whatever stands on his line; each of a pack at its own depth.
            float layer = Loose ? 0.1303f - (model.Lead * 0.000001f) : 0.1447f;

            if (float.IsNaN(postY))
            {
                float g = GroundFrom(postX, model.Position.Y - 80.0f);
                postY = g == float.MaxValue ? model.Position.Y : g;
            }

            //--- The gait: a trot (diagonal pairs) going over into a gallop (the fore pair together, then the hind) as it speeds up.
            float pace = Pace, down = Down;
            float moving = Math.Max(MathHelper.Clamp(speed / 40.0f, 0.0f, 1.0f), 0.6f * turn.Stepping) * (1.0f - down);
            float gallop = MathHelper.SmoothStep(0.0f, 1.0f, MathHelper.Clamp((pace - 0.35f) / 0.4f, 0.0f, 1.0f));
            float swing = moving * (0.38f + (0.5f * pace));
            float pitch = moving * gallop * 0.1f * (float)Math.Sin(gait + 0.6f);
            float bob = moving * ((1.0f + (5.0f * pace)) * Math.Abs((float)Math.Cos(gait)));
            float drop = ((down * 27.0f) - bob) * s;
            float shake = Shaking;
            pitch += (0.17f * crouch) - (0.07f * kick) + (0.03f * shake);
            drop += ((6.0f * crouch) - (3.0f * kick)) * s;
            //--- Asleep its side rises and falls.
            drop -= down * 0.9f * s * (float)Math.Sin(time * 2.1f);

            //--- Each leg's phase: near fore, far fore, near hind, far hind.
            float[] phase =
            {
                gait, gait + MathHelper.Lerp(MathHelper.Pi, 0.5f, gallop), gait + MathHelper.Pi, gait + MathHelper.Lerp(0.0f, MathHelper.Pi + 0.5f, gallop),
            };
            float Angle(int k) { return swing * (float)Math.Sin(phase[k]); }
            float Fold(int k, float most) { return moving * most * (0.6f + (0.4f * pace)) * Math.Max(0.0f, -(float)Math.Cos(phase[k])); }

            //--- Lying, the forelegs out in front, the hind folded under, the head down on its paws.
            float foreRest = MathHelper.Lerp(0.0f, -1.45f, down), hindRest = MathHelper.Lerp(0.3f, -1.1f, down);
            float foreLowRest = 0.0f, hindLowRest = MathHelper.Lerp(-0.35f, 2.45f, down);
            bool biting = grip > 0.0f && bitten > 0.07f;
            bool barking = mouthOpen > 0.0f && !biting;
            bool snarling = biting || crouch > 0.35f;
            //--- At a run the neck stretches out forward and the head levels on it.
            float reach = moving * pace;
            float neckTurn = MathHelper.Lerp(barking ? -0.2f : -0.08f, 0.95f, down) + (0.6f * reach) + (moving * gallop * 0.1f * (float)Math.Sin(gait + 1.2f));
            //--- At a bite the neck goes down to his leg and the head is whipped about on it; at a bark it is thrown up.
            float low = biting || bitten < 0.07f ? 1.0f : MathHelper.Clamp(1.0f - ((bitten - GripSeconds) * 4.0f), 0.0f, 1.0f) * (bitten > GripSeconds ? 1.0f : 0.0f);
            neckTurn += (0.55f * low) + (0.25f * crouch) - (0.22f * kick) + (0.16f * shake);
            float headTurn = neckTurn + MathHelper.Lerp(barking ? 0.05f : 0.12f, -0.55f, down) - (0.45f * reach) - (0.5f * low) - (0.2f * crouch) + (0.5f * shake);

            Stand(body, new Stance { Pitch = pitch, Drop = drop, Shift = haul * s, Planted = (1.0f - Math.Min(1.0f, moving * 1.6f)) * (1.0f - down) });

            //--- Loose, it has no post and no chain.
            if (!Loose)
            {
                batch.Draw(post, new Vector2(postX, postY + 6), null, ink, 0.0f, new Vector2(post.Width / 2.0f, post.Height), 1.0f, SpriteEffects.None, 0.1451f);

                //--- The chain, slack when it is lying, taut when it strains.
                Vector2 from = new Vector2(postX, postY - post.Height + 16);
                Vector2 to = Root + OnPart("Neck", "CollarAt", OnBody("NeckAt"), neckTurn + pitch, UOf("NeckAt"));
                float sag = mind == Mind.Up && Math.Abs(Root.X - postX) > Chain - 10.0f ? 2.0f : 18.0f;
                Vector2 mid = ((from + to) / 2.0f) + new Vector2(0.0f, sag);
                Link(batch, from, mid);
                Link(batch, mid, to);
            }

            Leg Of(bool front, string at, float side, int k)
            {
                //--- A bark's hop takes the forefeet off the ground a little; hauling, they are set out before it.
                Vector2 step = front ? new Vector2((haul < 0.0f ? -0.9f * haul : 0.4f * haul) + (4.0f * crouch), -3.0f * kick) * s : new Vector2(haul < 0.0f ? 0.5f * haul : 0.0f, 0.0f) * s;
                return new Leg
                {
                    Upper = front ? fore : hind, Lower = front ? foreLow : hindLow, UpperPart = front ? "Foreleg" : "Hindleg", LowerPart = front ? "ForeLow" : "HindLow",
                    At = at, Side = side, Step = step,
                    Angle = (front ? foreRest : hindRest) + Angle(k), Fold = (front ? foreLowRest : hindLowRest) + Fold(k, front ? 1.2f : 0.9f),
                };
            }

            Vector2 shoulder = OnBody("NeckAt");
            float uNeck = Math.Min(1.0f, UOf("NeckAt") + 0.1f);
            Vector2 poll = OnPart("Neck", "HeadAt", shoulder, neckTurn + pitch, uNeck);
            Vector2 OnHead(string point) { return OnPart("Head", point, poll, headTurn + pitch, 1.0f); }
            //--- Its ears flat back when it threatens or has hold of him.
            float earLift = (mind == Mind.Up ? -0.15f : 0.35f) - (0.6f * Math.Max(crouch, low)) - (0.3f * twitch);

            //--- Back to front: far ear, far legs, tail, neck, body, near legs over it, head, near ear.
            DrawPart(batch, ear, OnHead("FarEarAt"), rig["Ear", "Origin"], headTurn + pitch + earLift + 0.1f, layer + 0.000009f, far, 1.0f);
            DrawLeg(batch, Of(false, "FarHindAt", -5.0f, 3), layer + 0.0000078f, far);
            DrawLeg(batch, Of(true, "FarForeAt", -5.0f, 1), layer + 0.0000074f, far);
            DrawPart(batch, tail, OnBody("TailAt"), rig["Tail", "Origin"], tailAngle + pitch, layer + 0.000007f, ink, -1.0f);
            DrawPart(batch, neck, shoulder, rig["Neck", "Origin"], neckTurn + pitch, layer + 0.0000062f, ink, uNeck);
            if (!model.Wild)
            {
                DrawPart(batch, collar, OnPart("Neck", "CollarAt", shoulder, neckTurn + pitch, uNeck), rig["Collar", "Origin"], neckTurn + pitch, layer + 0.000006f, ink, uNeck);
            }
            DrawBody(batch, body, ink, layer + 0.000005f);
            DrawLeg(batch, Of(false, "HindAt", 5.0f, 2), layer + 0.000004f, ink);
            DrawLeg(batch, Of(true, "ForeAt", 5.0f, 0), layer + 0.0000035f, ink);
            DrawPart(batch, barking || bitten < 0.07f ? headOpen : snarling ? headSnarl : head, poll, rig["Head", "Origin"], headTurn + pitch, layer + 0.000002f, ink, 1.0f);
            DrawPart(batch, ear, OnHead("EarAt"), rig["Ear", "Origin"], headTurn + pitch + earLift, layer + 0.000001f, ink, 1.0f);

            //--- Its shadow on the ground under it, softer and wider lying down.
            DrawBlot(batch, 70.0f + (20.0f * down), 10.0f, layer + 0.0000098f);
        }

        private void Link(SpriteBatch batch, Vector2 a, Vector2 b)
        {
            Vector2 along = b - a;
            batch.Draw(CommonTextures.EmptyTexture4Line, a, null, new Color(20, 17, 14), (float)Math.Atan2(along.Y, along.X), new Vector2(0.0f, 0.5f), new Vector2(along.Length(), 3.0f), SpriteEffects.None, 0.1450f);
        }
    }
}
