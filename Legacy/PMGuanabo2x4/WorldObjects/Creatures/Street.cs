using System;
using System.Collections.Generic;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Models;
using PMGuanabo2x4.Sprites;

namespace PMGuanabo2x4.Creatures
{
    /// <summary>
    /// A city street alive (L13, Havana on 24 February 1899, 2026-12-01): its passers-by and its carriages, one mind so each sees the others.
    /// People are dressed from the Wardrobe's figures (tools/ballpen/havana_people.py), one's head on another's coat, so none are alike; they
    /// walk the pavement under the houses and the near side of the street, keep to the right of who comes the other way and slow behind who goes
    /// slower, stop to talk with someone they meet, look at a shop front, wait at the kerb for a carriage to pass and cross the road. Carriages
    /// (havana_vehicles.py) keep their lane, slow behind each other and stop for anyone crossing. When Gómez comes they know him: they stop and
    /// wave, a flag goes up, the coachmen lift a hand; the boldest fall in behind him, and those in his way stand aside. Off either end of the
    /// view they come round again from the other, dressed anew. Harmless and never in his way: no body to stop him or to kick.
    /// Behind his line they are drawn with the world; on the near side of it (Back below zero), after the ground's near lip, over him.
    /// </summary>
    public sealed partial class Street : Creature
    {
        private readonly Random rnd;
        private readonly List<Person> people = new List<Person>();
        private readonly List<Vehicle> vehicles = new List<Vehicle>();
        private readonly List<string> men = new List<string>();
        private readonly List<string> women = new List<string>();
        private readonly HashSet<string> whole = new HashSet<string>();
        private readonly Dictionary<int, float> grounds = new Dictionary<int, float>();
        private readonly float minX, maxX;
        private readonly float[] pavement, road, near;
        private RigFile manRig, womanRig;
        private Texture2D parasol;
        private RigFile parasolRig;

        /// <summary>A flag or a portrait a person carries, with its rig: its grip, and High for one held up on its pole over the heads.</summary>
        private sealed class FlagPicture
        {
            public Texture2D Picture;
            public RigFile Rig;
        }

        //--- What its people may carry up: the first of Holds, and every one after the parasol.
        private readonly List<FlagPicture> flags = new List<FlagPicture>();

        //--- A threshold's Id: its people are kept to the outside of the line, gone from inside the building (L13's palace); or kept to the
        //--- inside of it, gone till he goes in (the palace's patio and gallery).
        private readonly string outside, inside;
        private bool sideGone;
        //--- A floor of its own, world y, or zero for the ground under each of them.
        private readonly float floor;
        //--- Inside a building: its people keep between its walls, turning back at them, and never leave to come round again.
        private readonly bool walled;
        private float time;
        private float hx, hxBefore;
        private int heading = 1;
        private float still;
        private int following;
        //--- The share of the men who carry a flag in this street.
        private readonly float flagShare;
        //--- Till when the crowd hails him anew, after the signal named in WakesOn (his balcony at the palace).
        private float hailUntil = -1.0f;

        //--- How near he comes before they know him; how near before those in his way stand aside.
        private const float Sees = 420.0f;
        private const float Makes = 150.0f;
        //--- The most that fall in behind him at once.
        private const int MostFollowing = 14;

        public Street(Level level, CreatureModel model)
            : base(level, model)
        {
            rnd = new Random((int)(Fnv(Id) & 0x7FFFFFFF));
            minX = model.MinX;
            maxX = model.MaxX > model.MinX ? model.MaxX : model.MinX + 3200.0f;
            pavement = model.Pavement ?? new[] { 150.0f, 200.0f };
            road = model.Road ?? new[] { 50.0f, 140.0f };
            near = model.Near ?? new[] { -50.0f, -18.0f };
            flagShare = model.Flags > 0.0f ? model.Flags : 0.03f;

            foreach (string prefix in model.Wardrobe ?? new List<string>())
            {
                RigFile rig = new RigFile(prefix);
                bool woman = rig.Name("Kind") == "woman";
                (woman ? women : men).Add(prefix);
                if (rig.Number("Whole", 0.0f) > 0.0f)
                {
                    whole.Add(prefix);
                }
                if (woman && womanRig == null)
                {
                    womanRig = rig;
                }
                else if (!woman && manRig == null)
                {
                    manRig = rig;
                }
            }

            if (model.Holds != null)
            {
                for (int i = 0; i < model.Holds.Count; i++)
                {
                    if (i == 1)
                    {
                        parasol = Load(model.Holds[1]);
                        parasolRig = new RigFile(model.Holds[1]);
                    }
                    else
                    {
                        flags.Add(new FlagPicture { Picture = Load(model.Holds[i]), Rig = new RigFile(model.Holds[i]) });
                    }
                }
            }
            outside = model.Outside;
            inside = outside == null ? model.Inside : null;
            floor = model.Floor;
            walled = inside != null;

            //--- The passers-by, spread along the street: most on the pavement, some on the near side, a few out in the road.
            for (int i = 0; i < model.Count; i++)
            {
                //--- No children in the crowd until they are drawn as children (Fabio, 2026-12-02: a grown man's clothes made small read as scary).
                Person p = Dress(null, false);
                p.X = Range(minX, maxX);
                double band = rnd.NextDouble();
                p.Back = p.BackWant = band < 0.62 ? Range(pavement[0], pavement[1]) : band < 0.88 ? Range(near[0], near[1]) : Range(road[0], road[1]);
                p.Facing = rnd.Next(2) == 0 ? 1 : -1;
                p.Mind = rnd.NextDouble() < 0.2 ? Mind.Stand : Mind.Walk;
                p.Next = Range(1.0f, 6.0f);
                people.Add(p);
            }

            foreach (PasserModel m in model.People ?? new List<PasserModel>())
            {
                Person p = Dress(m.Rig, m.Child);
                p.X = m.X;
                p.Back = p.BackWant = m.Back;
                p.Facing = m.FlipX ? -1 : 1;
                p.Stays = m.Stays;
                p.Calls = m.Calls;
                p.Salutes = m.Salutes;
                p.Offers = m.Offers;
                p.Sits = m.Sits;
                p.Leads = string.IsNullOrWhiteSpace(m.Leads) ? null : m.Leads;
                foreach (WalkModel w in m.Walks ?? new List<WalkModel>())
                {
                    Person who = p;
                    WalkModel walk = w;
                    if (level.Events.HasFired(walk.On))
                    {
                        who.X = walk.X;
                        continue;
                    }
                    level.Events.Subscribe(walk.On, () => { who.GoTo = walk.X; who.GoPace = walk.Pace; Trace("a man sent on " + walk.On + " walks to " + (int)walk.X); });
                }
                p.Raise = m.Declaims;
                p.Escort = m.Escorts;
                p.ThrowsAt = m.ThrowsAt;
                p.ThrowSignal = m.Signal;
                if (!string.IsNullOrWhiteSpace(m.Throws))
                {
                    p.ThrowPicture = Load(m.Throws);
                }
                if (!string.IsNullOrWhiteSpace(m.Plays))
                {
                    p.Instrument = new FlagPicture { Picture = Load(m.Plays), Rig = new RigFile(m.Plays) };
                    p.PlayKind = p.Instrument.Rig.Name("Plays") ?? "horn";
                    p.Holds = Holding.None;
                }
                p.Holds = m.Holds == "flag" && CanCarry(p) ? Holding.Flag : m.Holds == "parasol" && parasol != null ? Holding.Parasol : p.Holds;
                p.Mind = m.Stays ? Mind.Stand : Mind.Walk;
                p.Next = Range(1.0f, 6.0f);
                people.Add(p);
            }

            foreach (VehicleModel v in model.Vehicles ?? new List<VehicleModel>())
            {
                vehicles.Add(MakeVehicle(v));
            }

            if (!string.IsNullOrWhiteSpace(model.WakesOn))
            {
                level.Events.Subscribe(model.WakesOn, Hail);
            }

            Trace("dresses " + people.Count + " people and " + vehicles.Count + " carriages from " + (men.Count + women.Count) + " figures");
        }

        private static uint Fnv(string text)
        {
            uint h = 2166136261;
            foreach (char c in text ?? string.Empty)
            {
                h = (h ^ c) * 16777619;
            }
            return h;
        }

        private float Range(float a, float b)
        {
            return a + ((float)rnd.NextDouble() * (b - a));
        }

        private T Pick<T>(List<T> list)
        {
            return list[rnd.Next(list.Count)];
        }

        public override bool Present { get { return true; } }

        public override Rectangle Body { get { return Rectangle.Empty; } }

        public override bool Reached(Rectangle reach) { return false; }

        public override KickResult Kicked(int fromSide) { return KickResult.Missed; }

        public override Rectangle Bounds
        {
            get { return new Rectangle((int)minX - 1400, (int)Root.Y - 1600, (int)(maxX - minX) + 2800, 2400); }
        }

        /// <summary>The ground of his line at x, the street's people standing Back behind it; the street does not change, so it is asked once a column.</summary>
        private float Ground(float x)
        {
            if (floor > 0.0f)
            {
                return floor;
            }
            int key = (int)Math.Floor(x / 8.0f);
            if (!grounds.TryGetValue(key, out float y))
            {
                //--- Indoors, the floor at its own level: from higher up a stair or a gallery is found first (L13's palace stair).
                y = level.TerrainBelow(key * 8.0f, Root.Y - (walled ? 60.0f : 400.0f));
                y = y < float.MaxValue ? y : Root.Y;
                grounds[key] = y;
            }
            return y;
        }

        /// <summary>A stone knocked down near them: those near stop and look.</summary>
        public override void Hear(Vector2 at)
        {
            foreach (Person p in people)
            {
                if (Math.Abs(p.X - at.X) < 300.0f && p.Mind != Mind.Follow)
                {
                    p.Facing = at.X > p.X ? 1 : -1;
                    Halt(p, Mind.Look, Range(1.5f, 3.0f));
                }
            }
        }

        public override void Update(float elapsed, UserControlledSprite player)
        {
            if (elapsed <= 0.0f)
            {
                return;
            }

            time += elapsed;
            hxBefore = hx;
            hx = player.CollisionRectangle.Center.X;
            float moved = hx - hxBefore;
            if (Math.Abs(moved) > 0.3f && time > 0.1f)
            {
                heading = moved > 0.0f ? 1 : -1;
                still = 0.0f;
            }
            else
            {
                still += elapsed;
            }

            following = 0;
            foreach (Person p in people)
            {
                if (p.Mind == Mind.Follow)
                {
                    following++;
                }
            }

            for (int i = 0; i < people.Count; i++)
            {
                //--- While they hail him, whoever has done cheering takes it up again a moment later.
                Person p = people[i];
                if (time < hailUntil && p.Greeted && p.Mind != Mind.Cheer && rnd.NextDouble() < elapsed * 0.5)
                {
                    p.Greeted = false;
                    p.Told = true;
                }
                Think(p, elapsed);
            }

            for (int i = 0; i < vehicles.Count; i++)
            {
                Drive(vehicles[i], elapsed);
            }

            Fly(elapsed);
        }

        /// <summary>He is seen anew by all of them, high where they can see him: each greets him again in its own way, for a while.</summary>
        private void Hail()
        {
            hailUntil = time + 20.0f;
            foreach (Person p in people)
            {
                p.Greeted = false;
                p.Told = true;
                p.Zeal = Math.Max(p.Zeal, 0.45f);
            }
        }

        /// <summary>True when x is well off the view either side, so something there may come or go unseen.</summary>
        private bool Unseen(float x)
        {
            float left = level.CameraX - 260.0f, right = level.CameraX + DepthProp.ViewWidth + 260.0f;
            return x < left || x > right;
        }

        private enum Seen { Not, Whole, Across }

        /// <summary>A body x - half to x + half against its threshold's sweeping line: not shown, wholly on its side, or across the line.</summary>
        private Seen Where(float x, float half, float[] side)
        {
            if (inside != null && sideGone)
            {
                return Seen.Not;
            }
            if (side == null || (inside == null && insideTo.HasValue && x > insideTo.Value) || (x - half >= side[0] && x + half <= side[1]))
            {
                return Seen.Whole;
            }
            //--- One across the line is drawn by the level clipped to its side, as the walls are (Fabio, 2026-12-04: they popped as it swept).
            return x + half <= side[0] || x - half >= side[1] ? Seen.Not : Seen.Across;
        }

        //--- Where the building's inside ends, past which its people are in the street again.
        private float? insideTo;

        private float[] Side()
        {
            if (outside == null && inside == null)
            {
                return null;
            }
            float[] cut = level.SideCut(outside, inside, out sideGone, out float? to);
            insideTo = inside == null ? to : null;
            return cut;
        }

        /// <summary>Half a person's width with an arm out or a flag up, from its middle.</summary>
        private static float HalfOf(Person p)
        {
            return 70.0f * p.S / 0.5f;
        }

        /// <summary>A carriage's middle and half its length, horse to tailboard, with room for the horse's head.</summary>
        private float VehicleMiddle(Vehicle v, out float half)
        {
            float a = Nose(v), b = Tailboard(v);
            half = (Math.Abs(a - b) * 0.5f) + 60.0f;
            return (a + b) * 0.5f;
        }

        public override void Draw(SpriteBatch batch)
        {
            DrawSeen(batch, false, Seen.Whole);
        }

        /// <summary>Those on the near side of his line, over the ground's near lip and over him.</summary>
        public override void DrawFront(SpriteBatch batch)
        {
            DrawSeen(batch, true, Seen.Whole);
            DrawThrown(batch);
        }

        public override float[] Across()
        {
            return Side();
        }

        public override void DrawAcross(SpriteBatch batch, bool front)
        {
            DrawSeen(batch, front, Seen.Across);
        }

        /// <summary>Its carriages and people behind his line (or its people in front of it) that are seen so against the sweeping line.</summary>
        private void DrawSeen(SpriteBatch batch, bool front, Seen seen)
        {
            Rectangle view = new Rectangle((int)level.CameraX - 500, 0, (int)DepthProp.ViewWidth + 1000, 1);
            float[] side = Side();
            if (!front)
            {
                foreach (Vehicle v in vehicles)
                {
                    if (v.X > view.Left - 600 && v.X < view.Right + 600 && Where(VehicleMiddle(v, out float half), half, side) == seen)
                    {
                        DrawVehicle(batch, v);
                    }
                }
            }

            foreach (Person p in people)
            {
                if ((p.Back < 0.0f) == front && p.X > view.Left && p.X < view.Right && Where(p.X, HalfOf(p), side) == seen)
                {
                    DrawPerson(batch, p, p.Layer);
                }
            }
        }

        /// <summary>Asks a band of its own for each of its people and carriages in view (FrameLedger): behind his line, or in front of it.</summary>
        public override void Seat(FrameLedger world, FrameLedger front)
        {
            Rectangle view = new Rectangle((int)level.CameraX - 500, 0, (int)DepthProp.ViewWidth + 1000, 1);
            long street = (long)key << 32;
            foreach (Vehicle v in vehicles)
            {
                if (v.X > view.Left - 600 && v.X < view.Right + 600)
                {
                    world.Ask(v.Back, street | (1L << 24) | (uint)v.Slot, v, BandsOf(v));
                    if (v.Walker != null)
                    {
                        world.Ask(v.Back - 16.0f, street | (2L << 24) | (uint)v.Walker.Slot, v.Walker);
                    }
                    if (v.Stuck && v.Driver != null && v.C.Rider)
                    {
                        world.Ask(v.Back - 8.0f, street | (3L << 24) | (uint)v.Driver.Slot, v.Driver);
                    }
                }
            }

            foreach (Person p in people)
            {
                if (p.X > view.Left && p.X < view.Right)
                {
                    (p.Back >= 0.0f ? world : front).Ask(p.Back, street | (uint)p.Slot, p);
                }
            }
        }

        //--- Its place among the level's streets, for breaking a tie in depth the same way every frame.
        private static int keys;
        private readonly int key = keys++;
    }
}
