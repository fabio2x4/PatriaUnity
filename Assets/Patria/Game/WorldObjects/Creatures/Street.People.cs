using System;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;

namespace PMGuanabo2x4.Creatures
{
    /// <summary>The street's people: how each is dressed, what each has in mind, and how a body walks, stands, talks, waves and sits.</summary>
    public sealed partial class Street
    {
        private enum Mind { Walk, Stand, Talk, Look, Cheer, Follow, Wait, Cross, Point, Gather, Reach, Salute }

        private enum Holding { None, Flag, Parasol }

        //--- How one takes his coming: most are glad of it; some point him out to whoever is by; some have no time; a few, of the Spanish years, turn their backs.
        private enum Temper { Glad, Curious, Busy, Cold }

        private sealed class Person : ISeated
        {
            public Texture2D Thigh, Shin, Skirt, Foot, Torso, Head, HeadShout, Arm, Forearm;
            //--- The torso and head seen square on, from the front and from the back (havana_turns.py): a turn goes round through them.
            public Texture2D TorsoFront, TorsoBack, HeadFront, HeadShoutFront, HeadBack;
            public bool Woman, Child, Stays, Calls, Greeted, Told, Shouting, Salutes;
            public Temper Temper;
            public Mind Before;
            public int Party;
            public float Glance;
            public Holding Holds;
            public float S;
            public float X, Back, BackWant, Speed, Cruise, Phase, Breath;
            public int Facing = 1, Slot;
            //--- The way it has turned to (Facing is the way it wants), and how far round it is drawn, -1 to 1: a body turns, it never flips.
            public int Turned;
            public float Show, TurnWait, SinceTurn;
            //--- How far round it is, 0 facing east to pi facing west, and which way it goes round: 1 by its front, -1 by its back.
            public float Spin;
            public int Through = 1, Turns;
            //--- Its turn, eased, the head a little ahead of the body (Turning.cs).
            public Turning Turn;
            //--- Its band in the world batch this frame, handed out by the level's FrameLedger.
            public float Layer { get; set; }
            //--- At its place by him: it sets off again only when left well behind, so it never walks past and back on the spot.
            public bool Arrived;
            //--- Which of the street's flags or portraits it carries; -1 for a soldier where the street has only portraits.
            public int Flag;
            //--- A mambí or an old soldier of the war: he carries the flag, never Martí's portrait (Fabio, 2026-12-04).
            public bool Soldier;
            public Mind Mind;
            public float Clock, Next, Talked, Zeal, Bold;
            public float Gap;
            public Person Partner;
            public bool Speaking;
            public float BeatIn, Waving;
            //--- Its own tempo: how quick its hands are, and the clock they keep, drifting so no one waves at one speed all day.
            public float Quick, Beat;
            //--- Its steps a second, its step at its own pace in legs, how wide its arms swing at a walk, how big its wave.
            public float Cadence = 1.9f, StrideK = 0.7f, SwingK = 1.0f, WaveK = 1.0f;
            public Spring Lean, HeadTurn, Upper, Fore, FarUpper, FarFore, HoldTurn;
            public float UpperWant, ForeWant;
            //--- How Havana greeted him (2026-12-04): what a bandsman plays, a hand held out, a chair stood on to recite, the council's
            //--- place behind him, flowers thrown from a balcony.
            public FlagPicture Instrument;
            public string PlayKind;
            public bool Offers, Thrown;
            public float Raise, Escort, ThrowsAt, ThrowWait, Throwing, Sits;
            //--- Where it has been sent on a signal (WalkModel), and at what pace; NaN while it has not been sent.
            public float GoTo = float.NaN, GoPace;
            //--- The Mount he leads by the rein (PasserModel.Leads), found on the first frame; null once it is ridden.
            public string Leads;
            public Mount Leading;
            public Texture2D ThrowPicture;
            public string ThrowSignal;

            /// <summary>One who keeps to its place whatever comes: a bandsman, a hand at the kerb, the reciter on his chair, a balcony.</summary>
            public bool Fixed { get { return Instrument != null || Offers || Raise > 0.0f || ThrowPicture != null || Sits > 0.0f; } }
        }

        private int slots;

        /// <summary>A passer-by: a whole figure when named, else one put together from several of the wardrobe's, uniforms kept whole.</summary>
        private Person Dress(string figure, bool child)
        {
            Person p = new Person { Slot = slots++, Child = child };
            bool woman = figure != null ? women.Contains(figure) : women.Count > 0 && (men.Count == 0 || rnd.NextDouble() < 0.42);
            if (figure == null && men.Count == 0 && women.Count == 0)
            {
                return p;
            }

            Clothe(p, woman, figure);
            p.Zeal = (float)Math.Pow(rnd.NextDouble(), 0.6);
            p.Bold = (float)rnd.NextDouble();
            p.Breath = Range(0.0f, MathHelper.TwoPi);
            p.Phase = Range(0.0f, MathHelper.TwoPi);
            p.Talked = Range(0.0f, 8.0f);
            //--- Tempos differ about real life's, never under it: at 0.45 a third of them waved and walked in slow motion (Fabio, 2026-12-04).
            double q = rnd.NextDouble();
            p.Quick = q < 0.3 ? Range(0.85f, 1.0f) : q < 0.75 ? Range(1.0f, 1.25f) : Range(1.3f, 1.6f);
            double t = rnd.NextDouble();
            p.Temper = child ? Temper.Glad : t < 0.05 && !p.Woman ? Temper.Cold : t < 0.16 ? Temper.Busy : t < 0.34 ? Temper.Curious : Temper.Glad;
            p.Quick *= child ? 1.2f : p.Temper == Temper.Busy ? 1.1f : p.Temper == Temper.Cold ? 0.95f : 1.0f;
            //--- A real walk: 1.6 to 2.3 steps a second, each 0.62 to 0.8 of a leg, the brisk quicker and longer; arms and waves of every size.
            float brisk = MathHelper.Clamp((p.Quick - 0.85f) / 0.75f, 0.0f, 1.0f);
            p.Cadence = MathHelper.Lerp(1.6f, 2.25f, brisk) * Range(0.96f, 1.04f);
            p.StrideK = MathHelper.Lerp(0.62f, 0.78f, brisk) * Range(0.95f, 1.05f) * (p.Temper == Temper.Busy ? 1.06f : 1.0f);
            p.Cruise = p.Cadence * p.StrideK * Leg(p) * (child ? 1.2f : 1.0f);
            p.SwingK = Range(0.7f, 1.35f);
            p.WaveK = Range(0.6f, 1.4f);
            p.Flag = p.Soldier ? FirstFlag() : flags.Count > 1 ? rnd.Next(flags.Count) : 0;
            p.Lean = new Spring(0.0f);
            p.Upper = new Spring(0.05f);
            p.Fore = new Spring(-0.25f);
            p.FarUpper = new Spring(-0.05f);
            p.FarFore = new Spring(-0.25f);
            if (p.Holds == Holding.None && !child)
            {
                double roll = rnd.NextDouble();
                p.Holds = CanCarry(p) && !p.Woman && roll < flagShare ? Holding.Flag : parasol != null && p.Woman && roll < 0.25 ? Holding.Parasol : Holding.None;
            }
            return p;
        }

        /// <summary>Its parts: a named figure's own, or each from a figure picked for it.</summary>
        /// <summary>The street's first flag that is not a portrait on its pole, or -1: what a soldier carries.</summary>
        private int FirstFlag()
        {
            return flags.FindIndex(f => f.Rig.Number("High", 0.0f) <= 0.0f);
        }

        /// <summary>Whether it may carry one of the street's flags: a soldier only where there is a flag that is not a portrait.</summary>
        private bool CanCarry(Person p)
        {
            return flags.Count > 0 && p.Flag >= 0;
        }

        private void Clothe(Person p, bool woman, string figure)
        {
            var book = woman ? women : men;
            var mixed = book.FindAll(b => !whole.Contains(b));
            string legs = figure, torso = figure, head = figure;
            if (figure == null)
            {
                //--- A uniform, or the bread man's basket, is never split up: now and then one comes whole; everyone else is mixed.
                var uniforms = book.FindAll(b => whole.Contains(b));
                if (uniforms.Count > 0 && (mixed.Count == 0 || rnd.NextDouble() < 0.07 * uniforms.Count))
                {
                    legs = torso = head = Pick(uniforms);
                }
                else
                {
                    legs = Pick(mixed);
                    torso = Pick(mixed);
                    head = Pick(mixed);
                }
            }

            p.Woman = woman;
            p.Soldier = torso != null && (torso.Contains("MAMBI") || torso.Contains("VETERAN"));
            if (p.Soldier)
            {
                p.Flag = FirstFlag();
                p.Holds = p.Flag < 0 && p.Holds == Holding.Flag ? Holding.None : p.Holds;
            }
            p.S = Scale * (p.Child ? Range(0.6f, 0.7f) : Range(0.93f, 1.05f));
            p.Torso = Load(torso + "TORSO");
            p.Arm = Load(torso + "ARM");
            p.Forearm = Load(torso + "FOREARM");
            p.Head = Load(head + "HEAD");
            p.HeadShout = Load(head + "HEADSHOUT");
            p.TorsoFront = LoadIf(torso + "TORSOFRONT");
            p.TorsoBack = LoadIf(torso + "TORSOBACK");
            p.HeadFront = LoadIf(head + "HEADFRONT");
            p.HeadShoutFront = LoadIf(head + "HEADSHOUTFRONT");
            p.HeadBack = LoadIf(head + "HEADBACK");
            if (woman)
            {
                p.Skirt = Load(legs + "SKIRT");
                p.Foot = Load(legs + "FOOT");
            }
            else
            {
                p.Thigh = Load(legs + "THIGH");
                p.Shin = Load(legs + "SHIN");
            }
        }

        private void Halt(Person p, Mind mind, float seconds)
        {
            p.Arrived = false;
            p.Mind = mind;
            p.Clock = 0.0f;
            p.Next = seconds;
        }

        /// <summary>One person's moment: what it has in mind, then its body after it.</summary>
        private void Think(Person p, float elapsed)
        {
            p.Clock += elapsed;
            p.Talked += elapsed;
            float dx = hx - p.X;
            float want = 0.0f;
            bool far = Math.Abs(dx) > 2600.0f;

            if (p.ThrowPicture != null)
            {
                Throw(p, dx, elapsed);
            }

            //--- He comes: they know him, each in its own way; the boldest fall in behind; who is in his way stands aside.
            if (!far && !p.Greeted && Math.Abs(dx) < Sees && p.Mind != Mind.Follow && p.Mind != Mind.Cross && p.Mind != Mind.Reach
                && (Math.Sign(dx) == p.Facing || Math.Abs(dx) < 220.0f || p.Told))
            {
                Knows(p, dx);
            }

            if (Math.Abs(dx) > Sees + 900.0f && p.Mind != Mind.Follow && p.Mind != Mind.Gather)
            {
                p.Greeted = false;
                p.Told = false;
            }

            p.Glance -= elapsed;

            if (Math.Abs(p.Back) < 34.0f && Math.Abs(dx) < Makes && p.Mind != Mind.Follow && !p.Fixed && float.IsNaN(p.GoTo) && p.Leads == null)
            {
                //--- Out of his way, to whichever side is nearer.
                p.BackWant = p.Back >= 0.0f ? Math.Max(p.BackWant, 44.0f) : Math.Min(p.BackWant, near[0]);
            }

            Lead(p);
            if (!float.IsNaN(p.GoTo))
            {
                p.Mind = Mind.Stand;
                p.Clock = 0.0f;
            }

            switch (p.Mind)
            {
                case Mind.Walk:
                    want = p.Cruise;
                    want = Yield(p, want);
                    if (p.Clock > p.Next && !far)
                    {
                        Wander(p);
                    }
                    break;

                case Mind.Stand:
                    if (p.Fixed && Math.Abs(dx) < Sees)
                    {
                        //--- The band plays toward him, the hands reach toward him, the reciter speaks to him.
                        p.Facing = Toward(p, hx, 30.0f);
                    }
                    else if (!p.Stays && p.Clock > p.Next)
                    {
                        p.Mind = Mind.Walk;
                        p.Clock = 0.0f;
                        p.Next = Range(4.0f, 14.0f);
                    }
                    else if (p.Stays && p.Clock > p.Next)
                    {
                        //--- A vendor turns to whoever passes, and holds out a hand to them.
                        p.Clock = 0.0f;
                        p.Next = Range(2.5f, 7.0f);
                        Person by = Nearest(p, 260.0f);
                        if (by != null)
                        {
                            p.Facing = by.X > p.X ? 1 : -1;
                        }
                        if (p.Calls)
                        {
                            p.Speaking = true;
                            p.BeatIn = 0.0f;
                        }
                    }
                    else if (p.Calls && p.Clock > 1.6f)
                    {
                        p.Speaking = false;
                    }
                    break;

                case Mind.Look:
                case Mind.Wait:
                    if (p.Mind == Mind.Wait && !CarComing(p))
                    {
                        p.Mind = Mind.Cross;
                        p.Clock = 0.0f;
                        Trace("crosses the street at " + (int)p.X);
                    }
                    else if (p.Clock > p.Next && p.Mind == Mind.Look)
                    {
                        p.Mind = p.Stays ? Mind.Stand : Mind.Walk;
                        p.Clock = 0.0f;
                        p.Next = Range(4.0f, 12.0f);
                    }
                    break;

                case Mind.Cross:
                    want = p.Cruise * 0.7f;
                    if (Math.Abs(p.Back - p.BackWant) < 2.0f)
                    {
                        p.Mind = Mind.Walk;
                        p.Clock = 0.0f;
                        p.Next = Range(5.0f, 14.0f);
                    }
                    break;

                case Mind.Talk:
                    if (p.Partner != null)
                    {
                        p.Facing = Toward(p, p.Partner.X, 12.0f);
                    }
                    p.BeatIn -= elapsed;
                    if (p.Clock > p.Next)
                    {
                        p.Speaking = false;
                        p.Talked = 0.0f;
                        p.Mind = Mind.Walk;
                        p.Clock = 0.0f;
                        p.Next = Range(5.0f, 12.0f);
                        //--- Now and then they go on together the same way.
                        if (p.Partner != null && p.Partner.Mind == Mind.Talk && rnd.NextDouble() < 0.35)
                        {
                            p.Partner.Facing = p.Facing = rnd.Next(2) == 0 ? 1 : -1;
                            p.Partner.Mind = Mind.Walk;
                            p.Partner.Clock = 0.0f;
                            p.Partner.Talked = 0.0f;
                            p.Partner.Speaking = false;
                            p.Cruise = p.Partner.Cruise = Math.Min(p.Cruise, p.Partner.Cruise);
                            p.BackWant = MathHelper.Clamp(p.Partner.Back + 14.0f, BandOf(p.Back)[0], BandOf(p.Back)[1]);
                            Trace("go on together");
                        }
                        p.Partner = null;
                        p.Party = 0;
                    }
                    else if (p.Partner != null && p.Partner.Mind == Mind.Talk && (int)(p.Clock / 2.6f) % Math.Max(2, p.Party) == (p.Slot % Math.Max(2, p.Party)))
                    {
                        p.Speaking = true;
                    }
                    else
                    {
                        p.Speaking = false;
                    }
                    break;

                case Mind.Cheer:
                    p.Facing = Toward(p, hx);
                    p.Waving += elapsed;
                    if (p.Clock > p.Next)
                    {
                        if (p.Child && p.Zeal > 0.4f && !p.Stays)
                        {
                            //--- A child runs along with him, now ahead, now beside, now behind.
                            p.Mind = Mind.Follow;
                            p.Gap = Range(-120.0f, 90.0f);
                            p.BackWant = Range(near[0], 30.0f);
                            p.Next = Range(1.5f, 4.0f);
                            Trace("a child runs along with him");
                        }
                        else if (p.Bold > 0.55f && p.Zeal > 0.6f && !p.Stays && !p.Child && following < MostFollowing && p.Holds != Holding.Parasol)
                        {
                            p.Mind = Mind.Follow;
                            p.Gap = Range(80.0f, 140.0f) + (following * Range(30.0f, 46.0f));
                            p.BackWant = Range(16.0f, road[1]);
                            following++;
                            Trace("falls in behind him");
                        }
                        else
                        {
                            p.Mind = p.Stays ? Mind.Stand : Mind.Walk;
                            p.Next = Range(3.0f, 10.0f);
                        }
                        p.Clock = 0.0f;
                    }
                    break;

                case Mind.Point:
                    //--- His arm out at him for whoever is by to see, then he goes to greet him himself.
                    p.Facing = Toward(p, hx);
                    if (p.Clock > p.Next)
                    {
                        Halt(p, Mind.Cheer, Range(1.5f, 3.5f));
                        p.Waving = 0.0f;
                    }
                    break;

                case Mind.Gather:
                    {
                        //--- Told he is coming: to the kerb and along toward him, then to wait there facing his way.
                        float gap = Math.Abs(dx);
                        p.Facing = Toward(p, hx);
                        if (gap > Sees + 160.0f && p.Clock < p.Next)
                        {
                            want = Yield(p, p.Cruise * 1.25f);
                        }
                        else if (p.Clock > p.Next + 10.0f)
                        {
                            p.Told = false;
                            Halt(p, Mind.Walk, Range(4.0f, 10.0f));
                        }
                    }
                    break;

                case Mind.Reach:
                    {
                        //--- Up to him while he stands, a hand held out to his; back among the rest when he goes on.
                        float target = hx + (Math.Sign(p.X - hx) * 52.0f);
                        float off = target - p.X;
                        p.Facing = Toward(p, hx);
                        if (Math.Abs(off) > (p.Arrived ? 40.0f : 10.0f))
                        {
                            p.Arrived = false;
                            want = Math.Min(p.Cruise, Math.Abs(off) * 3.0f);
                            p.Facing = Toward(p, target, 0.0f);
                        }
                        else
                        {
                            p.Arrived = true;
                        }
                        if (p.Clock > p.Next || still < 0.2f)
                        {
                            reaching = null;
                            p.Mind = p.Before;
                            p.Clock = 0.0f;
                            p.Next = Range(2.0f, 4.0f);
                            p.BackWant = p.Before == Mind.Follow ? Range(16.0f, road[1]) : p.BackWant;
                        }
                    }
                    break;

                case Mind.Salute:
                    //--- An old soldier of the war stands to attention, his hand at his hat, for as long as his general is by.
                    p.Facing = Toward(p, hx);
                    if (Math.Abs(dx) > Sees + 200.0f)
                    {
                        Halt(p, Mind.Stand, Range(2.0f, 4.0f));
                    }
                    break;

                case Mind.Follow:
                    {
                        //--- Behind him, his way; they hurry when left behind and stand about when he stops, waving now and then.
                        if (p.Child && p.Clock > p.Next)
                        {
                            p.Gap = Range(-120.0f, 90.0f);
                            p.Clock = 0.0f;
                            p.Next = Range(1.5f, 4.0f);
                        }
                        float target = hx - (heading * p.Gap);
                        if (p.Escort > 0.0f)
                        {
                            //--- The council keeps with him to its street's ends and waits there.
                            target = MathHelper.Clamp(target, minX, maxX);
                        }
                        float off = target - p.X;
                        if (target < minX - 200.0f || target > maxX + 200.0f)
                        {
                            p.Mind = Mind.Cheer;
                            p.Clock = 0.0f;
                            p.Next = Range(2.0f, 4.0f);
                            p.Greeted = true;
                            break;
                        }
                        if (Math.Abs(off) > (p.Arrived ? 70.0f : 14.0f))
                        {
                            //--- Slowing as it comes to its place, so it stops there and does not run past it.
                            p.Arrived = false;
                            p.Facing = Toward(p, target, 0.0f);
                            want = Math.Abs(off) > 260.0f ? p.Cruise * 2.4f : Math.Abs(off) > 90.0f ? p.Cruise * 1.5f : p.Cruise;
                            want = Yield(p, Math.Min(want, Math.Abs(off) * 2.5f));
                            p.Waving = 0.0f;
                        }
                        else
                        {
                            p.Arrived = true;
                            p.Facing = Toward(p, hx);
                            p.Waving = still > 0.6f ? p.Waving + elapsed : 0.0f;
                        }
                    }
                    break;
            }

            if (reaching == null && still > 1.0f && (p.Mind == Mind.Follow || p.Mind == Mind.Cheer) && !p.Child && !p.Stays && p.Bold > 0.45f
                && Math.Abs(dx) < 160.0f && rnd.NextDouble() < elapsed * 0.4)
            {
                reaching = p;
                p.Before = p.Mind == Mind.Follow ? Mind.Follow : Mind.Walk;
                Halt(p, Mind.Reach, Range(2.0f, 3.2f));
                p.BackWant = p.Back >= 0.0f ? 12.0f : -14.0f;
                Trace("holds out a hand to him at " + (int)p.X);
            }

            if (far && (p.Mind == Mind.Look || p.Mind == Mind.Cheer || p.Mind == Mind.Talk || p.Mind == Mind.Point || p.Mind == Mind.Gather))
            {
                p.Mind = Mind.Walk;
            }

            if (!float.IsNaN(p.GoTo))
            {
                want = Sent(p);
            }

            if (walled)
            {
                //--- At a wall: a walker turns back; anyone else stops there.
                int outward = p.X <= minX ? -1 : p.X >= maxX ? 1 : 0;
                if (outward != 0 && p.Facing == outward)
                {
                    if (p.Mind == Mind.Walk && !p.Stays)
                    {
                        p.Facing = -outward;
                    }
                    else
                    {
                        want = 0.0f;
                    }
                }
            }

            p.Speed = Ease(p.Speed, want, 5.0f, elapsed);
            float step = p.Speed * elapsed * (p.Turned != 0 ? p.Turned : p.Facing);
            if (walled && ((step < 0.0f && p.X + step < minX) || (step > 0.0f && p.X + step > maxX)))
            {
                step = 0.0f;
                p.Speed = 0.0f;
            }
            p.X += step;
            if (p.Speed > 1.0f)
            {
                p.Phase += Math.Abs(step) / Stride(p);
            }

            //--- Whoever stands in a carriage's way steps out of it, whatever they are about: a tram through the crowd parts it.
            if (p.Mind != Mind.Follow)
            {
                MakeWay(p);
            }

            //--- Into the depth or out of it at a walk, crossing slower.
            float depthRate = p.Mind == Mind.Cross ? 44.0f : 26.0f;
            p.Back += MathHelper.Clamp(p.BackWant - p.Back, -depthRate * elapsed, depthRate * elapsed);

            //--- A gallery has no depth to step back into: off its bands they would stand on air (L13's palace, 2026-12-04).
            if (floor > 0.0f)
            {
                p.Back = MathHelper.Clamp(p.Back, Math.Min(near[0], Math.Min(road[0], pavement[0])), Math.Max(near[1], Math.Max(road[1], pavement[1])));
            }

            Comes(p);
            Pose(p, elapsed);
        }

        private Person reaching;

        /// <summary>Its pace toward where a signal sent it, slowing as it comes there; it stands once there, facing the way it came along.</summary>
        /// <summary>A man leading a horse: his place is just ahead of its head, the rein in his near hand, facing its way; he lets go once it is ridden.</summary>
        private void Lead(Person p)
        {
            if (p.Leads == null)
            {
                return;
            }

            p.Leading = p.Leading ?? level.CreatureById<Mount>(p.Leads);
            if (p.Leading == null)
            {
                return;
            }

            if (p.Leading.Ridden)
            {
                //--- Ahead of it, he goes on ahead at a jog to the column, off the street and gone, never under its hooves.
                int on = p.Leading.Way;
                p.Leads = null;
                p.GoTo = on > 0 ? maxX + 2000.0f : minX - 2000.0f;
                p.GoPace = 300.0f;
                Trace("a man lets go of the horse at " + (int)p.X);
                return;
            }

            int way = p.Leading.Way;
            //--- Aimed ahead of the head by as much as a walker sent somewhere falls behind at the horse's pace (Sent, the ease to it).
            p.GoTo = p.Leading.Head + (way * (24.0f + (p.Leading.Pace * 0.45f)));
            p.GoPace = 400.0f;
            if (Math.Abs(p.GoTo - p.X) < 6.0f)
            {
                p.Facing = way;
            }

            float k = p.S / 0.5f;
            p.Leading.HoldRein(new Vector2(p.X - (way * 10.0f * k), Ground(p.X) - p.Back - p.Raise - (76.0f * k)));
        }

        private float Sent(Person p)
        {
            //--- Sent off the street: once out of sight he is where he was going, beyond anything seen.
            bool offStreet = p.Leads == null && (p.GoTo > maxX + 300.0f || p.GoTo < minX - 300.0f);
            if (offStreet && Unseen(p.X))
            {
                p.X = p.GoTo;
            }

            float off = p.GoTo - p.X;
            if (Math.Abs(off) < 6.0f)
            {
                return 0.0f;
            }

            p.Facing = off > 0.0f ? 1 : -1;
            float pace = p.GoPace > 0.0f ? p.GoPace : p.Cruise;
            return Math.Min(pace, Math.Abs(off) * 2.5f);
        }

        /// <summary>A carriage coming at it in its lane: a step back or forward out of the lane, to the nearer side.</summary>
        private void MakeWay(Person p)
        {
            foreach (Vehicle v in vehicles)
            {
                if (v.Speed < 5.0f || Math.Abs(v.Back - p.Back) > 34.0f)
                {
                    continue;
                }
                float toward = (p.X - Nose(v)) * v.Way;
                float behind = (p.X - Tailboard(v)) * v.Way;
                if (toward < 220.0f && behind > -20.0f)
                {
                    p.BackWant = p.Back >= v.Back ? v.Back + 56.0f : v.Back - 56.0f;
                }
            }
        }

        /// <summary>Seeing him: the glad stop and wave, the curious point him out first, the busy look up and hurry on, the cold turn their backs.</summary>
        private void Knows(Person p, float dx)
        {
            p.Greeted = true;
            int toward = dx > 0.0f ? 1 : -1;
            if (p.Fixed)
            {
                p.Facing = toward;
                return;
            }
            if (p.Escort > 0.0f)
            {
                //--- The mayor and the council: behind him at their own distance, keeping to the near side of the road.
                p.Mind = Mind.Follow;
                p.Clock = 0.0f;
                p.Gap = p.Escort;
                p.BackWant = MathHelper.Clamp(p.Back, 16.0f, road[1]);
                Trace("walks with him at " + (int)p.X);
                return;
            }
            if (p.Salutes)
            {
                p.Facing = toward;
                Halt(p, Mind.Salute, 1.0f);
                Trace("an old soldier salutes him at " + (int)p.X);
                return;
            }
            if (p.Temper == Temper.Cold && !p.Stays)
            {
                p.Facing = -toward;
                Halt(p, Mind.Walk, Range(8.0f, 14.0f));
                p.Glance = 0.8f;
                Trace("turns his back on him at " + (int)p.X);
                return;
            }

            if (p.Temper == Temper.Busy && p.Mind == Mind.Walk && !p.Told)
            {
                p.Glance = Range(0.8f, 1.6f);
                return;
            }

            p.Facing = toward;
            if (p.Temper == Temper.Curious && !p.Stays && p.Mind != Mind.Talk)
            {
                Halt(p, Mind.Point, Range(1.2f, 2.0f));
                Tell(p, 170.0f, 1.0f);
                Trace("points him out at " + (int)p.X);
                return;
            }

            if (p.Zeal > 0.3f || p.Told)
            {
                Halt(p, Mind.Cheer, Range(1.8f, 4.5f) * (0.6f + p.Zeal));
                p.Waving = 0.0f;
                Tell(p, 150.0f, 0.3f);
            }
            else if (p.Mind == Mind.Walk || p.Mind == Mind.Gather)
            {
                Halt(p, Mind.Look, Range(1.0f, 2.5f));
            }
        }

        /// <summary>Word of him passed to those near who have not seen him: they turn, go to the kerb and along toward him, and wait there.</summary>
        private void Tell(Person p, float within, float chance)
        {
            foreach (Person o in people)
            {
                if (o == p || o.Told || o.Greeted || o.Child || Math.Abs(o.X - p.X) > within || Math.Abs(o.Back - p.Back) > 90.0f || rnd.NextDouble() > chance)
                {
                    continue;
                }
                if (o.Mind != Mind.Walk && o.Mind != Mind.Stand && o.Mind != Mind.Talk && o.Mind != Mind.Look)
                {
                    continue;
                }

                o.Told = true;
                if (o.Temper == Temper.Cold || o.Stays)
                {
                    o.Facing = hx > o.X ? 1 : -1;
                    continue;
                }
                if (o.Partner != null)
                {
                    o.Partner.Partner = null;
                    o.Partner = null;
                }
                o.Speaking = false;
                o.Party = 0;
                Halt(o, Mind.Gather, Range(6.0f, 10.0f));
                o.BackWant = o.Back < 0.0f ? near[1] : pavement[0];
            }
        }

        /// <summary>The way to face x: turned only when x is more than `slack` off its middle, so someone level with him never spins on the spot.</summary>
        private static int Toward(Person p, float x, float slack = 40.0f)
        {
            float d = x - p.X;
            return Math.Abs(d) <= slack ? p.Facing : d > 0.0f ? 1 : -1;
        }

        /// <summary>Seconds a body takes to come round, long enough to be seen square on half way.</summary>
        private const float TurnSeconds = 0.45f;

        /// <summary>A picture its figure has, or none: a figure drawn before the front and back views were has only its profile.</summary>
        private Texture2D LoadIf(string name)
        {
            try
            {
                return Load(name);
            }
            catch (Exception)
            {
                return null;
            }
        }

        /// <summary>Its turn: once it has wanted the other way a moment it comes round, drawn narrowing to its edge and widening again.</summary>
        private static void TurnBody(Person p, float elapsed)
        {
            if (p.Turned == 0)
            {
                p.Turned = p.Facing;
                p.Turn = new Turning(p.Facing, TurnSeconds, 0.5f, p.Slot);
            }
            p.SinceTurn += elapsed;
            if (p.Facing != p.Turned)
            {
                //--- One standing about does not come round again within a second of its last turn.
                p.TurnWait += elapsed;
                bool walking = p.Speed > 20.0f;
                if (p.TurnWait > (walking ? 0.1f : 0.28f) && (walking || p.SinceTurn > 1.0f))
                {
                    //--- Round by its front, most often, or by its back; a turn caught half way goes back the way it came (Turning).
                    p.Turned = p.Facing;
                    p.TurnWait = 0.0f;
                    p.SinceTurn = 0.0f;
                }
            }
            else
            {
                p.TurnWait = 0.0f;
            }
            p.Turn.Face(p.Turned);
            p.Turn.Step(elapsed);
            p.Spin = p.Turn.Spin(0.0f);
            p.Through = p.Turn.Through;
            p.Show = (float)Math.Cos(p.Spin);
        }

        /// <summary>Ground covered a radian of the walk cycle, two steps to the cycle.</summary>
        private float Stride(Person p)
        {
            return StepLength(p) / MathHelper.Pi;
        }

        /// <summary>Its leg, hip to sole, in the world.</summary>
        private float Leg(Person p)
        {
            RigFile r = p.Woman ? womanRig : manRig;
            if (r == null)
            {
                return 87.0f * p.S / 0.5f;
            }
            float t = p.S / r.Number("Density", 1.0f);
            return p.Woman ? r.Number("HipHeight", 250.0f) * t : (r.From("Thigh", "KneeAt").Length() + r.From("Shin", "SoleAt").Length()) * t;
        }

        /// <summary>One step at its pace: its cadence held, the step shortening as it slows and lengthening as it hurries, within reason.</summary>
        private float StepLength(Person p)
        {
            float leg = Leg(p);
            return MathHelper.Clamp(p.Speed / p.Cadence, 0.35f * leg, 1.1f * leg);
        }

        /// <summary>How far a leg swings either way at its step, so the planted foot holds the ground.</summary>
        private float LegSwing(Person p)
        {
            return (float)Math.Asin(MathHelper.Clamp(StepLength(p) / (2.0f * Leg(p)), 0.0f, 0.55f)) * MathHelper.Clamp(p.Speed / 40.0f, 0.0f, 1.0f);
        }

        /// <summary>The band of depth he is in: the pavement, the road, or the near side.</summary>
        private float[] BandOf(float back)
        {
            return back < 0.0f ? near : back > (road[1] + pavement[0]) * 0.5f ? pavement : road;
        }

        /// <summary>The next thing a walker does: talk with someone met, look at a shop front, cross the street, stop a while, or turn back.</summary>
        private void Wander(Person p)
        {
            p.Clock = 0.0f;
            p.Next = Range(3.0f, 9.0f);
            double roll = rnd.NextDouble();
            Person met = p.Talked > 10.0f && !p.Stays ? Meeting(p) : null;
            Person talking = p.Talked > 10.0f && !p.Stays && !p.Child ? Talking(p) : null;
            if (talking != null && roll < 0.5)
            {
                //--- Two talking: a third who knows them stops and joins in.
                Halt(p, Mind.Talk, Math.Max(2.0f, talking.Next - talking.Clock));
                p.Partner = talking;
                p.Party = talking.Party = 3;
                if (talking.Partner != null)
                {
                    talking.Partner.Party = 3;
                }
                p.Facing = talking.X > p.X ? 1 : -1;
                p.BackWant = MathHelper.Clamp(talking.Back + 16.0f, BandOf(p.Back)[0], BandOf(p.Back)[1]);
                Trace("joins two talking at " + (int)p.X);
            }
            else if (met != null && roll < 0.7)
            {
                Halt(p, Mind.Talk, Range(4.0f, 10.0f));
                Halt(met, Mind.Talk, p.Next);
                p.Partner = met;
                met.Partner = p;
                p.Party = met.Party = 2;
                p.Facing = met.X > p.X ? 1 : -1;
                met.Facing = -p.Facing;
                met.BackWant = met.Back;
                Trace("stops to talk at " + (int)p.X);
            }
            else if (roll < 0.16 && p.Back > road[1])
            {
                Halt(p, Mind.Look, Range(2.0f, 5.0f));
            }
            else if (roll < 0.3 && !p.Child)
            {
                //--- Across the street, at the kerb first if a carriage is coming.
                p.BackWant = p.Back > road[1] * 0.5f ? Range(near[0], near[1]) : Range(pavement[0], pavement[1]);
                if (CarComing(p))
                {
                    Halt(p, Mind.Wait, 30.0f);
                    Trace("waits at the kerb at " + (int)p.X);
                }
                else
                {
                    p.Mind = Mind.Cross;
                }
            }
            else if (roll < 0.38)
            {
                Halt(p, Mind.Stand, Range(2.0f, 6.0f));
            }
            else if (roll < 0.44)
            {
                p.Facing = -p.Facing;
            }
            else
            {
                //--- Drifting across his band a little, as people do.
                float[] band = BandOf(p.Back);
                p.BackWant = MathHelper.Clamp(p.Back + Range(-12.0f, 12.0f), band[0], band[1]);
            }
        }

        /// <summary>Someone coming the other way near enough to stop and talk with.</summary>
        private Person Meeting(Person p)
        {
            foreach (Person o in people)
            {
                if (o != p && o.Mind == Mind.Walk && o.Facing == -p.Facing && !o.Stays && o.Talked > 10.0f && Math.Abs(o.Back - p.Back) < 26.0f)
                {
                    float ahead = (o.X - p.X) * p.Facing;
                    if (ahead > 30.0f && ahead < 90.0f)
                    {
                        return o;
                    }
                }
            }
            return null;
        }

        /// <summary>Two stopped talking just ahead, on his side of the street, with room for a third.</summary>
        private Person Talking(Person p)
        {
            foreach (Person o in people)
            {
                if (o != p && o.Mind == Mind.Talk && o.Party == 2 && o.Partner != null && Math.Abs(o.Back - p.Back) < 30.0f)
                {
                    float ahead = (o.X - p.X) * p.Facing;
                    if (ahead > 24.0f && ahead < 70.0f)
                    {
                        return o;
                    }
                }
            }
            return null;
        }

        private Person Nearest(Person p, float within)
        {
            Person best = null;
            float d = within;
            foreach (Person o in people)
            {
                if (o != p && Math.Abs(o.X - p.X) < d && o.Mind == Mind.Walk)
                {
                    d = Math.Abs(o.X - p.X);
                    best = o;
                }
            }
            return best;
        }

        /// <summary>The pace a walker can keep: slowed behind who goes slower its way, stepped aside from who comes the other way.</summary>
        private float Yield(Person p, float want)
        {
            foreach (Person o in people)
            {
                if (o == p || Math.Abs(o.Back - p.Back) > 15.0f)
                {
                    continue;
                }

                float ahead = (o.X - p.X) * p.Facing;
                if (ahead <= 0.0f || ahead > 70.0f)
                {
                    continue;
                }

                bool moving = o.Speed > 5.0f;
                if (moving && o.Facing == -p.Facing)
                {
                    //--- Each keeps to his right: going east, a step further back; going west, a step nearer.
                    float[] band = BandOf(p.Back);
                    p.BackWant = MathHelper.Clamp(p.Back + (p.Facing * 16.0f), band[0], band[1]);
                }
                else if (ahead < 44.0f)
                {
                    want = Math.Min(want, moving ? o.Speed * (ahead / 44.0f) : 0.0f);
                    if (!moving || p.Mind == Mind.Follow)
                    {
                        //--- Round someone stopped.
                        float[] band = BandOf(p.Back);
                        float side = p.Back + (p.Slot % 2 == 0 ? 20.0f : -20.0f);
                        p.BackWant = MathHelper.Clamp(side, band[0], band[1]);
                    }
                }
            }

            //--- Never into a carriage's path: a walker in the road stops for one bearing down on him.
            foreach (Vehicle v in vehicles)
            {
                if (Math.Abs(v.Back - p.Back) < 26.0f && v.Speed > 5.0f)
                {
                    float toward = (p.X - Nose(v)) * v.Way;
                    if (toward > -20.0f && toward < 160.0f)
                    {
                        float[] band = BandOf(p.Back);
                        p.BackWant = p.Back > v.Back ? Math.Min(band[1], v.Back + 40.0f) : Math.Max(band[0], v.Back - 40.0f);
                    }
                }
            }
            return want;
        }

        /// <summary>A carriage coming that would reach where he crosses before he is over.</summary>
        private bool CarComing(Person p)
        {
            foreach (Vehicle v in vehicles)
            {
                if (v.Parked || v.Speed < 5.0f)
                {
                    continue;
                }
                float toward = (p.X - Nose(v)) * v.Way;
                if (toward > -60.0f && toward < 420.0f)
                {
                    return true;
                }
            }
            return false;
        }

        /// <summary>Off the street at one end, out of sight: in again at the other, dressed anew.</summary>
        private void Comes(Person p)
        {
            if (p.Mind == Mind.Follow || p.Stays || walled)
            {
                return;
            }
            bool gone = (p.X < minX - 300.0f && p.Facing < 0) || (p.X > maxX + 300.0f && p.Facing > 0);
            if (!gone || !Unseen(p.X))
            {
                return;
            }
            float x = p.Facing > 0 ? minX - 280.0f : maxX + 280.0f;
            if (!Unseen(x))
            {
                return;
            }
            p.X = x;
            p.Greeted = false;
            p.Told = false;
            p.Party = 0;
            Clothe(p, women.Count > 0 && (men.Count == 0 || rnd.NextDouble() < 0.42), null);
            p.Mind = Mind.Walk;
            p.Clock = 0.0f;
            p.Next = Range(3.0f, 10.0f);
        }

        //--- The body ------------------------------------------------------------------------------------------------------------------

        /// <summary>Its arms, head and lean for what it is doing: swinging at a walk, at rest, making its points, waving to him.</summary>
        private void Pose(Person p, float elapsed)
        {
            TurnBody(p, elapsed);
            p.Breath += elapsed * MathHelper.TwoPi / 3.8f;
            p.Beat += elapsed * p.Quick * (1.0f + (0.22f * (float)Math.Sin((time * 0.37f) + (p.Slot * 1.7f))));
            float pace = MathHelper.Clamp(p.Speed / 120.0f, 0.0f, 1.0f);
            float swing = MathHelper.Clamp(p.Speed / 40.0f, 0.0f, 1.0f) * (0.32f + (0.3f * pace)) * p.SwingK;
            float s = (float)Math.Sin(p.Phase);
            float upper = swing * s, fore = -0.22f - (0.25f * pace) - (0.15f * Math.Max(0.0f, -s));
            float farUpper = -swing * s, farFore = -0.22f - (0.25f * pace) - (0.15f * Math.Max(0.0f, s));
            float head = 0.02f * (float)Math.Sin(time * 0.5f + p.Slot);
            float lean = 0.03f * pace + (0.006f * (float)Math.Sin(p.Breath));
            float hz = 2.2f;

            bool shout = false;
            if (Greets(p, ref upper, ref fore, ref farUpper, ref farFore, ref head, ref lean, ref hz, ref shout))
            {
            }
            else if (p.Mind == Mind.Point)
            {
                //--- The near arm straight out at him, the head up.
                upper = -1.5f;
                fore = -0.05f;
                head = -0.06f;
                lean = 0.03f;
                hz = 3.0f;
                shout = (p.Beat * 1.3f + p.Slot) % 2.0f < 0.7f;
            }
            else if (p.Mind == Mind.Reach)
            {
                //--- A hand held out to his, shaken when it is there.
                upper = -1.25f;
                fore = -0.2f + (still > 0.6f ? 0.12f * (float)Math.Sin(p.Beat * 13.0f) : 0.0f);
                head = 0.05f;
                lean = 0.06f;
                hz = 3.0f;
                shout = (p.Beat * 0.9f + p.Slot) % 2.0f < 0.6f;
            }
            else if (p.Mind == Mind.Gather)
            {
                head = -0.08f;
            }
            else if (p.Mind == Mind.Salute)
            {
                //--- Stiff, the hand flat at the brim, the head up; a tremor in the old arm.
                upper = -1.3f;
                fore = -2.25f + (0.03f * (float)Math.Sin(p.Beat * 17.0f));
                head = -0.05f;
                lean = -0.02f;
                hz = 3.4f;
            }
            else if (p.Mind == Mind.Cheer && p.Zeal < 0.55f && p.Holds == Holding.None)
            {
                //--- The quieter ones: a man touches the brim of his hat to him and bows his head, a woman puts a hand to her breast.
                upper = p.Woman ? -0.45f : -1.35f;
                fore = p.Woman ? -1.75f : -1.95f;
                head = 0.1f * Math.Min(1.0f, p.Waving * 2.0f);
                lean = 0.02f;
                hz = 2.4f;
            }
            else if (p.Mind == Mind.Cheer || ((p.Mind == Mind.Follow) && p.Waving > 0.0f))
            {
                //--- An arm high over the head, the hand going to and fro; a flag waved with the whole arm.
                float wave = p.WaveK * (float)Math.Sin(p.Beat * (p.Holds == Holding.Flag ? 5.0f : 9.0f));
                upper = -2.55f + (p.Holds == Holding.Flag ? 0.35f * wave : 0.0f);
                fore = p.Holds == Holding.Flag ? -0.2f : -0.35f + (0.4f * wave);
                head = -0.1f;
                lean = -0.03f;
                hz = 3.2f;
                if (p.Zeal > 0.85f && p.Holds == Holding.None)
                {
                    farUpper = -2.4f;
                    farFore = -0.3f - (0.4f * wave);
                }
                if (p.Holds == Holding.Parasol)
                {
                    //--- Her parasol lifted high and shaken at him.
                    farUpper = -2.35f + (0.25f * wave);
                    farFore = -0.25f;
                }
                //--- Viva in bursts, the mouth open on each.
                shout = (p.Beat * 1.6f + (p.Slot * 0.37f)) % 1.4f < 0.55f;
            }
            else if (p.Mind == Mind.Talk || (p.Stays && p.Speaking))
            {
                if (p.Speaking)
                {
                    if (p.BeatIn <= 0.0f)
                    {
                        p.UpperWant = Range(-0.6f, -0.1f);
                        p.ForeWant = Range(-1.4f, -0.7f);
                        p.BeatIn = Range(0.3f, 0.9f) / p.Quick;
                    }
                    upper = p.UpperWant;
                    fore = p.ForeWant;
                    head = 0.04f * (float)Math.Sin(p.Beat * 6.0f + p.Slot);
                    shout = Math.Sin((p.Beat * 11.0f) + p.Slot) > 0.35;
                }
                else
                {
                    head = 0.06f * Math.Max(0.0f, (float)Math.Sin(p.Beat * 2.2f + p.Slot));
                }
            }
            else if (p.Mind == Mind.Look || p.Glance > 0.0f)
            {
                head = -0.12f;
            }

            p.Shouting = shout;
            if (p.Holds == Holding.Parasol && p.Mind != Mind.Cheer)
            {
                //--- The parasol held up over her by the far hand.
                farUpper = -0.9f;
                farFore = -1.5f;
            }
            else if (p.Holds == Holding.Flag && p.Mind != Mind.Cheer && !(p.Mind == Mind.Follow && p.Waving > 0.0f))
            {
                //--- A flag at the shoulder; a portrait on its pole held up before him, over the heads.
                bool high = flags.Count > 0 && flags[p.Flag % flags.Count].Rig.Number("High", 0.0f) > 0.0f;
                upper = high ? -0.95f + (0.06f * s) : -0.25f + (0.1f * s);
                fore = high ? -0.95f : -1.1f;
            }

            float quick = MathHelper.Lerp(1.0f, p.Quick, 0.6f);
            hz *= quick;
            p.Upper.Step(upper, hz, 0.7f, elapsed);
            p.Fore.Step(fore, hz * 1.1f, 0.7f, elapsed);
            p.FarUpper.Step(farUpper, 2.0f * quick, 0.8f, elapsed);
            p.FarFore.Step(farFore, 2.2f * quick, 0.8f, elapsed);
            p.HeadTurn.Step(head, 1.6f, 0.8f, elapsed);
            p.Lean.Step(lean, 1.2f, 0.9f, elapsed);
            p.HoldTurn.Step(p.Mind == Mind.Cheer ? 0.3f * (float)Math.Sin(p.Beat * 5.0f) : 0.04f * s, 3.0f, 0.6f, elapsed);
        }

        private void DrawPart(SpriteBatch batch, Texture2D texture, Vector2 origin, Vector2 world, float angle, float layer, Color ink, int facing, float scale, float stretchY = 1.0f, float narrow = 1.0f)
        {
            Vector2 size = new Vector2(scale * narrow, scale * stretchY);
            if (facing > 0)
            {
                batch.Draw(texture, world, null, ink, angle, origin, size, SpriteEffects.None, layer);
            }
            else
            {
                batch.Draw(texture, world, null, ink, -angle, new Vector2(texture.Width - origin.X, origin.Y), size, SpriteEffects.FlipHorizontally, layer);
            }
        }

        private void DrawPerson(SpriteBatch batch, Person p, float layer)
        {
            if (p.Sits > 0.0f)
            {
                DrawBody(batch, p, new Vector2(p.X, Ground(p.X) - p.Back - p.Sits), layer, true, Color.White);
                return;
            }
            DrawBody(batch, p, new Vector2(p.X, Ground(p.X) - p.Back - p.Raise), layer, false, Color.White);
        }

        /// <summary>A body standing (its feet at `feet`) or seated (its hip at `feet`): legs from the hip, torso, head, arms, what it holds.
        /// Its parts lie their own steps behind layer times spread; those nearer than split (his near arm) behind `near` instead.</summary>
        private void DrawBody(SpriteBatch batch, Person p, Vector2 feet, float layer, bool seated, Color ink, float spread = 1.0f,
                              float split = float.NegativeInfinity, float near = 0.0f)
        {
            float D(float step) { return (step < split ? near : layer) + (step * spread); }
            RigFile r = p.Woman ? womanRig : manRig;
            if (r == null || p.Torso == null)
            {
                return;
            }

            float s = p.S;
            //--- The parts are drawn Density times the size seen (his pen, 2026-12-01): their own pixels are printed at t.
            float t = s / r.Number("Density", 1.0f);
            if (p.Turned == 0)
            {
                TurnBody(p, 0.0f);
            }
            //--- Turning, it goes round an upright axis (Fabio, 2026-12-02: "more realistic and more 3D"): what lies along its way is drawn
            //--- cos(Spin) as wide, the near and far limbs part to either side by sin(Spin), and past three quarters round the torso and head
            //--- are their front or back pictures. c is how far it faces east, sn how far it faces the view (its back the view when negative).
            float c = (float)Math.Cos(p.Spin), sn = (float)Math.Sin(p.Spin) * p.Through;
            float ac = Math.Abs(c), asn = Math.Abs(sn);
            int f = c >= 0.0f ? 1 : -1;
            bool square = asn > ac && p.TorsoFront != null && p.TorsoBack != null;
            float body = 0.55f + (0.45f * (square ? asn : ac));
            Color far = Color.Lerp(ink, Color.Black, 0.28f * ac);
            //--- Its shoulders, hips and feet either side of its middle: the near ones on the view's side of it (lat f), the far ones the other.
            float shoulderW = 20.0f * s, hipW = 9.0f * s, footW = 7.0f * s;
            Vector2 W(Vector2 local, float lat = 0.0f) { return new Vector2(feet.X + (local.X * c) - (lat * sn), feet.Y + local.Y); }
            void Part(Texture2D texture, Vector2 origin, Vector2 world, float angle, float d, Color tint, float scale, float stretchY = 1.0f)
            {
                //--- A limb swung along its way is seen foreshortened as the body turns: its angle and length as they fall on the picture.
                float sa = (float)Math.Sin(angle) * ac, ca = (float)Math.Cos(angle);
                DrawPart(batch, texture, origin, world, (float)Math.Atan2(sa, ca), d, tint, f, scale, stretchY * (float)Math.Sqrt((sa * sa) + (ca * ca)), 1.0f);
            }
            void Trunk(Texture2D texture, Vector2 origin, Vector2 world, float angle, float d, float scale, float stretchY = 1.0f)
            {
                DrawPart(batch, texture, origin, world, angle * (square ? 1.0f : ac), d, ink, f, scale, stretchY, body);
            }

            //--- The legs, each turned at the hip and bent at the knee by the walk, the far one half a cycle on; the hip held so the lower foot is on the ground.
            float swing = LegSwing(p);
            //--- The knee folds on the leg swinging through, a real walk's 50 to 60 degrees, whatever the step.
            float fold = MathHelper.Clamp(p.Speed / 40.0f, 0.0f, 1.0f) * MathHelper.Lerp(0.75f, 1.0f, MathHelper.Clamp(p.Speed / 160.0f, 0.0f, 1.0f));
            float hipHeight = r.Number("HipHeight", 174.0f) * t;
            Vector2 hip;
            float thighLen = 0.0f, shinLen = 0.0f;
            float[] thigh = new float[2], knee = new float[2];
            if (!p.Woman)
            {
                thighLen = r.From("Thigh", "KneeAt").Length() * t;
                shinLen = r.From("Shin", "SoleAt").Length() * t;
            }

            if (seated)
            {
                hip = Vector2.Zero;
                thigh[0] = thigh[1] = -1.45f;
                knee[0] = knee[1] = 1.35f;
            }
            else
            {
                float lowest = 0.0f;
                for (int k = 0; k < 2; k++)
                {
                    float ph = p.Phase + (k * MathHelper.Pi);
                    thigh[k] = -swing * (float)Math.Sin(ph);
                    knee[k] = fold * (float)Math.Pow(Math.Max(0.0, Math.Cos(ph)), 1.5);
                    float reach = (thighLen * (float)Math.Cos(thigh[k])) + (shinLen * (float)Math.Cos(thigh[k] + knee[k]));
                    lowest = Math.Max(lowest, reach);
                }
                float bob = p.Woman ? 2.0f * s * Math.Abs((float)Math.Sin(p.Phase)) * Math.Min(1.0f, swing * 3.0f) : 0.0f;
                hip = new Vector2(0.0f, -(p.Woman ? hipHeight - bob : lowest));
            }

            float lean = p.Lean.Value + (seated ? -0.04f : 0.0f);
            float breathe = 1.0f + (0.008f * (float)Math.Sin(p.Breath));
            Vector2 OnTorso(string point) { Vector2 v = r.From("Torso", point) * t; return hip + Turn(new Vector2(v.X, v.Y * breathe), lean); }
            Vector2 neck = OnTorso("NeckAt");
            Vector2 shoulder = OnTorso("ShoulderAt");
            Vector2 farShoulder = OnTorso("FarShoulderAt");
            Vector2 ElbowOf(Vector2 sh, float upper) { return sh + Turn(r.From("Arm", "ElbowAt") * t, upper); }
            Vector2 HandOf(Vector2 elbow, float angle) { return elbow + Turn(r.From("Forearm", "HandAt") * t, angle); }

            //--- Back to front: the far arm, the far leg (or foot), the near leg, the skirt, the torso, the head, the near arm, what it holds.
            float fu = lean + p.FarUpper.Value, ff = fu + p.FarFore.Value;
            Vector2 farElbow = ElbowOf(farShoulder, fu);
            Part(p.Forearm, r["Forearm", "Origin"], W(farElbow, -f * shoulderW), ff, D(0.0000045f), far, t);
            Part(p.Arm, r["Arm", "Origin"], W(farShoulder, -f * shoulderW), fu, D(0.000004f), far, t);
            if (p.Holds == Holding.Parasol && parasol != null)
            {
                Vector2 hand = HandOf(farElbow, ff);
                Part(parasol, parasolRig["Parasol", "Origin"], W(hand, -f * shoulderW), 0.12f + p.HoldTurn.Value, D(-0.0000005f), ink, s * 1.1f / parasolRig.Number("Density", 1.0f));
            }

            if (p.Woman)
            {
                //--- Her shoes showing at the hem by turns as she steps.
                for (int k = 1; k >= 0; k--)
                {
                    float ph = p.Phase + (k * MathHelper.Pi);
                    float step = seated ? 0.0f : Math.Min(0.2f * StepLength(p), 22.0f * s) * (float)Math.Sin(ph) * Math.Min(1.0f, swing * 3.0f);
                    float lift = seated ? 0.0f : 5.0f * s * Math.Max(0.0f, (float)Math.Cos(ph)) * Math.Min(1.0f, swing * 3.0f);
                    Vector2 at = seated ? hip + new Vector2(30.0f * s, 160.0f * s) : new Vector2(step, -lift);
                    Part(p.Foot, r["Foot", "Origin"], W(at, (k == 1 ? -f : f) * footW), 0.0f, D(0.0000035f - (k == 0 ? 0.0000005f : 0.0f)), k == 1 ? far : ink, t);
                }
                float sway = seated ? 0.0f : 0.035f * (float)Math.Sin(p.Phase * 2.0f) * Math.Min(1.0f, swing * 3.0f);
                if (!seated)
                {
                    Trunk(p.Skirt, r["Skirt", "Origin"], W(hip + new Vector2(0.0f, -6.0f * s)), sway + (lean * 0.3f), D(0.0000025f), t);
                }
            }
            else
            {
                for (int k = 1; k >= 0; k--)
                {
                    Color tint = k == 1 ? far : ink;
                    float d = k == 1 ? 0.0000035f : 0.000003f;
                    Vector2 kneeAt = hip + Turn(r.From("Thigh", "KneeAt") * t, thigh[k]);
                    float lat = (k == 1 ? -f : f) * hipW;
                    Part(p.Thigh, r["Thigh", "Origin"], W(hip, lat), thigh[k], D(d), tint, t);
                    Part(p.Shin, r["Shin", "Origin"], W(kneeAt, lat), thigh[k] + knee[k], D(d + 0.0000002f), tint, t);
                }
            }

            Texture2D torso = square ? (sn > 0.0f ? p.TorsoFront : p.TorsoBack) : p.Torso;
            Texture2D head = p.Shouting && p.HeadShout != null ? p.HeadShout : p.Head;
            //--- The head comes round a little ahead of the body: its own front or back picture and its own way.
            float headSpin = p.Turn != null ? p.Turn.Spin(1.0f) : p.Spin;
            float hc = (float)Math.Cos(headSpin), hsn = (float)Math.Sin(headSpin) * p.Through;
            bool headSquare = Math.Abs(hsn) > Math.Abs(hc) && p.HeadFront != null && p.HeadBack != null;
            if (headSquare)
            {
                head = hsn < 0.0f ? p.HeadBack : p.Shouting && p.HeadShoutFront != null ? p.HeadShoutFront : p.HeadFront;
            }
            Trunk(torso, r["Torso", "Origin"], W(hip), lean, D(0.000002f), t, breathe);
            DrawPart(batch, head, r["Head", "Origin"], W(neck), (lean + p.HeadTurn.Value) * (headSquare ? 1.0f : Math.Abs(hc)), D(0.0000015f), ink, hc >= 0.0f ? 1 : -1, t,
                     1.0f, 0.55f + (0.45f * (headSquare ? Math.Abs(hsn) : Math.Abs(hc))));

            float nu = lean + p.Upper.Value, nf = nu + p.Fore.Value;
            Vector2 elbow = ElbowOf(shoulder, nu);
            Part(p.Forearm, r["Forearm", "Origin"], W(elbow, f * shoulderW), nf, D(0.000001f), ink, t);
            Part(p.Arm, r["Arm", "Origin"], W(shoulder, f * shoulderW), nu, D(0.0000005f), ink, t);

            if (p.Instrument != null)
            {
                //--- A horn or a güiro in the near hand; a drum hung before the hip on its sling.
                RigFile ir = p.Instrument.Rig;
                bool drum = p.PlayKind == "drum";
                Vector2 at = drum ? hip + new Vector2(ir.Number("Hang.X", 8.0f) * s / 0.5f, ir.Number("Hang.Y", 4.0f) * s / 0.5f) : HandOf(elbow, nf);
                Part(p.Instrument.Picture, ir["Flag", "Origin"], W(at, f * shoulderW), ir.Number("Angle", 0.0f) + (drum ? 0.0f : p.HoldTurn.Value), D(drum ? 0.0000012f : -0.0000002f),
                     ink, s / ir.Number("Density", 1.0f));
            }

            if (p.Holds == Holding.Flag && flags.Count > 0)
            {
                FlagPicture held = flags[p.Flag % flags.Count];
                Vector2 hand = HandOf(elbow, nf);
                Part(held.Picture, held.Rig["Flag", "Origin"], W(hand, f * shoulderW), p.HoldTurn.Value, D(0.0f), ink, s / held.Rig.Number("Density", 1.0f));
            }

            if (!seated && Game2x4.DropShadow != null)
            {
                Texture2D blot = Game2x4.DropShadow;
                Vector2 size = new Vector2(56.0f * s / blot.Width, 9.0f * s / blot.Height);
                batch.Draw(blot, feet, null, Color.Black * 0.32f, 0.0f, new Vector2(blot.Width * 0.5f, blot.Height * 0.5f), size, SpriteEffects.None, D(0.0000048f));
            }
        }
    }
}
