using System;
using System.Collections.Generic;
using System.Linq;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Models;
using PMGuanabo2x4.Services;
using PMGuanabo2x4.Services.Combat;
using PMGuanabo2x4.Services.Events;
using PMGuanabo2x4.Services.Physics;
using PMGuanabo2x4.Sprites;
using PMGuanabo2x4.Sprites.Characters;
using PMGuanabo2x4.WorldObjects.Capabilities;

namespace PMGuanabo2x4
{
    /// <summary>
    /// Turning the level file into objects: solids, their draw depths, actors, enemies, the
    /// ambient spawner, and the rebuild a restart runs.
    /// </summary>
    public partial class Level
    {
        /// <summary>Fills results with solids that could overlap bounds.</summary>
        public void QuerySolids(Rectangle bounds, List<StillObject> results)
        {
            solidIndex.Query(StillObjects, bounds, results);
        }

        /// <summary>
        /// Free space above a body before it meets a solid, capped at the rise asked for. One
        /// implementation for everything that can be carried upward into something, so a crate and
        /// a player cannot disagree about what counts as a lid.
        /// </summary>
        public int ClearanceAbove(Rectangle body, int rise, StillObject self = null, StillObject carrier = null)
        {
            Rectangle swept = body;
            swept.Y -= rise;
            swept.Height += rise;

            QuerySolids(swept, clearanceCandidates);

            int clearance = rise;

            for (int i = 0; i < clearanceCandidates.Count; i++)
            {
                StillObject other = clearanceCandidates[i];

                //--- Not what carries it, nor anything resting on it, which is its load and rises with it.
                if (ReferenceEquals(other, self) || ReferenceEquals(other, carrier) || !other.IsSolid || RestsOn(other, self) || other.OneWay)
                {
                    continue;
                }

                //--- A body passes up through a trough; only a crate meets its underside.
                if (self == null && other is TroughObject)
                {
                    continue;
                }

                //--- A traced outline has an underside, so a sloped piece is a lid as well as a floor.
                //--- Its own box is not: it is the whole picture, mostly sky, and would stop a body
                //--- hundreds of pixels under open air. The lines are asked instead.
                ISurfaced surfaced = other as ISurfaced;

                if (surfaced != null)
                {
                    for (int s = 0; s < surfaced.Surfaces.Count; s++)
                    {
                        float lid;

                        if (!SurfaceSolver.TryCeilingY(surfaced.Surfaces[s], body, out lid))
                        {
                            continue;
                        }

                        int room = body.Top - (int)Math.Round(lid);

                        if (room < clearance)
                        {
                            clearance = room;
                        }
                    }

                    continue;
                }

                Rectangle box = other.CollisionRectangle;

                //--- Overhead and over the body's own width, so something merely beside it is not a lid.
                if (box.Bottom > body.Top || box.Right <= body.Left || box.Left >= body.Right)
                {
                    continue;
                }

                int gap = body.Top - box.Bottom;

                if (gap < clearance)
                {
                    clearance = gap;
                }
            }

            return clearance;
        }

        /// <summary>True when that solid is resting on this one, which makes it a load rather than a lid.</summary>
        private static bool RestsOn(StillObject other, StillObject support)
        {
            ISupported carried = other as ISupported;

            return support != null && carried != null && ReferenceEquals(carried.Support, support);
        }

        private void MapWorldObjects()
        {
            float sumOfPositionAndTextureWidth;

            //--- What lays its own pictures each frame lets them go before the chapter is rebuilt.
            foreach (StillObject still in StillObjects)
            {
                (still as IDisposable)?.Dispose();
            }

            foreach (Creatures.Creature creature in creatures)
            {
                (creature as IDisposable)?.Dispose();
            }

            this.StillObjects.Clear();
            this.spares.Clear();
            this.waters.Clear();
            this.falls.Clear();
            ClearTroughs();
            this.depthProps.Clear();
            this.mists.Clear();
            this.leafFalls.Clear();
            this.rustles.Clear();
            this.climbables.Clear();
            this.muds.Clear();
            this.slicks.Clear();
            this.covers.Clear();

            //--- A respawn rebuilds the chapter: a fight starts over, and the kick waits for it to wake again.
            this.creatures.Clear();
            this.stones.Clear();
            this.kickedCreatures.Clear();
            this.dust?.FadeTo(Chapter.DustWaits ? 0.0f : 1.0f, 0.0f);

            for (int i = 0; i < StillObjectModels.Count; i++)
            {
                // TODO: Refactor this switch and the castings, all of it
                var stillObjModel = StillObjectModels[i];
                sumOfPositionAndTextureWidth = 0;
                switch (stillObjModel.Intent)
                {
                    case Intent.Responsive:
                        var responsiveObjectModel = (StillObjectModel)stillObjModel;
                        var responsiveObject = new ResponsiveObject(TexturesRepository.First(t => t.Name == responsiveObjectModel.TextureName), new Vector2(responsiveObjectModel.Position.X, responsiveObjectModel.Position.Y), responsiveObjectModel.Scale, Player, this);
                        AddWorldObject(responsiveObject, stillObjModel, i);
                        sumOfPositionAndTextureWidth = responsiveObject.Position.X + responsiveObject.Texture.Width;
                        this.maxCameraPosition = sumOfPositionAndTextureWidth > this.maxCameraPosition ? sumOfPositionAndTextureWidth : this.maxCameraPosition;
                        break;
                    case Intent.Still:
                        var stillObjectModel = (StillObjectModel)stillObjModel;

                        //--- Off the line he walks: scenery with a depth of its own, never a solid.
                        if (stillObjectModel.Tread || stillObjectModel.Tall || (stillObjectModel.Depth > 0.0f && stillObjectModel.Depth != 1.0f))
                        {
                            AddDepthProp(stillObjectModel, TexturesRepository.First(t => t.Name == stillObjectModel.TextureName));
                            break;
                        }

                        var stillObject = new StillObject(TexturesRepository.First(t => t.Name == stillObjectModel.TextureName), new Vector2(stillObjectModel.Position.X, stillObjectModel.Position.Y), stillObjectModel.Scale, Player);
                        stillObject.FitBox(stillObjectModel.Box);
                        //--- Only what he passes through bends: a solid's picture would leave its box.
                        stillObject.Bend = stillObjectModel.Passable ? Breeze.Of(stillObjectModel) : null;
                        AddWorldObject(stillObject, stillObjModel, i);

                        if (stillObjectModel.Glow > 0.0f)
                        {
                            Point at = stillObjectModel.GlowAt ?? new Point(stillObject.Width / 2, stillObject.Height / 2);
                            lamps.Add(new Lamp { Still = stillObject, At = new Vector2(at.X, at.Y) * stillObjectModel.Scale, Radius = stillObjectModel.Glow * stillObjectModel.Scale, Strength = stillObjectModel.GlowStrength, DimsOn = stillObjectModel.DimsOn, DimTo = stillObjectModel.DimTo,
                                Ink = string.IsNullOrWhiteSpace(stillObjectModel.GlowColor) ? (Color?)null : ParseHaze(stillObjectModel.GlowColor), Flame = stillObjectModel.Flame * stillObjectModel.Scale,
                                FlameAt = new Vector2((stillObjectModel.FlameAt ?? at).X, (stillObjectModel.FlameAt ?? at).Y) * stillObjectModel.Scale });
                        }

                        //--- A passable still never says where the chapter ends: a tread's near half is 10 wider than its earth, and the view showed past it.
                        if (!stillObjectModel.Passable)
                        {
                            sumOfPositionAndTextureWidth = stillObject.Position.X + stillObject.Texture.Width;
                            this.maxCameraPosition = sumOfPositionAndTextureWidth > this.maxCameraPosition ? sumOfPositionAndTextureWidth : this.maxCameraPosition;
                        }
                        break;
                    case Intent.Moving:
                        var movingObjectModel = (MovingObjectModel)stillObjModel;
                        var movingObject = new MovingObject(TexturesRepository.First(t => t.Name == movingObjectModel.TextureName), movingObjectModel.Position, movingObjectModel.Speed, movingObjectModel.DisplacementTo, movingObjectModel.Scale, Player, movingObjectModel.ActiveForMotion, this);
                        MotionSignals.Attach(Events, movingObject, movingObjectModel);
                        movingObject.Once = movingObjectModel.Once;
                        movingObject.BoardedSignal = string.IsNullOrWhiteSpace(movingObjectModel.BoardedSignal) ? null : movingObjectModel.BoardedSignal;
                        movingObject.HangsFrom = movingObjectModel.HangsFrom.HasValue ? new Vector2(movingObjectModel.HangsFrom.Value.X, movingObjectModel.HangsFrom.Value.Y) : (Vector2?)null;
                        movingObject.Ram = string.IsNullOrWhiteSpace(movingObjectModel.Ram) ? null : TexturesRepository.First(t => t.Name == movingObjectModel.Ram);
                        movingObject.RamFoot = movingObjectModel.RamFoot;
                        AddWorldObject(movingObject, stillObjModel, i);
                        sumOfPositionAndTextureWidth = movingObject.Position.X + movingObject.Texture.Width;
                        this.maxCameraPosition = sumOfPositionAndTextureWidth > this.maxCameraPosition ? sumOfPositionAndTextureWidth : this.maxCameraPosition;
                        break;
                    case Intent.Sloped:
                        var slopedObjectModel = (SlopedObjectModel)stillObjModel;
                        var slopedObject = new SlopedObject(TexturesRepository.First(t => t.Name == slopedObjectModel.TextureName), new Vector2(slopedObjectModel.Position.X, slopedObjectModel.Position.Y), slopedObjectModel.Surfaces, slopedObjectModel.Scale, Player, this);
                        AddWorldObject(slopedObject, stillObjModel, i);
                        sumOfPositionAndTextureWidth = slopedObject.Position.X + slopedObject.Texture.Width;
                        this.maxCameraPosition = sumOfPositionAndTextureWidth > this.maxCameraPosition ? sumOfPositionAndTextureWidth : this.maxCameraPosition;
                        break;
                    case Intent.SlopedMoving:
                        var slopedMovingObjectModel = (SlopedMovingObjectModel)stillObjModel;
                        var slopedMovingObject = new SlopedMovingObject(TexturesRepository.First(t => t.Name == slopedMovingObjectModel.TextureName), new Vector2(slopedMovingObjectModel.Position.X, slopedMovingObjectModel.Position.Y), slopedMovingObjectModel.Speed, slopedMovingObjectModel.DisplacementTo, slopedMovingObjectModel.Surfaces, slopedMovingObjectModel.Scale, Player, this, slopedMovingObjectModel.ActiveForMotion);
                        MotionSignals.Attach(Events, slopedMovingObject, slopedMovingObjectModel);
                        AddWorldObject(slopedMovingObject, stillObjModel, i);
                        sumOfPositionAndTextureWidth = slopedMovingObject.Position.X + slopedMovingObject.Texture.Width;
                        this.maxCameraPosition = sumOfPositionAndTextureWidth > this.maxCameraPosition ? sumOfPositionAndTextureWidth : this.maxCameraPosition;
                        break;
                    case Intent.Pushable:
                        var pushable = AddPushable((PushableObjectModel)stillObjModel, i);
                        sumOfPositionAndTextureWidth = pushable.Position.X + pushable.Texture.Width;
                        this.maxCameraPosition = sumOfPositionAndTextureWidth > this.maxCameraPosition ? sumOfPositionAndTextureWidth : this.maxCameraPosition;
                        break;
                    case Intent.Water:
                        var waterModel = (WaterObjectModel)stillObjModel;
                        var water = new WaterObject(TexturesRepository.First(t => t.Name == waterModel.TextureName), waterModel, Player, this);
                        AddWorldObject(water, stillObjModel, i);
                        waters.Add(water);

                        //--- A chapter that is all sea has no other object to say how far it runs.
                        sumOfPositionAndTextureWidth = water.CollisionRectangle.Right;
                        this.maxCameraPosition = sumOfPositionAndTextureWidth > this.maxCameraPosition ? sumOfPositionAndTextureWidth : this.maxCameraPosition;
                        break;
                    case Intent.Creature:
                        AddCreature((CreatureModel)stillObjModel);
                        break;
                    case Intent.Trough:
                        var troughModel = (TroughObjectModel)stillObjModel;
                        var trough = new TroughObject(TexturesRepository.First(t => t.Name == troughModel.TextureName), troughModel,
                            TexturesRepository.FirstOrDefault(t => t.Name == troughModel.NearTexture), TexturesRepository.FirstOrDefault(t => t.Name == troughModel.StandTexture), Player, this);
                        AddWorldObject(trough, stillObjModel, i);
                        trough.Lift = troughs.Count * TroughObject.Stack;
                        troughs.Add(trough);
                        break;
                    case Intent.Spring:
                        AddSpring((SpringObjectModel)stillObjModel);
                        break;
                    case Intent.Fence:
                        var fenceModel = (FenceObjectModel)stillObjModel;
                        var fence = new FenceObject(TexturesRepository.First(t => t.Name == fenceModel.TextureName), fenceModel, Player);
                        AddWorldObject(fence, stillObjModel, i);
                        fences.Add(fence);

                        if (!string.IsNullOrWhiteSpace(fenceModel.Leaves))
                        {
                            rustles.Add(Rustle.Leaves(fenceModel.Leaves, new Vector2(fenceModel.Position.X, fenceModel.Position.Y), n => Content.Load<Texture2D>(@"Images\" + n)));
                        }
                        break;
                    case Intent.Grass:
                        var grassModel = (GrassObjectModel)stillObjModel;
                        rustles.Add(Rustle.Grass(grassModel, Rustle.Atlas.Load(Content.Load<Texture2D>(@"Images\" + grassModel.TextureName), grassModel.TextureName)));
                        break;
                    case Intent.Carriage:
                        var carriageModel = (CarriageObjectModel)stillObjModel;
                        var carriage = new CarriageObject(TexturesRepository.First(t => t.Name == carriageModel.TextureName),
                            TexturesRepository.FirstOrDefault(t => t.Name == carriageModel.TrolleyTexture), TexturesRepository.FirstOrDefault(t => t.Name == carriageModel.ChainTexture),
                            carriageModel, Player, this);
                        AddWorldObject(carriage, stillObjModel, i);
                        break;
                    case Intent.Wheel:
                        var wheelModel = (WheelObjectModel)stillObjModel;
                        var driven = StillObjectModels.OfType<CarriageObjectModel>().FirstOrDefault(c => string.Equals(c.Id, wheelModel.Drives, StringComparison.OrdinalIgnoreCase));
                        var wheel = new WheelObject(TexturesRepository.First(t => t.Name == wheelModel.TextureName), TexturesRepository.FirstOrDefault(t => t.Name == wheelModel.WheelTexture),
                            driven == null ? null : TexturesRepository.FirstOrDefault(t => t.Name == driven.ChainTexture), driven?.Link, wheelModel, Player);
                        AddWorldObject(wheel, stillObjModel, i);
                        wheels.Add(wheel);
                        break;
                    case Intent.Falls:
                        FallsObject fall = new FallsObject((FallsObjectModel)stillObjModel);
                        if (!string.IsNullOrWhiteSpace(stillObjModel.HiddenUntil) && !Events.HasFired(stillObjModel.HiddenUntil))
                        {
                            fall.Shown = false;
                            Events.Subscribe(stillObjModel.HiddenUntil, () => fall.Shown = true);
                        }
                        falls.Add(fall);
                        break;
                    case Intent.Mist:
                        mists.Add(new MistBand((MistObjectModel)stillObjModel));
                        break;
                    case Intent.Leaves:
                        var leavesModel = (LeavesObjectModel)stillObjModel;
                        var names = leavesModel.Textures ?? new List<string> { leavesModel.TextureName };
                        leafFalls.Add(new LeafFall(leavesModel, names.Where(n => !string.IsNullOrWhiteSpace(n)).Select(n => Content.Load<Texture2D>(@"Images\" + n)).ToArray()));
                        break;
                    case Intent.Climbable:
                        var climbableModel = (ClimbableObjectModel)stillObjModel;
                        var climbable = new ClimbableObject(TexturesRepository.First(t => t.Name == climbableModel.TextureName), climbableModel, Player, this);
                        AddWorldObject(climbable, stillObjModel, i);
                        climbables.Add(climbable);
                        break;
                    case Intent.Boards:
                        var boardsModel = (BoardsObjectModel)stillObjModel;
                        var boardStages = (boardsModel.Stages ?? new List<string>()).Select(n => TexturesRepository.First(t => t.Name == n)).ToList();
                        var boards = new BoardsObject(TexturesRepository.First(t => t.Name == boardsModel.TextureName), boardStages, boardsModel, Player, this);
                        AddWorldObject(boards, stillObjModel, i);
                        break;
                    case Intent.Pickup:
                        var pickupModel = (PickupObjectModel)stillObjModel;
                        var pickup = new PickupObject(TexturesRepository.First(t => t.Name == pickupModel.TextureName), pickupModel, i, Player, this);

                        //--- Taken before the last checkpoint, or a page already in the jolongo from an earlier visit: not built back.
                        bool pageFound = !string.IsNullOrWhiteSpace(pickupModel.Page) && Game2x4.CurrentRun.Pages.Contains(pickupModel.Page);

                        if ((pickupModel.Renews || !Events.HasFired(pickup.Signal)) && !pageFound)
                        {
                            AddWorldObject(pickup, stillObjModel, i);
                        }
                        else if (Game2x4.Trace != null)
                        {
                            Game2x4.Trace.WriteLine("    " + (pickupModel.Id ?? "pickup") + " already taken");
                        }
                        break;
                    case Intent.Pulley:
                        var pulleyModel = (PulleyObjectModel)stillObjModel;
                        var pulley = new PulleyObject(TexturesRepository.First(t => t.Name == pulleyModel.TextureName), pulleyModel, Player, this);

                        //--- Held until its RunsOn fires, unless a checkpoint remembers it already did.
                        if (!string.IsNullOrEmpty(pulleyModel.RunsOn) && !Events.HasFired(pulleyModel.RunsOn))
                        {
                            pulley.Free = false;
                            Events.Subscribe(pulleyModel.RunsOn, () => pulley.Free = true);
                        }

                        AddWorldObject(pulley, stillObjModel, i);
                        sumOfPositionAndTextureWidth = pulley.Position.X + pulley.Texture.Width;
                        this.maxCameraPosition = sumOfPositionAndTextureWidth > this.maxCameraPosition ? sumOfPositionAndTextureWidth : this.maxCameraPosition;
                        break;
                    case Intent.Rope:
                        var ropeModel = (RopeObjectModel)stillObjModel;
                        var rope = new RopeObject(TexturesRepository.First(t => t.Name == ropeModel.TextureName), ropeModel, Player);
                        AddWorldObject(rope, stillObjModel, i);
                        break;
                    case Intent.Pendulum:
                        var pendulumModel = (PendulumObjectModel)stillObjModel;
                        var pendulum = new PendulumObject(TexturesRepository.First(t => t.Name == pendulumModel.TextureName), pendulumModel, Player, this);
                        MotionSignals.Attach(Events, pendulum, pendulumModel);
                        AddWorldObject(pendulum, stillObjModel, i);
                        sumOfPositionAndTextureWidth = pendulum.Position.X + pendulum.Texture.Width;
                        this.maxCameraPosition = sumOfPositionAndTextureWidth > this.maxCameraPosition ? sumOfPositionAndTextureWidth : this.maxCameraPosition;
                        break;
                    case Intent.Door:
                        var doorModel = (DoorObjectModel)stillObjModel;
                        var door = new DoorObject(TexturesRepository.First(t => t.Name == doorModel.TextureName), new Vector2(doorModel.Position.X, doorModel.Position.Y), doorModel.Scale, Player, doorModel, Events, this);
                        AddWorldObject(door, stillObjModel, i);
                        sumOfPositionAndTextureWidth = door.Position.X + door.Texture.Width;
                        this.maxCameraPosition = sumOfPositionAndTextureWidth > this.maxCameraPosition ? sumOfPositionAndTextureWidth : this.maxCameraPosition;
                        break;
                    default:
                        break;
                }
            }

            //--- Culling owns this flag from here on, and it only ever switches off what it last
            //--- switched on. Anything built visible would otherwise never be switched off again.
            for (int i = 0; i < StillObjects.Count; i++)
            {
                StillObjects[i].ActiveInScreen = false;
            }

            visibleSolids.Clear();

            //--- After every car exists, because one may name another further down the file.
            TieRopes();
            TieWheels();
            TieFalls();

            AssignDrawDepths();
            PlaceTreadsOverGround();
            SettleDepths();
            FindSeams();
            solidIndex.Invalidate();
        }

        /// <summary>
        /// Names any spawn point standing inside a solid. A body that starts embedded is ejected along
        /// whichever axis is shallowest, and in a wide platform that is sideways — the player is thrown
        /// hundreds of pixels to its edge, usually into whatever the platform was bridging. The level
        /// validator cannot see this: collider sizes come from textures, which only exist once loaded.
        /// </summary>
        private void CheckSpawnPoints()
        {
            spawnProblems = string.Empty;
            var offenders = new List<string>();

            if (!IsSpawnClear(PlayerStartPosition))
            {
                offenders.Add("PlayerStart at " + Describe(PlayerStartPosition));
            }

            for (int i = 0; i < checkpoints.Count; i++)
            {
                if (!IsSpawnClear(checkpoints[i]))
                {
                    offenders.Add("Checkpoint " + i + " at " + Describe(checkpoints[i]));
                }
            }

            //--- A PutBack is a spawn too: one inside a solid is pushed out whichever way it can go.
            for (int i = 0; i < reactionModels.Count; i++)
            {
                float[] at = reactionModels[i].PutBack;

                if (at != null && at.Length == 2 && !IsSpawnClear(new Vector2(at[0], at[1])))
                {
                    offenders.Add("Reactions[" + i + "] PutBack at " + Describe(new Vector2(at[0], at[1])));
                }
            }

            if (offenders.Count > 0)
            {
                spawnProblems = "Spawn inside a solid: " + string.Join(", ", offenders);

                if (Game2x4.Trace != null)
                {
                    Game2x4.Trace.WriteLine("    " + spawnProblems);
                }
            }

            CheckSpawnsUnderSurfaces();
        }

        /// <summary>
        /// Names any spawn point standing under a traced shape. Not solid, so nothing ejects a body
        /// there, but a piece that runs over as well as under carries several surfaces at one x, and
        /// which of them catches a respawning body is not something the level file can see. In chapter
        /// 08 that put a checkpoint on the inner ramp of a rock, whose only way on is into the hollow
        /// underneath it: fall, respawn, fall, for ever.
        /// </summary>
        private void CheckSpawnsUnderSurfaces()
        {
            var roofed = new List<string>();

            for (int i = 0; i < checkpoints.Count; i++)
            {
                if (RoofedSpawn(checkpoints[i]))
                {
                    roofed.Add("Checkpoint " + i + " at " + Describe(checkpoints[i]));
                }
            }

            if (RoofedSpawn(PlayerStartPosition))
            {
                roofed.Add("PlayerStart at " + Describe(PlayerStartPosition));
            }

            if (roofed.Count == 0)
            {
                return;
            }

            string problem = "Spawn under a surface: " + string.Join(", ", roofed);
            spawnProblems = string.IsNullOrEmpty(spawnProblems) ? problem : spawnProblems + "; " + problem;

            if (Game2x4.Trace != null)
            {
                Game2x4.Trace.WriteLine("    " + problem);
            }
        }

        /// <summary>True when some traced surface passes over this spawn, which means it is inside a shape.</summary>
        private bool RoofedSpawn(Vector2 spawn)
        {
            Rectangle body = SpawnBody(spawn);

            QuerySolids(body, cullCandidates);

            for (int i = 0; i < cullCandidates.Count; i++)
            {
                ISurfaced surfaced = cullCandidates[i] as ISurfaced;

                if (surfaced == null || !cullCandidates[i].IsSolid)
                {
                    continue;
                }

                for (int s = 0; s < surfaced.Surfaces.Count; s++)
                {
                    float lid;

                    if (SurfaceSolver.TryCeilingY(surfaced.Surfaces[s], body, out lid))
                    {
                        return true;
                    }
                }
            }

            return false;
        }

        /// <summary>
        /// True when a body standing here would touch nothing solid. The single test behind both the
        /// build-time report and the refusal to adopt a checkpoint, so the two can never disagree.
        /// </summary>
        private bool IsSpawnClear(Vector2 spawn)
        {
            Rectangle body = SpawnBody(spawn);

            QuerySolids(body, cullCandidates);

            for (int i = 0; i < cullCandidates.Count; i++)
            {
                if (cullCandidates[i].Blocks(body))
                {
                    return false;
                }
            }

            return true;
        }

        /// <summary>
        /// Roughly the player's body at a spawn point. Deliberately narrow: the collider's width
        /// swings with the animation row and is 470 before the first state is read, which would
        /// make every spawn look blocked. Height is what actually buries a body, and that is fixed.
        /// </summary>
        private Rectangle SpawnBody(Vector2 spawn)
        {
            return new Rectangle((int)spawn.X, (int)spawn.Y, 40, (int)Player.FrameSizeY);
        }

        private static string Describe(Vector2 point)
        {
            return (int)point.X + "," + (int)point.Y;
        }

        /// <summary>Adds a built solid and carries its name across, so an emitter can say what it rides.</summary>
        private void AddWorldObject(StillObject solid, SpriteModelBase model, int modelIndex)
        {
            solid.Id = model.Id;
            solid.ModelIndex = modelIndex;

            solid.Cut = model.Cut;
            solid.ShownSpan = model.Shown;
            solid.HiddenSpan = model.Hidden;
            solid.Tint = string.IsNullOrWhiteSpace(model.Tint) ? Color.White : ParseHaze(model.Tint);
            solid.Outside = model.Outside;
            solid.Inside = model.Inside;
            solid.TurnId = model.Turn;
            solid.Slows = model.Slows;
            solid.Grip = model.Grip > 0.0f ? MathHelper.Clamp(model.Grip, 0.05f, 1.0f) : 1.0f;

            if (solid.Grip < 1.0f)
            {
                slicks.Add(solid);
            }

            if (model.Hides)
            {
                covers.Add(solid);
            }

            if (model.Slows > 0.0f)
            {
                muds.Add(solid);
            }

            if (!string.IsNullOrWhiteSpace(model.FrontTexture))
            {
                solid.FrontPlate = TexturesRepository.FirstOrDefault(t => t.Name == model.FrontTexture);
            }

            //--- Every kind of world object passes through here, which is why the capabilities any of
            //--- them can have are wired here rather than in nine constructors that would each have to
            //--- remember. Adding one means writing a capability, not editing this line.
            WorldObjectCapabilities.Apply(solid, model, this);

            Rectangle picture = solid.PictureRectangle;
            Rectangle box = solid.CollisionRectangle;

            if (picture.Left < box.Left - WideBy || picture.Right > box.Right + WideBy)
            {
                drawnWide.Add(solid);
            }

            this.StillObjects.Add(solid);
        }

        private readonly List<StillObject> muds = new List<StillObject>();

        /// <summary>Pictures reaching this far past their solid either side are culled by the picture too.</summary>
        private const int WideBy = 96;
        private readonly List<StillObject> drawnWide = new List<StillObject>();

        //--- What his feet slide on: wet bark, a slick stone. A short list, asked as the mud is.
        private readonly List<StillObject> slicks = new List<StillObject>();

        private readonly List<StillObject> covers = new List<StillObject>();

        /// <summary>True while the middle of him is inside a piece of cover.</summary>
        public bool PlayerHidden()
        {
            Point middle = Player.CollisionRectangle.Center;

            for (int i = 0; i < covers.Count; i++)
            {
                if (!covers[i].Hidden && covers[i].CollisionRectangle.Contains(middle))
                {
                    return true;
                }
            }

            return false;
        }

        /// <summary>True when a solid cover, a barrel or a crate, stands across the line from that light to that point.</summary>
        public bool Shaded(Vector2 from, Vector2 to)
        {
            float length = Vector2.Distance(from, to);
            int steps = System.Math.Max(1, (int)(length / 6.0f));

            for (int i = 0; i < covers.Count; i++)
            {
                StillObject cover = covers[i];
                Rectangle box = cover.CollisionRectangle;

                //--- A doorway is a recess in the house front, not a thing on the street; only solids stand in the way.
                if (cover.Hidden || !cover.IsSolid || box.Contains(from) || box.Contains(to))
                {
                    continue;
                }

                for (int s = 1; s < steps; s++)
                {
                    Vector2 p = Vector2.Lerp(from, to, s / (float)steps);

                    if (box.Contains((int)p.X, (int)p.Y))
                    {
                        return true;
                    }
                }
            }

            return false;
        }

        /// <summary>How far a light at that point carries along that side before a solid cover stops it, up to reach.</summary>
        public float LightReach(Vector2 from, int side, float reach)
        {
            float nearest = reach;

            for (int i = 0; i < covers.Count; i++)
            {
                Rectangle box = covers[i].CollisionRectangle;

                if (covers[i].Hidden || !covers[i].IsSolid || from.Y < box.Top || from.Y > box.Bottom)
                {
                    continue;
                }

                float ahead = side > 0 ? box.Left - from.X : from.X - box.Right;

                if (ahead >= 0.0f && ahead < nearest)
                {
                    nearest = ahead;
                }
            }

            return nearest;
        }

        //--- What else holds his feet: a machine's pool of miel de purga.
        private readonly List<Creatures.IHoldsFeet> holds = new List<Creatures.IHoldsFeet>();

        public void AddHold(Creatures.IHoldsFeet hold)
        {
            holds.Add(hold);
        }

        /// <summary>The share of his jump the ground under these feet leaves him: 1 off anything that holds them.</summary>
        public float JumpAt(Rectangle body)
        {
            Rectangle feet = new Rectangle(body.X, body.Bottom - 2, body.Width, 10);
            float jump = 1.0f;
            for (int i = 0; i < holds.Count; i++)
            {
                jump = System.Math.Min(jump, holds[i].JumpAt(feet));
            }

            return jump;
        }

        /// <summary>The share of his top speed the ground under these feet leaves him: 1 off the mud.</summary>
        public float MudAt(Rectangle body)
        {
            Rectangle feet = new Rectangle(body.X, body.Bottom - 2, body.Width, 10);
            float keep = 1.0f;

            for (int i = 0; i < holds.Count; i++)
            {
                keep = System.Math.Min(keep, holds[i].KeepAt(feet));
            }

            for (int i = 0; i < muds.Count; i++)
            {
                if (!muds[i].Broken && !muds[i].Hidden && muds[i].CollisionRectangle.Intersects(feet))
                {
                    keep = System.Math.Min(keep, muds[i].Slows);
                }
            }

            return keep;
        }

        /// <summary>How well the top under these feet holds them, 0 to 1: 1 off anything slick.</summary>
        public float GripAt(Rectangle body)
        {
            float grip = 1.0f;

            for (int i = 0; i < slicks.Count; i++)
            {
                Rectangle top = slicks[i].CollisionRectangle;

                //--- His feet on its top, not his shoulder against its side: leaning on a log does not stand him on it.
                bool on = body.Right > top.Left && body.Left < top.Right && System.Math.Abs(body.Bottom - top.Top) <= 6;

                if (!slicks[i].Broken && !slicks[i].Hidden && on)
                {
                    grip = System.Math.Min(grip, slicks[i].Grip);
                }
            }

            return grip;
        }

        //--- Kept apart from the solids so asking "am I in water" is a walk of two or three volumes
        //--- rather than a broadphase query that would have to be told water is not a wall.
        private readonly List<WaterObject> waters = new List<WaterObject>();

        //--- Like the water, a short list asked directly rather than a broadphase told a vine is not a wall.
        private readonly List<ClimbableObject> climbables = new List<ClimbableObject>();

        private readonly List<FenceObject> fences = new List<FenceObject>();
        private readonly List<WheelObject> wheels = new List<WheelObject>();

        /// <summary>The fence whose mesh this body is beside, within reach of its line and level with some of it; null when none.</summary>
        public FenceObject FenceNear(Rectangle body, int reach)
        {
            for (int i = 0; i < fences.Count; i++)
            {
                Rectangle line = fences[i].CollisionRectangle;
                int gap = body.Center.X < fences[i].LineX ? line.Left - body.Right : body.Left - line.Right;

                if (gap <= reach && gap >= -4 && body.Bottom > line.Top && body.Top < line.Bottom && !fences[i].Hidden)
                {
                    return fences[i];
                }
            }

            return null;
        }

        /// <summary>Each wheel to the carriage it names.</summary>
        private void TieWheels()
        {
            for (int i = 0; i < wheels.Count; i++)
            {
                WheelObjectModel model = StillObjectModels[wheels[i].ModelIndex] as WheelObjectModel;
                CarriageObject carriage = model == null ? null : FindWorldObject(model.Drives) as CarriageObject;

                if (carriage != null)
                {
                    wheels[i].Drives = carriage;
                    carriage.WoundBy = wheels[i];
                }
            }
        }

        /// <summary>The climbable whose reach this body is in, or null: its middle over the volume and some of it level with it.</summary>
        public ClimbableObject ClimbableAt(Rectangle body)
        {
            for (int i = 0; i < climbables.Count; i++)
            {
                Rectangle volume = climbables[i].CollisionRectangle;

                if (body.Center.X >= volume.Left - ClimbReach && body.Center.X <= volume.Right + ClimbReach
                    && body.Bottom > volume.Top && body.Top < volume.Bottom && !climbables[i].Hidden && climbables[i].Climbable)
                {
                    return climbables[i];
                }
            }

            return null;
        }

        /// <summary>How far to either side of a vine his middle may be and still reach it.</summary>
        private const int ClimbReach = 12;

        /// <summary>The water this body is in, or null. A chapter has a handful of volumes at most.</summary>
        public WaterObject WaterAt(Rectangle body)
        {
            for (int i = 0; i < waters.Count; i++)
            {
                if (waters[i].Holds(body))
                {
                    return waters[i];
                }
            }

            return null;
        }

        /// <summary>The water a floating body is carried by: the one under its middle, where it lies across two; else any it is in.</summary>
        public WaterObject WaterUnder(Rectangle body)
        {
            WaterObject any = null;

            for (int i = 0; i < waters.Count; i++)
            {
                Rectangle pool = waters[i].CollisionRectangle;

                if (!waters[i].Holds(body))
                {
                    continue;
                }

                if (body.Center.X >= pool.Left && body.Center.X < pool.Right)
                {
                    return waters[i];
                }

                any ??= waters[i];
            }

            return any;
        }

        /// <summary>Ties each pulley car to the one its model named, once they have all been built.</summary>
        private void TieRopes()
        {
            for (int i = 0; i < StillObjectModels.Count; i++)
            {
                PulleyObjectModel model = StillObjectModels[i] as PulleyObjectModel;

                if (model == null || string.IsNullOrWhiteSpace(model.Ropes))
                {
                    continue;
                }

                PulleyObject near = FindWorldObject(model.Id) as PulleyObject;
                PulleyObject far = FindWorldObject(model.Ropes) as PulleyObject;

                //--- A name that matches nothing leaves the car inert rather than throwing; the
                //--- validator says so, which is the only place it can be seen before it is played.
                if (near != null && far != null && !ReferenceEquals(near, far))
                {
                    near.Ropes(far);
                }
            }
        }

        /// <summary>The solid a level file named, or null. Only used while building, so a scan is fine.</summary>
        /// <summary>A solid's box changed where it stands, a log fallen across a pit: the broadphase is built again.</summary>
        public void SolidsChanged()
        {
            solidIndex.Invalidate();
        }

        private StillObject FindWorldObject(string id)
        {
            for (int i = 0; i < StillObjects.Count; i++)
            {
                if (string.Equals(StillObjects[i].Id, id, StringComparison.OrdinalIgnoreCase))
                {
                    return StillObjects[i];
                }
            }

            return null;
        }

        /// <summary>
        /// Gives every world object its own sort depth. They all drew at 0.1, and the batch's
        /// sort is unstable, so two overlapping props had no fixed order and swapped between
        /// frames as the culled set changed. Later in the file now means nearer the camera.
        /// </summary>
        private void AssignDrawDepths()
        {
            //--- Spread is scaled by the count, so no object can ever drift out of its band.
            float spread = StillObjects.Count > 1 ? DepthBandWidth / (StillObjects.Count - 1) : 0.0f;

            for (int i = 0; i < StillObjects.Count; i++)
            {
                StillObjects[i].DrawDepth = DepthBandFor(StillObjects[i].Intent) - (i * spread);
            }
        }

        /// <summary>How far inside its band an object may be nudged; bands sit 0.01 apart.</summary>
        private const float DepthBandWidth = 0.008f;

        /// <summary>Which band a world object draws in. Sprites are at 0 and trigger art at 0.1485, set into the ground behind this band.</summary>
        private static float DepthBandFor(Intent intent)
        {
            switch (intent)
            {
                //--- The two things the player acts on sit in front of the scenery they stand against.
                case Intent.Pushable:
                    return 0.10f;

                case Intent.Door:
                case Intent.Boards:
                    return 0.11f;

                default:
                    return 0.14f;
            }
        }

        public void LoadActors()
        {
            //--- A chapter that ends through a reaction has no legacy actors and no LevelActors block.
            if (this.LevelActorModels == null)
            {
                return;
            }

            //--- LEVEL ACTORS - Level logic objects
            foreach (var spriteModel in this.LevelActorModels)
            {
                if (spriteModel.Texture == null)
                {
                    var texture = Content.Load<Texture2D>(@"images\" + spriteModel.TextureName);
                    spriteModel.Texture = texture;
                }

                if (spriteModel.TextureName == "SP006ND")
                {
                    this.LevelStep1Actor = new HintFriendAutomatedSprite(
                        spriteModel.Texture,
                        spriteModel.Positions.First(),
                        spriteModel.FrameSize,
                        10,
                        new Point(0, 0),
                        spriteModel.SheetSize,
                        Vector2.Zero,
                        spriteModel.MillisecondsPerFrame,
                        spriteModel.CollisionCueName,
                        spriteModel.Scale,
                        this.Player,
                        this);
                }
                else if (spriteModel.TextureName == "SP008ORCH")
                {
                    this.LevelEndActor = new WarpFriendAutomatedSprite(
                        spriteModel.Texture,
                        spriteModel.Positions.First(),
                        spriteModel.FrameSize,
                        10,
                        new Point(0, 0),
                        spriteModel.SheetSize,
                        Vector2.Zero,
                        spriteModel.MillisecondsPerFrame,
                        spriteModel.CollisionCueName,
                        spriteModel.Scale,
                        this.Player,
                        this);
                }
            }
        }

        public void LoadEnemies()
        {
            Vector2 speed = Vector2.Zero;
            switch (Game2x4.rnd.Next(2))
            {
                case 0:
                    speed = new Vector2(Game2x4.rnd.Next(55, 99), 0);
                    break;
                case 1:
                    speed = new Vector2(-Game2x4.rnd.Next(55, 99), 0);
                    break;
            }

            if (this.EnemySprites.Any())
            {
                this.EnemySprites.Clear();
            }

            foreach (var spriteModel in this.AnimatedSpriteModels)
            {
                if (spriteModel.Texture == null)
                {
                    var texture = Content.Load<Texture2D>(@"images\" + spriteModel.TextureName);
                    spriteModel.Texture = texture;
                }

                // sprites with fixed positions
                if (!spriteModel.Positions.Any())
                {
                    continue;
                }

                //--- Held back until its signal lands, so a chapter can put an enemy in a room the player has already passed.
                if (!string.IsNullOrWhiteSpace(spriteModel.SpawnsOn))
                {
                    AnimatedSpriteModel held = spriteModel;
                    Vector2 heldSpeed = speed;
                    Events.Subscribe(held.SpawnsOn, () => SpawnEnemies(held, heldSpeed));
                    continue;
                }

                SpawnEnemies(spriteModel, speed);
            }
        }

        /// <summary>
        /// What an actor moves at. A character may name its own; without one it gets the level's
        /// random walker speed, which is a third of the player's and cannot chase anything.
        /// </summary>
        private static Vector2 SpeedFor(Character character, Vector2 fallback)
        {
            return character != null && character.Speed > 0.0f ? new Vector2(character.Speed, 0.0f) : fallback;
        }

        /// <summary>Places every authored instance of one enemy model into the world.</summary>
        private void SpawnEnemies(AnimatedSpriteModel spriteModel, Vector2 speed)
        {
            foreach (var position in spriteModel.Positions)
            {
                int before = this.EnemySprites.Count;

                if (spriteModel.Intent == Intent.Foe)
                {
                    this.EnemySprites.Add(
                        new AutomatedSprite(
                            spriteModel.Texture,
                            position,
                            spriteModel.FrameSize,
                            10,
                            new Point(0, 0),
                            spriteModel.SheetSize,
                            speed,
                            spriteModel.MillisecondsPerFrame,
                            spriteModel.CollisionCueName,
                            spriteModel.Scale,
                            this.Player,
                            this));
                }
                else if (spriteModel.Intent == Intent.EvolvedFoe)
                {
                    this.EnemySprites.Add(
                        new EvolvedAutomatedSprite(
                            spriteModel.Texture,
                            spriteModel.Character,
                            position,
                            7,
                            new Point(0, 0),
                            SpeedFor(spriteModel.Character, speed),
                            this.Player,
                            this));
                }

                //--- Named by the sheet and the spot the file put it in, which is stable across a
                //--- rebuild, so a checkpoint can record that this one had already been killed.
                if (this.EnemySprites.Count > before)
                {
                    this.EnemySprites[this.EnemySprites.Count - 1].SpawnId =
                        spriteModel.TextureName + "@" + (int)position.X + "," + (int)position.Y;

                    //--- Each its own depth, just behind him (he is at 0.02, as a foe was): two at one depth swap as they cross.
                    this.EnemySprites[this.EnemySprites.Count - 1].DrawDepth += this.EnemySprites.Count * Depths.Slot;
                }
            }
        }

        /// <summary>
        /// Records what the chapter has become, so a death does not undo it. Signals cover what has
        /// happened; a moved crate, a spent one-shot and a killed actor are state no signal expresses.
        /// </summary>
        private void RecordChapterMemory()
        {
            memory.Clear();
            memory.Recorded = true;
            memory.Signals.AddRange(Events.Fired);

            //--- Only what can actually move is worth remembering. A wall is where the file put it.
            for (int i = 0; i < StillObjects.Count; i++)
            {
                StillObject solid = StillObjects[i];

                if (solid.ModelIndex >= 0 && solid is PushableObject)
                {
                    memory.MovedSolids[solid.ModelIndex] = solid.Position;
                }
            }

            //--- Anything the file authored as pushable that is no longer here has left the world.
            for (int i = 0; i < StillObjectModels.Count; i++)
            {
                if (StillObjectModels[i].Intent == Intent.Pushable && !memory.MovedSolids.ContainsKey(i))
                {
                    memory.GoneSolids.Add(i);
                }
            }

            for (int i = 0; i < triggers.Count; i++)
            {
                if (triggers[i].Spent)
                {
                    memory.SpentTriggers.Add(i);
                }
            }

            //--- Dead is the absence of a live one, since a killed actor is simply removed.
            foreach (AnimatedSpriteModel model in AnimatedSpriteModels)
            {
                foreach (Vector2 position in model.Positions)
                {
                    string id = model.TextureName + "@" + (int)position.X + "," + (int)position.Y;

                    if (!EnemySprites.Any(e => e.SpawnId == id))
                    {
                        memory.DeadActors.Add(id);
                    }
                }
            }

            if (Game2x4.Trace != null)
            {
                Game2x4.Trace.WriteLine("    checkpoint recorded: " + memory.Signals.Count + " signals, "
                    + memory.MovedSolids.Count + " movable solids, " + memory.GoneSolids.Count + " gone, "
                    + memory.SpentTriggers.Count + " spent triggers, " + memory.DeadActors.Count + " dead actors");
            }
        }

        /// <summary>Puts a rebuilt chapter back into the state the last checkpoint saw.</summary>
        private void ApplyChapterMemory()
        {
            if (!memory.Recorded)
            {
                return;
            }

            for (int i = StillObjects.Count - 1; i >= 0; i--)
            {
                StillObject solid = StillObjects[i];

                if (solid.ModelIndex < 0)
                {
                    continue;
                }

                if (memory.GoneSolids.Contains(solid.ModelIndex))
                {
                    StillObjects.RemoveAt(i);
                    continue;
                }

                Vector2 where;
                if (memory.MovedSolids.TryGetValue(solid.ModelIndex, out where))
                {
                    solid.Position = where;
                }
            }

            //--- Positions changed under it, and a mover may have been removed outright.
            solidIndex.Invalidate();

            for (int i = 0; i < triggers.Count; i++)
            {
                if (memory.SpentTriggers.Contains(i))
                {
                    triggers[i].MarkSpent();
                }
            }

            for (int i = EnemySprites.Count - 1; i >= 0; i--)
            {
                if (EnemySprites[i].SpawnId != null && memory.DeadActors.Contains(EnemySprites[i].SpawnId))
                {
                    EnemySprites.RemoveAt(i);
                }
            }

            if (Game2x4.Trace != null)
            {
                Game2x4.Trace.WriteLine("    chapter memory restored: " + memory.MovedSolids.Count + " movable solids, "
                    + memory.GoneSolids.Count + " gone, " + memory.SpentTriggers.Count + " spent triggers, "
                    + memory.DeadActors.Count + " dead actors");
            }
        }

        /// <summary>The chapter as the save keeps it: where he comes back, and what the last checkpoint saw.</summary>
        public void WriteInto(SaveGame save)
        {
            save.Respawn = PlayerStartPosition;
            save.NextCheckpoint = nextCheckpoint;
            save.Remember(memory);
        }

        /// <summary>Opens the chapter as a save left it: the checkpoint's memory restored and him at its respawn.</summary>
        public void Resume(SaveGame save)
        {
            save.Restore(memory);
            PlayerStartPosition = save.Respawn;
            nextCheckpoint = Math.Min(Math.Max(0, save.NextCheckpoint), checkpoints.Count);
            RestartFromCheckpoint();
        }

        /// <summary>Back to the last checkpoint as a death takes him, without costing a life. The way out of a puzzle left unsolvable.</summary>
        public void RestartFromCheckpoint()
        {
            RestartLevel();
            Player.Respawn();
        }

        public void RestartLevel()
        {
            HitStop.Clear();
            AudioManager.StopTrack();
            this.Menu.Show(StatusShowingType.All);

            //--- Rebuilt from the models rather than patched, so a pushed crate, an opened door,
            //--- a fired trigger and a broken object all return to how the level file describes them.
            this.EnemiesProjectiles.Clear();
            this.ParticleEngines.Clear();
            this.Events.Clear();
            this.SeedRememberedSignals();

            this.shake = 0.0f;
            this.focusRemaining = 0.0f;
            this.focusBlend = 0.0f;
            this.chapterEndRequested = false;
            this.lastSafeGround = null;

            this.MapWorldObjects();
            this.BuildTriggers();
            this.BuildReactions();
            this.BuildEmitters();

            this.LoadActors();
            this.LoadEnemies();

            //--- After everything is rebuilt from the file, put back what the chapter had become:
            //--- where a crate was pushed to, which one-shots were spent, which actors were killed.
            this.ApplyChapterMemory();

            this.ControlWorldObjectsDrawingActivation();

            AudioManager.PlayTrack(CueName);
            Game2x4.SecondaryConsole = string.Empty;
        }

        private void ResetSpawnTime()
        {
            nextSpawnTime = Game2x4.rnd.Next(enemySpawnMinMilliseconds, enemySpawnMaxMilliseconds);
        }

        //--- Spawn sprites
        #region Spawn
        private void SpawnNeutral()
        {
            Vector2 speed = Vector2.Zero;
            Vector2 position = Vector2.Zero;
            // Default frame size
            Point frameSize = new Point(33, 33);

            switch (Game2x4.rnd.Next(2))
            {
                case 0: // LEFT to RIGHT
                    position = new Vector2(cameraPosition - frameSize.X, Game2x4.rnd.Next(33, viewport.Height - 399));
                    speed = new Vector2(Game2x4.rnd.Next(enemyMinSpeed, enemyMaxSpeed), 0);
                    break;
                case 1: // RIGHT to LEFT
                    position = new Vector2(cameraPosition + viewport.Width, Game2x4.rnd.Next(33, viewport.Height - 399));
                    speed = new Vector2(-Game2x4.rnd.Next(enemyMinSpeed, enemyMaxSpeed), 0);
                    break;
            }

            //--- Two background birds, drawn on the same weighting the mix has always used. The aura's
            //--- sheet is deliberately not among them: it belongs to the scripted encounter.
            bool common = Game2x4.rnd.Next(100) < likelihoodAutomated;
            AnimatedSpriteModel spriteModel = NeutralModel(common ? "ESP003DKB" : "ESP008DK");

            if (spriteModel != null)
            {
                NeutralSprites.Add(new FlyingSprite(spriteModel.Texture, position, spriteModel.FrameSize, 10, new Point(0, 0), spriteModel.SheetSize, speed, common ? 55 : 36, "smw_break_block", spriteModel.Scale));
            }
        }

        /// <summary>An ambient neutral's sheet, named under --trace: one the level never declared is skipped in silence.</summary>
        private AnimatedSpriteModel NeutralModel(string textureName)
        {
            AnimatedSpriteModel model = AnimatedSpriteModels.FirstOrDefault(SM => SM.TextureName == textureName);

            if (Game2x4.Trace != null)
            {
                Game2x4.Trace.WriteLine("    neutral " + textureName + (model == null ? " NOT DECLARED" : string.Empty) + ", " + NeutralSprites.Count + " aloft");
            }

            return model;
        }

        protected void AdjustSpawnTimes(GameTime gameTime)
        {
            // If the spawn max time is > 500 milliseconds,
            // decrease the spawn time if it is time to do
            // so based on the spawn-timer variables
            if (enemySpawnMaxMilliseconds > 500)
            {
                timeSinceLastSpawnTimeChange += gameTime.ElapsedGameTime.Milliseconds;
                if (timeSinceLastSpawnTimeChange > nextSpawnTimeChange)
                {
                    timeSinceLastSpawnTimeChange -= nextSpawnTimeChange;
                    if (enemySpawnMaxMilliseconds > 1000)
                    {
                        enemySpawnMaxMilliseconds -= 100;
                        enemySpawnMinMilliseconds -= 100;
                    }
                    else
                    {
                        enemySpawnMaxMilliseconds -= 10;
                        enemySpawnMinMilliseconds -= 10;
                    }

                    //--- The min falls with the max but has no guard of its own, so it used to cross
                    //--- zero and hand rnd.Next a negative interval, which spawns on the next frame.
                    if (enemySpawnMinMilliseconds < spawnFloorMilliseconds)
                    {
                        enemySpawnMinMilliseconds = spawnFloorMilliseconds;
                    }
                }
            }
        }
        # endregion
    }
}
