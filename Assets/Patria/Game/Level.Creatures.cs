using System.Collections.Generic;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Creatures;
using PMGuanabo2x4.Models;
using PMGuanabo2x4.Services.Physics;
using PMGuanabo2x4.Sprites;

namespace PMGuanabo2x4
{
    /// <summary>The creatures of a chapter: built from the level file, run every frame, drawn with the world, kicked.</summary>
    public partial class Level
    {
        private readonly List<Creature> creatures = new List<Creature>();

        public int CreatureCount { get { return creatures.Count; } }

        /// <summary>The chapter's creature of that kind with that Id, or null.</summary>
        public T CreatureById<T>(string id) where T : Creature
        {
            foreach (Creature c in creatures)
            {
                if (c is T found && c.Id == id)
                {
                    return found;
                }
            }

            return null;
        }

        //--- One landing per blow, as for wood.
        private readonly HashSet<Creature> kickedCreatures = new HashSet<Creature>();

        private void AddCreature(CreatureModel model)
        {
            switch (model.Species)
            {
                case "GiantCrab":
                    creatures.Add(new GiantCrab(this, model));
                    break;

                case "LandCrab":
                    creatures.Add(new LandCrab(this, model));
                    break;

                case "FarmDog":
                    creatures.Add(new FarmDog(this, model));
                    break;

                case "Swarm":
                    creatures.Add(new Swarm(this, model));
                    break;

                case "HungLamp":
                    creatures.Add(new HungLamp(this, model));
                    break;

                case "Nest":
                    creatures.Add(new Nest(this, model));
                    break;

                case "Watcher":
                    creatures.Add(new Watcher(this, model));
                    break;

                case "Leader":
                    creatures.Add(new Leader(this, model));
                    break;

                case "Rockfall":
                    creatures.Add(new Rockfall(this, model));
                    break;

                case "Rider":
                    creatures.Add(new Rider(this, model));
                    break;

                case "Lantern":
                    creatures.Add(new Lantern(this, model));
                    break;

                case "Searchlight":
                    creatures.Add(new Searchlight(this, model));
                    break;

                case "Spider":
                    creatures.Add(new Spider(this, model));
                    break;

                case "Boa":
                    creatures.Add(new Boa(this, model));
                    break;

                case "Flock":
                    creatures.Add(new Flock(this, model));
                    break;

                case "Drift":
                    creatures.Add(new Drift(this, model));
                    break;

                case "Perch":
                    creatures.Add(new Perch(this, model));
                    break;

                case "Leap":
                    creatures.Add(new Leap(this, model));
                    break;

                case "Ox":
                    creatures.Add(new Ox(this, model));
                    break;

                case "Pig":
                    creatures.Add(new Pig(this, model));
                    break;

                case "Animal":
                    creatures.Add(new Animal(this, model));
                    break;

                case "Gathering":
                    creatures.Add(new Gathering(this, model));
                    break;

                case "Machine":
                    creatures.Add(new Machine(this, model));
                    break;

                case "Pigeons":
                    creatures.Add(new Pigeons(this, model));
                    break;

                case "BeeCat":
                    creatures.Add(new BeeCat(this, model));
                    break;

                case "Swimmer":
                    creatures.Add(new Swimmer(this, model));
                    break;

                case "Hooked":
                    creatures.Add(new Hooked(this, model));
                    break;

                case "Street":
                    creatures.Add(new Street(this, model));
                    break;

                case "Thicket":
                    creatures.Add(new Thicket(this, model));
                    break;

                case "Mount":
                    creatures.Add(new Mount(this, model));
                    break;

                default:
                    if (Game2x4.Trace != null)
                    {
                        Game2x4.Trace.WriteLine("    no creature called " + model.Species);
                    }
                    break;
            }
        }

        /// <summary>The blows the creatures have answered.</summary>
        private int creatureChops;

        /// <summary>True when a creature the blade reaches would take a blow of the machete.</summary>
        public bool CreatureWantsMachete(Rectangle reach)
        {
            for (int i = 0; i < creatures.Count; i++)
            {
                if (creatures[i].Present && creatures[i].WantsMachete(reach))
                {
                    return true;
                }
            }

            return false;
        }

        /// <summary>A blow of the machete landed: each creature it reaches takes it once.</summary>
        private void ResolveChops()
        {
            if (Player == null || Player.Chops == creatureChops)
            {
                return;
            }

            creatureChops = Player.Chops;
            //--- The blade breaks wood as the stick does: a cajón opens to it.
            kickedSolids.Clear();
            ResolveKickVsSolids(Player.ChopReach);

            for (int i = 0; i < creatures.Count; i++)
            {
                if (creatures[i].Present && creatures[i].WantsMachete(Player.ChopReach))
                {
                    creatures[i].Chopped(Player.ChopSide);
                }
            }
        }

        private void UpdateCreatures(GameTime gameTime)
        {
            float elapsed = Motion.ClampStep((float)gameTime.ElapsedGameTime.TotalSeconds);
            ResolveChops();

            for (int i = 0; i < creatures.Count; i++)
            {
                creatures[i].Update(elapsed, Player);
            }
        }

        /// <summary>The wild thing wasps would go for nearest a point, if nearer than within; null for none.</summary>
        public Creature NearestStingable(Vector2 at, float within)
        {
            Creature best = null;
            for (int i = 0; i < creatures.Count; i++)
            {
                Creature c = creatures[i];
                float d = Vector2.Distance(at, c.Root);
                if (c.Present && c.Stingable && d < within)
                {
                    best = c;
                    within = d;
                }
            }

            return best;
        }

        /// <summary>Wasps at a point sting every wild thing within reach of it, which runs.</summary>
        public void StingNear(Vector2 at, float reach, Creature from)
        {
            for (int i = 0; i < creatures.Count; i++)
            {
                Creature c = creatures[i];
                if (c != from && c.Present && c.Stingable && System.Math.Abs(c.Root.X - at.X) < reach && System.Math.Abs(c.Root.Y - 40.0f - at.Y) < reach + 40.0f)
                {
                    c.Stung(at.X);
                }
            }
        }

        /// <summary>Passes one creature's fright to the others within a radius of it; he stands at playerX.</summary>
        public void AlarmCreatures(Creature from, float playerX, float radius)
        {
            for (int i = 0; i < creatures.Count; i++)
            {
                if (creatures[i] != from && System.Math.Abs(creatures[i].Root.X - from.Root.X) <= radius)
                {
                    creatures[i].Alarm(playerX);
                }
            }
        }

        //--- The creatures' band in the world batch, between the plates in front and the treads behind; the near side's in its own batch.
        private readonly FrameLedger seats = new FrameLedger(), frontSeats = new FrameLedger();
        private const float SeatsFar = 0.1474f, SeatsNear = 0.1451f, FrontSeatsFar = 0.49f, FrontSeatsNear = 0.45f;

        private void DrawCreatures(SpriteBatch spriteBatch)
        {
            Rectangle view = ViewWorld;

            for (int i = 0; i < creatures.Count; i++)
            {
                if (creatures[i].Present && creatures[i].Bounds.Intersects(view))
                {
                    creatures[i].Seat(seats, frontSeats);
                }
            }
            seats.Settle(SeatsFar, SeatsNear);
            frontSeats.Settle(FrontSeatsFar, FrontSeatsNear);

            for (int i = 0; i < creatures.Count; i++)
            {
                if (creatures[i].Present && creatures[i].Bounds.Intersects(view))
                {
                    creatures[i].Draw(spriteBatch);
                }
            }
        }

        /// <summary>What stands on the near side of his line, over the ground's near lip and over him.</summary>
        private void DrawCreaturesFront(SpriteBatch spriteBatch)
        {
            Rectangle view = ViewWorld;

            for (int i = 0; i < creatures.Count; i++)
            {
                if (creatures[i].Present && creatures[i].Bounds.Intersects(view))
                {
                    creatures[i].DrawFront(spriteBatch);
                }
            }
        }

        /// <summary>A blow against anything alive it reaches. A glance staggers him; a hurt is the creature's to answer.</summary>
        private void ResolveKickVsCreatures(Rectangle reach)
        {
            bool right = Player.currentLookAt == Sprite.PlayerLookAtOrientation.Right;

            for (int i = 0; i < creatures.Count; i++)
            {
                Creature creature = creatures[i];

                if (!creature.Present || kickedCreatures.Contains(creature) || !creature.Reached(reach))
                {
                    continue;
                }

                kickedCreatures.Add(creature);
                KickResult result = Player.Punching ? creature.Punched(right ? 1 : -1) : creature.Kicked(right ? 1 : -1);

                if (Game2x4.Trace != null)
                {
                    Game2x4.Trace.WriteLine("    " + (Player.Punching ? "punched " : "kicked ") + creature.Id + ": " + result);
                }

                //--- A shell he cannot hurt throws the kick back at him, without a wound.
                if (result == KickResult.Glanced)
                {
                    Player.TakeHit(new Services.Combat.DamageInfo { Amount = 0, Direction = new Vector2(right ? -1 : 1, -0.3f), Knockback = 300f, KnockUp = 120f, HitStopFrames = 3 });
                }
            }
        }
    }
}
