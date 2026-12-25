using System;
using System.Collections.Generic;
using System.Text.Json;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Models;
using PMGuanabo2x4.Services;

namespace PMGuanabo2x4.Creatures
{
    /// <summary>The street's carriages: a body on its wheels (havana_vehicles.py), the shafts, a horse of the Animal rig, the coachman and the fares.</summary>
    public sealed partial class Street
    {
        private sealed class Carriage
        {
            public string Kind;
            public Texture2D Body, Wheel, Shaft;
            public float Density;
            public Vector2 Origin, ShaftAt, HorseAt, Seat, Walker;
            public bool HasSeat, Rider, HasWalker;
            public List<(Vector2 At, float R)> Wheels = new List<(Vector2, float)>();
            public List<Vector2> Fares = new List<Vector2>();
            //--- Where people stand on it when it is packed: the platforms, the steps, the roof.
            public List<Vector2> Standing = new List<Vector2>();
            public float PaceLow, PaceHigh;

            /// <summary>A horse and its rider and nothing else: no body, wheels or shafts (the escort's riders, 2026-12-04).</summary>
            public bool Mounted { get { return Kind == "rider"; } }
        }

        /// <summary>A carriage and its horse; the horse's going (HorseGait) is the turnout's, X the carriage's axle.</summary>
        private sealed class Vehicle : HorseGait, ISeated
        {
            public Carriage C;
            public Person Driver, Walker;
            public List<Person> Fares = new List<Person>();
            public List<Person> Standers = new List<Person>();
            //--- A rider of his escort: how far behind him it keeps.
            public float Escort;
            public float X, Back, Cruise, Roll, Wait;
            public bool Parked, Waved;
            //--- Held till a signal and let through (WaitsUntil): once off the street out of sight it is gone for good, never round again.
            public bool Through;
            public float Layer { get; set; }
            //--- A wheel down a drain till its signal, the body tipped by Tilt; or carried by a platform, Offset from its left.
            public bool Stuck;
            public float Tilt;
            public string Follows;
            public float Offset;
            public StillObject Platform;
            //--- Seconds since its platform started, the reins shaken in the first of them; below zero while it waits.
            public float Shake = -1.0f;
        }

        private readonly Dictionary<string, Carriage> carriages = new Dictionary<string, Carriage>();
        private readonly Dictionary<string, HorseRig> horses = new Dictionary<string, HorseRig>();

        //--- A carriage's bands in the frame's ledger, and where each of its parts lies in them, in Depths.Tie steps behind its Layer,
        //--- front to back. No two alike (Fabio, 2026-12-04: the shaft flickered on the horse's body, both at one depth). The people in it
        //--- are drawn at half their own depth steps (Spread); a seated one's near arm lies in front of the body, the rest of him in it.
        private const float VehicleBands = 3.0f;

        //--- Where a turnout let through goes when it is gone: far past any chapter's end.
        private const float Away = 1.0e6f;

        //--- Let through, it goes on at a canter: a held column gets clear, quicker than a horse run up on foot behind it (Mount).
        private const float ThroughPace = 320.0f;
        private const float Spread = 0.5f;
        private const int NearWheels = 2, DriverNear = 6, FaresNear = 16, NearShaft = 50, CarriageBody = 52, DriverIn = 46, FaresIn = 64,
                          Calesero = 146, HorseIn = 172, FarShaft = HorseIn + HorseDepth.Span + 1, FarWheels = FarShaft + 2, Shadow = FarWheels + 2;
        //--- How far apart the fares lie, near parts and the rest; the most fares that fit.
        private const int FareNearStep = 9, FareInStep = 18, MostFares = 4;
        //--- Those standing on a packed car lie behind all of it, each in a step of its own: the dash and the roof's edge before their feet.
        private const int StanderStep = 26;

        /// <summary>The ledger's bands a carriage asks for: its own three, and room behind them for whoever stands on it.</summary>
        private static float BandsOf(Vehicle v)
        {
            return VehicleBands + (((v.Standers.Count * StanderStep) + 6) * Depths.Tie / FrameLedger.Band);
        }
        //--- A person's own steps nearer than this (millionths) are his near arm and what it holds.
        private const float NearArm = 0.0000012f;

        private Carriage CarriageOf(string prefix)
        {
            if (carriages.TryGetValue(prefix, out Carriage c))
            {
                return c;
            }

            using JsonDocument doc = JsonDocument.Parse(ContentPaths.ReadText("Images", prefix + ".rig.json"));
            JsonElement r = doc.RootElement;
            Vector2 P(JsonElement e) { return new Vector2(e[0].GetSingle(), e[1].GetSingle()); }
            c = new Carriage
            {
                Kind = r.GetProperty("Kind").GetString(),
                Body = Load(r.GetProperty("Body").GetString()),
                Wheel = Load("BP1094WHEEL"),
                Shaft = Load("BP1095SHAFT"),
                Density = r.GetProperty("Density").GetSingle(),
                Origin = P(r.GetProperty("Origin")),
                ShaftAt = P(r.GetProperty("ShaftAt")),
                HorseAt = P(r.GetProperty("HorseAt")),
                Rider = r.GetProperty("Rider").GetBoolean(),
                PaceLow = r.GetProperty("Pace")[0].GetSingle(),
                PaceHigh = r.GetProperty("Pace")[1].GetSingle(),
            };
            if (r.GetProperty("Seat").ValueKind == JsonValueKind.Array)
            {
                c.Seat = P(r.GetProperty("Seat"));
                c.HasSeat = true;
            }
            if (r.TryGetProperty("Walker", out JsonElement w))
            {
                c.Walker = P(w);
                c.HasWalker = true;
            }
            foreach (JsonElement e in r.GetProperty("Wheels").EnumerateArray())
            {
                c.Wheels.Add((P(e.GetProperty("At")), e.GetProperty("R").GetSingle()));
            }
            foreach (JsonElement e in r.GetProperty("Passenger").EnumerateArray())
            {
                c.Fares.Add(P(e));
            }
            if (r.TryGetProperty("Standing", out JsonElement st))
            {
                foreach (JsonElement e in st.EnumerateArray())
                {
                    c.Standing.Add(P(e));
                }
            }
            carriages[prefix] = c;
            return c;
        }

        private HorseRig HorseOf(string prefix)
        {
            if (!horses.TryGetValue(prefix, out HorseRig h))
            {
                h = new HorseRig(prefix, Load);
                horses[prefix] = h;
            }
            return h;
        }

        private Vehicle MakeVehicle(VehicleModel m)
        {
            Carriage c = CarriageOf(m.Kind);
            Vehicle v = new Vehicle
            {
                C = c,
                H = HorseOf(string.IsNullOrWhiteSpace(m.Horse) ? "BP942HORSE" : m.Horse),
                X = m.X,
                Back = m.Back,
                Way = m.Way < 0 ? -1 : 1,
                Parked = m.Parked,
                Slot = slots++,
                Cruise = Range(c.PaceLow, c.PaceHigh),
                Quick = Range(0.55f, 1.9f),
                //--- A horse a man sits on wears the saddle (Fabio, 2026-12-07); one in harness does not.
                Saddled = c.Mounted || c.Rider,
            };
            //--- A quick horse steps short and brisk, a slow one long and lazy.
            float brisk = MathHelper.Clamp((v.Quick - 0.55f) / 1.35f, 0.0f, 1.0f);
            v.Cruise *= MathHelper.Lerp(0.85f, 1.2f, brisk);
            v.StrideK = MathHelper.Lerp(1.15f, 0.82f, brisk);
            v.Follows = m.Follows;
            v.Offset = m.Offset;
            v.Escort = m.Escorts;
            if (!string.IsNullOrWhiteSpace(m.StuckUntil) && !level.Events.HasFired(m.StuckUntil))
            {
                v.Stuck = true;
                v.Parked = true;
                v.Tilt = 0.12f;
                level.Events.Subscribe(m.StuckUntil, () => { v.Stuck = false; v.Parked = false; Trace("the stuck carriage is free"); });
            }
            v.Through = !string.IsNullOrWhiteSpace(m.WaitsUntil);
            if (v.Through && !level.Events.HasFired(m.WaitsUntil))
            {
                v.Parked = true;
                level.Events.Subscribe(m.WaitsUntil, () =>
                {
                    v.Parked = false;
                    v.Cruise = Math.Max(v.Cruise, ThroughPace);
                    Trace("a held turnout drives on from " + (int)v.X);
                });
            }
            else if (v.Through)
            {
                v.X = Away;
                v.Parked = true;
            }
            if (men.Count > 0)
            {
                v.Driver = Dress(m.Rig, false);
                if (v.Driver.Woman)
                {
                    Clothe(v.Driver, false, null);
                }
                v.Driver.Holds = m.Holds == "flag" && CanCarry(v.Driver) ? Holding.Flag : Holding.None;
                v.Driver.Facing = v.Way;
                v.Driver.Zeal = Math.Max(v.Driver.Zeal, 0.5f);
                if (c.HasWalker)
                {
                    v.Walker = v.Driver;
                    v.Driver = null;
                }
                int fares = c.Fares.Count == 0 ? 0 : m.Packed ? c.Fares.Count : rnd.Next(0, c.Fares.Count + 1);
                for (int i = 0; i < fares; i++)
                {
                    Person fare = Dress(null, false);
                    fare.Holds = Holding.None;
                    fare.Facing = v.Way;
                    v.Fares.Add(fare);
                }
                for (int i = 0; m.Packed && i < c.Standing.Count; i++)
                {
                    Person stander = Dress(null, false);
                    stander.Holds = i % 3 == 1 && CanCarry(stander) && !stander.Woman ? Holding.Flag : Holding.None;
                    stander.Facing = i % 2 == 0 ? v.Way : -v.Way;
                    v.Standers.Add(stander);
                }
            }
            return v;
        }

        /// <summary>The horse's nose, the front of the whole turnout.</summary>
        private float Nose(Vehicle v)
        {
            return HorseX(v) + (v.Way * 120.0f * v.H.Scale);
        }

        private float HorseX(Vehicle v)
        {
            return v.X + (v.Way * (v.C.HorseAt.X - v.C.Origin.X) * Scale / v.C.Density);
        }

        /// <summary>The back of the carriage, the furthest of its wheels or its body behind the axle.</summary>
        private float Tailboard(Vehicle v)
        {
            return v.X - (v.Way * v.C.Origin.X * Scale / v.C.Density);
        }

        /// <summary>Its lane kept at its pace: slowed behind another, stopped for anyone crossing before it; parked ones stand, the horse at ease.</summary>
        private void Drive(Vehicle v, float elapsed)
        {
            v.Clock += elapsed;
            v.Tilt = v.Stuck ? 0.12f - (0.03f * Heave(v)) : Math.Max(0.0f, v.Tilt - (elapsed * 0.25f));
            if (v.Follows != null)
            {
                FollowPlatform(v, elapsed);
                return;
            }
            float want = v.Parked ? 0.0f : v.Cruise;
            if (v.Escort > 0.0f)
            {
                //--- His escort: once he is near, kept its distance behind him at his pace, standing when he stands; never ahead, never turning.
                float off = (hx - (v.Way * v.Escort)) - v.X;
                want = Math.Abs(hx - v.X) > 1600.0f || off * v.Way < 10.0f ? 0.0f : MathHelper.Clamp(Math.Abs(off) * 1.6f, 0.0f, 300.0f);
            }
            else if (!v.Parked)
            {
                float nose = Nose(v);
                foreach (Vehicle o in vehicles)
                {
                    if (o == v || Math.Abs(o.Back - v.Back) > 34.0f)
                    {
                        continue;
                    }
                    float gap = ((o.Way == v.Way ? Tailboard(o) : Nose(o)) - nose) * v.Way;
                    if (gap > -40.0f && gap < 220.0f)
                    {
                        want = Math.Min(want, gap < 50.0f ? 0.0f : o.Speed * MathHelper.Clamp((gap - 50.0f) / 170.0f, 0.0f, 1.0f));
                    }
                }
                foreach (Person p in people)
                {
                    if (Math.Abs(p.Back - v.Back) > 30.0f)
                    {
                        continue;
                    }
                    float ahead = (p.X - nose) * v.Way;
                    if (ahead > -30.0f && ahead < 140.0f)
                    {
                        want = 0.0f;
                        if (v.Wait <= 0.0f)
                        {
                            Trace("pulls up for someone in the road at " + (int)p.X);
                        }
                        v.Wait = 0.6f;
                    }
                }
                v.Wait = Math.Max(0.0f, v.Wait - elapsed);
                if (v.Wait > 0.0f)
                {
                    want = 0.0f;
                }
            }

            v.Speed = Ease(v.Speed, want, want < v.Speed ? 3.0f : 0.8f, elapsed);
            float step = v.Speed * elapsed * v.Way;
            v.X += step;
            v.Roll += step;
            v.Advance(step);

            //--- The coachman knows him, and lifts a hand; a column let through rides on under orders.
            float dx = hx - v.X;
            if (!v.Waved && !v.Stuck && !v.Through && Math.Abs(dx) < 300.0f)
            {
                v.Waved = true;
                Person who = v.Driver ?? v.Walker;
                if (who != null && who.Zeal > 0.4f)
                {
                    who.Mind = Mind.Cheer;
                    who.Clock = 0.0f;
                    who.Next = Range(1.5f, 3.0f);
                    who.Waving = 0.0f;
                }
            }
            if (Math.Abs(dx) > 1400.0f)
            {
                v.Waved = false;
            }

            foreach (Person who in new[] { v.Driver, v.Walker })
            {
                if (who == null)
                {
                    continue;
                }
                who.Speed = v.Speed;
                who.Phase += Math.Abs(step) / Stride(who);
                who.Clock += elapsed;
                if (who.Mind == Mind.Cheer && who.Clock > who.Next)
                {
                    who.Mind = Mind.Walk;
                }
                if (who.Mind == Mind.Cheer)
                {
                    who.Waving += elapsed;
                    who.Facing = Toward(who, hx);
                }
                else
                {
                    who.Facing = v.Way;
                }
                Pose(who, elapsed);
                if (who == v.Driver && v.Stuck && v.C.Rider)
                {
                    //--- Down off the horse, bent to the wheel from behind, heaving at it and easing off.
                    float h = Heave(v);
                    who.Facing = v.Way;
                    who.Lean.Step(0.45f - (0.15f * h), 2.0f, 0.8f, elapsed);
                    who.Upper.Step(-0.9f - (0.35f * h), 2.4f, 0.8f, elapsed);
                    who.Fore.Step(-0.45f + (0.2f * h), 2.4f, 0.8f, elapsed);
                    who.FarUpper.Step(-0.85f - (0.35f * h), 2.4f, 0.8f, elapsed);
                    who.FarFore.Step(-0.5f + (0.2f * h), 2.4f, 0.8f, elapsed);
                    who.HeadTurn.Step(0.12f, 1.6f, 0.8f, elapsed);
                    who.Shouting = h > 0.7f;
                }
                else if (who == v.Driver && who.Mind != Mind.Cheer)
                {
                    //--- The reins in both hands before him; the flag's bearer holds it up in the near one.
                    if (who.Holds != Holding.Flag)
                    {
                        who.Upper.Step(-0.55f, 2.0f, 0.8f, elapsed);
                        who.Fore.Step(-1.0f, 2.0f, 0.8f, elapsed);
                    }
                    who.FarUpper.Step(-0.5f, 2.0f, 0.8f, elapsed);
                    who.FarFore.Step(-1.05f, 2.0f, 0.8f, elapsed);
                }
            }
            foreach (Person fare in v.Fares)
            {
                fare.Speed = 0.0f;
                fare.Facing = Math.Abs(dx) < 260.0f && fare.Zeal > 0.5f ? Toward(fare, hx) : v.Way;
                fare.Mind = Math.Abs(dx) < 260.0f && fare.Zeal > 0.7f ? Mind.Cheer : Mind.Stand;
                fare.Waving += elapsed;
                Pose(fare, elapsed);
            }

            //--- The horse: head up and nodding to its step on the road, at ease standing, the tail now and then.
            v.Settle(elapsed, v.Parked);

            if (!v.Parked && v.Escort <= 0.0f)
            {
                bool gone = (v.X < minX - 600.0f && v.Way < 0) || (v.X > maxX + 600.0f && v.Way > 0);
                float back = v.Way > 0 ? minX - 700.0f : maxX + 700.0f;
                if (gone && v.Through && Unseen(Tailboard(v)))
                {
                    v.X = Away;
                    v.Parked = true;
                    Trace("a turnout let through is gone");
                }
                else if (gone && Unseen(Tailboard(v)) && Unseen(back) && Unseen(back + (v.Way * 700.0f)))
                {
                    v.X = back;
                    v.Cruise = Range(v.C.PaceLow, v.C.PaceHigh);
                    foreach (Person who in new[] { v.Driver, v.Walker })
                    {
                        if (who != null)
                        {
                            Clothe(who, false, null);
                        }
                    }
                    foreach (Person fare in v.Fares)
                    {
                        Clothe(fare, rnd.NextDouble() < 0.4 && women.Count > 0, null);
                    }
                }
            }
        }

        /// <summary>A tram on its platform: where the platform is, at the pace it goes, the horse stepping to it.</summary>
        private void FollowPlatform(Vehicle v, float elapsed)
        {
            if (v.Platform == null)
            {
                foreach (StillObject s in level.StillObjects)
                {
                    if (s.Id == v.Follows)
                    {
                        v.Platform = s;
                        break;
                    }
                }
                if (v.Platform == null)
                {
                    return;
                }
            }
            float x = v.Platform.Position.X + v.Offset;
            float step = x - v.X;
            v.X = x;
            v.Speed = elapsed > 0.0f ? Math.Abs(step) / elapsed : 0.0f;
            v.Roll += step;
            v.Advance(step);
            v.Settle(elapsed, false, 0.3f);
            //--- The cochero: standing, he looks back at him coming up to the platform; once it goes he faces the horse and shakes the reins.
            if (v.Speed > 1.0f && v.Shake < 0.0f)
            {
                v.Shake = 0.0f;
                Trace("the cochero starts the tram");
            }
            float shake = v.Shake >= 0.0f && v.Shake < 1.4f ? Math.Max(0.0f, (float)Math.Sin(v.Shake * 11.0f)) : 0.0f;
            if (v.Shake >= 0.0f)
            {
                v.Shake += elapsed;
            }
            float rear = Tailboard(v);
            bool looks = v.Speed <= 1.0f && v.Shake < 0.0f && (hx - rear) * v.Way > -260.0f && (hx - rear) * v.Way < 160.0f;
            foreach (Person who in new[] { v.Driver, v.Walker })
            {
                if (who != null)
                {
                    who.Speed = v.Speed;
                    who.Facing = looks ? Toward(who, hx) : v.Way;
                    Pose(who, elapsed);
                    who.Upper.Step(-0.55f - (0.45f * shake), 2.0f, 0.8f, elapsed);
                    who.Fore.Step(-1.0f + (0.5f * shake), 2.0f, 0.8f, elapsed);
                }
            }
            foreach (Person fare in v.Fares)
            {
                fare.Speed = 0.0f;
                fare.Mind = Math.Abs(hx - v.X) < 300.0f && fare.Zeal > 0.6f ? Mind.Cheer : Mind.Stand;
                fare.Facing = fare.Mind == Mind.Cheer ? Toward(fare, hx) : v.Way;
                fare.Waving += elapsed;
                Pose(fare, elapsed);
            }
            foreach (Person stander in v.Standers)
            {
                //--- Hanging on at the steps and the roof, waving their hats and the flag at him.
                stander.Speed = 0.0f;
                stander.Mind = Math.Abs(hx - v.X) < 420.0f && stander.Zeal > 0.25f ? Mind.Cheer : Mind.Stand;
                stander.Facing = stander.Mind == Mind.Cheer ? Toward(stander, hx) : stander.Facing;
                stander.Waving += elapsed;
                Pose(stander, elapsed);
            }
        }

        /// <summary>A stuck carriage's calesero heaving at its wheel: 0 at rest, 1 at the top of each heave, about one every two seconds.</summary>
        private static float Heave(Vehicle v)
        {
            return Math.Max(0.0f, (float)Math.Sin(v.Clock * 3.0f + v.Slot));
        }

        /// <summary>Where a stuck carriage's calesero stands: behind its wheel, a hand's breadth off the rim.</summary>
        private float HeaveX(Vehicle v)
        {
            return v.X - (v.Way * ((v.C.Wheels[0].R * Scale / v.C.Density) + 12.0f));
        }

        private void DrawVehicle(SpriteBatch batch, Vehicle v)
        {
            Carriage c = v.C;
            float k = Scale / c.Density;
            float ground = Ground(v.X) - v.Back;
            float layer = v.Layer;
            int f = v.Way;
            Color ink = Color.White;
            Color far = Color.Lerp(ink, Color.Black, 0.3f);
            //--- The body's own pixels to the world, from its axle on the ground's line: the first wheel's foot is on the ground.
            //--- Stuck, the near wheel down the drain and the body tipped back on it.
            float axleY = ground - (c.Wheels[0].R * k) + (v.Tilt * 110.0f);
            Vector2 B(Vector2 local)
            {
                Vector2 off = Turn((local - c.Origin) * k, -v.Tilt);
                return new Vector2(v.X + (off.X * f), axleY + off.Y);
            }

            //--- Its parts' depths: a step each of its bands, from its Layer back (the constants by NearWheels).
            float Tie(float n) { return layer + (n * Depths.Tie); }
            if (c.Mounted)
            {
                Vector2 root = new Vector2(v.X, ground + 4.0f);
                v.H.Draw(batch, v, root, Tie(HorseIn));
                if (v.Driver != null)
                {
                    DrawBody(batch, v.Driver, v.Saddle, Tie(Calesero), true, ink, Spread);
                }
                return;
            }
            float wheelR = c.Wheel.Width * 0.5f;
            float jolt = v.Speed > 5.0f ? 0.8f * (float)Math.Sin(v.Roll * 0.09f) : 0.0f;
            for (int i = 0; i < c.Wheels.Count; i++)
            {
                Vector2 at = B(c.Wheels[i].At) + new Vector2(-14.0f * k * f, -6.0f * k);
                float r = c.Wheels[i].R * k;
                float turn = v.Roll / Math.Max(1.0f, r);
                batch.Draw(c.Wheel, at, null, far, turn, new Vector2(wheelR), r / 103.0f, SpriteEffects.None, Tie(FarWheels));
            }

            Vector2 horseRoot = new Vector2(HorseX(v), ground + 4.0f);
            v.H.Draw(batch, v, horseRoot, Tie(HorseIn));

            //--- The shafts from the body's front to the horse's side, the far one darker and behind the horse.
            Vector2 from = B(c.ShaftAt) + new Vector2(0.0f, jolt);
            Vector2 to = horseRoot + new Vector2(f * 46.0f * v.H.Scale, -84.0f * v.H.Scale);
            DrawShaft(batch, c.Shaft, from + new Vector2(0.0f, -4.0f), to + new Vector2(0.0f, -6.0f), far, Tie(FarShaft));
            DrawShaft(batch, c.Shaft, from, to, ink, Tie(NearShaft));

            //--- The fares, the first nearest: each his near arm in front of the body, the rest of him in it.
            for (int i = 0; i < v.Fares.Count && i < c.Fares.Count && i < MostFares; i++)
            {
                DrawBody(batch, v.Fares[i], B(c.Fares[i]) + new Vector2(0.0f, jolt), Tie(FaresIn + (i * FareInStep)), true, i == 0 ? ink : far,
                         Spread, NearArm, Tie(FaresNear + (i * FareNearStep)));
            }

            DrawPart(batch, c.Body, c.Origin, new Vector2(v.X, axleY + jolt), -v.Tilt, Tie(CarriageBody), ink, f, k);

            //--- Those standing on it, packed: before the body on the platforms, the roof's over it.
            for (int i = 0; i < v.Standers.Count && i < c.Standing.Count; i++)
            {
                DrawBody(batch, v.Standers[i], B(c.Standing[i]) + new Vector2(0.0f, jolt), Tie(Shadow + 4 + (i * StanderStep)), false, i % 2 == 0 ? ink : far, Spread);
            }

            for (int i = 0; i < c.Wheels.Count; i++)
            {
                Vector2 at = B(c.Wheels[i].At);
                float r = c.Wheels[i].R * k;
                float turn = v.Roll / Math.Max(1.0f, r);
                batch.Draw(c.Wheel, at, null, ink, turn, new Vector2(wheelR), r / 103.0f, SpriteEffects.None, Tie(NearWheels));
            }

            if (v.Driver != null)
            {
                if (c.Rider && v.Stuck)
                {
                    float x = HeaveX(v);
                    DrawBody(batch, v.Driver, new Vector2(x, Ground(x) - v.Back + 8.0f), v.Driver.Layer, false, ink);
                }
                else if (c.Rider)
                {
                    //--- The calesero rides the horse on its saddle, rising and falling with its back; all of him before the horse.
                    DrawBody(batch, v.Driver, v.Saddle, Tie(Calesero), true, ink, Spread);
                }
                else if (c.HasSeat)
                {
                    DrawBody(batch, v.Driver, B(c.Seat) + new Vector2(0.0f, jolt), Tie(DriverIn), true, ink, Spread, NearArm, Tie(DriverNear));
                }
            }

            if (v.Walker != null)
            {
                //--- The carter walks at the mule's head, a step nearer the view.
                Vector2 at = new Vector2(HorseX(v) + (f * 60.0f), Ground(v.X) - v.Back + 16.0f);
                DrawBody(batch, v.Walker, at, v.Walker.Layer, false, ink);
            }

            if (Game2x4.DropShadow != null)
            {
                Texture2D blot = Game2x4.DropShadow;
                float w = Math.Abs(HorseX(v) - Tailboard(v)) + 120.0f;
                Vector2 mid = new Vector2((HorseX(v) + Tailboard(v)) * 0.5f, ground);
                batch.Draw(blot, mid, null, Color.Black * 0.25f, 0.0f, new Vector2(blot.Width * 0.5f, blot.Height * 0.5f), new Vector2(w / blot.Width, 16.0f / blot.Height),
                           SpriteEffects.None, Tie(Shadow));
            }
        }

        private static void DrawShaft(SpriteBatch batch, Texture2D shaft, Vector2 from, Vector2 to, Color ink, float layer)
        {
            Vector2 d = to - from;
            float len = d.Length();
            batch.Draw(shaft, from, null, ink, (float)Math.Atan2(d.Y, d.X), new Vector2(0.0f, shaft.Height * 0.5f), new Vector2(len / shaft.Width, 0.5f), SpriteEffects.None, layer);
        }
    }
}
