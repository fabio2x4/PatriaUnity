using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using Microsoft.Xna.Framework;
using PMGuanabo2x4.Models;
using PMGuanabo2x4.WorldObjects.Capabilities;

namespace PMGuanabo2x4.Services.Levels
{
    /// <summary>
    /// Checks hand-edited level files for mistakes the game would otherwise swallow in silence.
    /// </summary>
    public static class LevelValidator
    {
        /// <summary>Every chapter slot the game can hold. Absent files are skipped, so this is just the range.</summary>
        private static readonly GameLevel[] AuthoredLevels = Array.FindAll(Patria.Xna.Polyfills.Values<GameLevel>(), level => level != GameLevel.Start);

        /// <summary>
        /// Problems found in the most recent run, for the debug console.
        /// </summary>
        public static int LastProblemCount { get; private set; }

        /// <summary>Problems per chapter from the most recent run; a chapter with none is absent.</summary>
        private static readonly Dictionary<GameLevel, int> problemsByLevel = new Dictionary<GameLevel, int>();

        /// <summary>Problems the most recent run found in one chapter.</summary>
        public static int ProblemsIn(GameLevel level)
        {
            return problemsByLevel.TryGetValue(level, out int count) ? count : 0;
        }

        /// <summary>
        /// Every signal any chapter publishes, so a trigger condition may name one a previous
        /// chapter fired and had remembered. Filled by ValidateAll; empty for a standalone
        /// Validate, which only makes the check stricter.
        /// </summary>
        private static readonly HashSet<string> publishedAnywhere = new HashSet<string>(StringComparer.OrdinalIgnoreCase);

        /// <summary>
        /// Validates every level file present and writes a .warnings file beside any that has
        /// problems, deleting stale ones. Called at startup so a mistake in a later chapter is
        /// reported before the player ever walks to it.
        /// </summary>
        public static void ValidateAll()
        {
            LastProblemCount = 0;
            problemsByLevel.Clear();
            CollectPublishedSignals();

            foreach (GameLevel level in AuthoredLevels)
            {
                if (!LevelSerializer.Exists(level))
                {
                    continue;
                }

                string loadError;
                LevelBuildCommand command = LevelSerializer.Load(level, out loadError);
                string path = LevelSerializer.PathFor(level) + ".warnings";

                if (command == null)
                {
                    // The load itself failed; LevelSerializer already wrote a .error file.
                    continue;
                }

                List<string> problems = Validate(command);
                LastProblemCount += problems.Count;
                if (problems.Count > 0)
                {
                    problemsByLevel[level] = problems.Count;
                }

                if (ContentPaths.Packed)
                {
                    continue;
                }

                try
                {
                    if (problems.Count == 0)
                    {
                        if (File.Exists(path))
                        {
                            File.Delete(path);
                        }
                    }
                    else
                    {
                        File.WriteAllLines(path, problems);
                    }
                }
                catch
                {
                    // Reporting must never take the game down.
                }
            }
        }

        /// <summary>Reads every level once for the signals it publishes, before any of them is validated.</summary>
        private static void CollectPublishedSignals()
        {
            publishedAnywhere.Clear();

            foreach (GameLevel level in AuthoredLevels)
            {
                string error;
                LevelBuildCommand command = LevelSerializer.Exists(level) ? LevelSerializer.Load(level, out error) : null;

                if (command == null)
                {
                    continue;
                }

                if (command.Triggers != null)
                {
                    foreach (TriggerModel trigger in command.Triggers)
                    {
                        Add(publishedAnywhere, trigger.OnEnter);
                        Add(publishedAnywhere, trigger.OnExit);
                        Add(publishedAnywhere, trigger.OnFallIn);
                        Add(publishedAnywhere, trigger.OnUse);
                        foreach (string lack in trigger.LackingSignals())
                        {
                            Add(publishedAnywhere, lack);
                        }
                    }
                }

                if (command.Reactions != null)
                {
                    foreach (ReactionModel reaction in command.Reactions)
                    {
                        Add(publishedAnywhere, reaction.Publish);
                    }
                }
            }
        }

        private static void Add(HashSet<string> into, string signal)
        {
            if (!string.IsNullOrWhiteSpace(signal))
            {
                into.Add(signal);
            }
        }

        /// <summary>
        /// Every problem found in one level, as readable lines.
        /// </summary>
        public static List<string> Validate(LevelBuildCommand command)
        {
            var problems = new List<string>();

            if (command == null)
            {
                problems.Add("level is empty");
                return problems;
            }

            if (command.BackGroundList == null || command.BackGroundList.Count == 0)
            {
                problems.Add("no background layers");
            }
            else
            {
                for (int i = 0; i < command.BackGroundList.Count; i++)
                {
                    float fade = command.BackGroundList[i].Fade;

                    if (fade < 0f || fade > 1f)
                    {
                        problems.Add("BackGroundList[" + i + "]: Fade is " + fade + ", outside 0-1");
                    }

                    foreach (var (field, span) in new[] { ("Shown", command.BackGroundList[i].Shown), ("Hidden", command.BackGroundList[i].Hidden) })
                    {
                        if (span != null && (span.Length != 3 || span[1] <= span[0] || span[2] <= 0f))
                        {
                            problems.Add("BackGroundList[" + i + "]: " + field + " is not [from, to, fall] with to past from and fall over 0");
                        }
                    }

                    //--- Layer art is looked for in the chapter's folder and then in the shared one, so a
                    //--- misspelt name is not a missing file anywhere obvious: it is a crash on entry.
                    List<string> names = command.BackGroundList[i].TexturesNames;

                    for (int t = 0; names != null && t < names.Count; t++)
                    {
                        if (!Level.HasAsset(Level.LayerAsset(command.LevelContentLocation, names[t])))
                        {
                            problems.Add("BackGroundList[" + i + "]: no layer texture \"" + names[t]
                                + "\" in " + Level.SharedLayerFolder + "\\" + command.LevelContentLocation
                                + " or in " + Level.SharedLayerFolder);
                        }
                    }
                }
            }

            //--- A colour that will not parse silently becomes the paper ink, which is not obviously wrong on screen.
            foreach (HazeSpanModel span in command.Hazes ?? new List<HazeSpanModel>())
            {
                if (string.IsNullOrWhiteSpace(span.Color) || !LooksLikeHex(span.Color) || span.To <= span.From)
                {
                    problems.Add("Hazes [" + span.From + ", " + span.To + "]: needs To past From and a #RRGGBB Color");
                }
            }

            if (!string.IsNullOrWhiteSpace(command.Haze) && !LooksLikeHex(command.Haze))
            {
                problems.Add("Haze \"" + command.Haze + "\" is not a #RRGGBB colour; the paper ink will be used");
            }

            ValidateEnding(command, problems);
            ValidateWorldObjects(command, problems);
            ValidateSignals(command, problems);
            ValidateCheckpoints(command, problems);
            ValidatePits(command, problems);
            ValidateDepthProps(command, problems);
            return problems;
        }

        /// <summary>A depth prop is scenery and never collides, so anything asking it to be hit, stood on or hurt by is silence.</summary>
        private static void ValidateDepthProps(LevelBuildCommand command, List<string> problems)
        {
            if (command.WorldObjects == null)
            {
                return;
            }

            for (int i = 0; i < command.WorldObjects.Count; i++)
            {
                StillObjectModel prop = command.WorldObjects[i] as StillObjectModel;
                MistObjectModel mist = command.WorldObjects[i] as MistObjectModel;
                string name = "WorldObjects[" + i + "]" + (command.WorldObjects[i].Id == null ? string.Empty : " (" + command.WorldObjects[i].Id + ")");

                if (mist != null && (mist.Size.X <= 0 || mist.Size.Y <= 0))
                {
                    problems.Add(name + ": a mist band needs a Size, or it covers nothing");
                }

                if (command.WorldObjects[i] is LeavesObjectModel leaves && (leaves.Size.X <= 0 || leaves.Size.Y <= 0))
                {
                    problems.Add(name + ": leaves need a Size, its width where they start and its height down to the ground");
                }

                if (prop != null && !string.IsNullOrWhiteSpace(prop.Foot) && !prop.Tall)
                {
                    problems.Add(name + ": Foot is only read on a Tall prop");
                }

                if (prop != null && !string.IsNullOrWhiteSpace(prop.HazeColor) && !LooksLikeHex(prop.HazeColor))
                {
                    problems.Add(name + ": HazeColor \"" + prop.HazeColor + "\" is not a #RRGGBB colour; the chapter's haze will be used");
                }

                if (prop == null || prop.Depth == 0.0f || prop.Depth == 1.0f)
                {
                    continue;
                }

                string where = "WorldObjects[" + i + "]" + (prop.Id == null ? string.Empty : " (" + prop.Id + ")");

                if (prop.Depth < 0.0f)
                {
                    problems.Add(where + ": Depth is " + prop.Depth + "; 1 is the world, under 1 behind it, over 1 in front");
                }

                if (prop.Intent != Intent.Still)
                {
                    problems.Add(where + ": Depth is only read on a plain \"still\" object with Intent Still");
                }

                if (prop.Toughness != 0 || prop.Hurts != 0 || prop.Give != 0.0f || !string.IsNullOrWhiteSpace(prop.HiddenUntil) || !string.IsNullOrWhiteSpace(prop.BreaksOn))
                {
                    problems.Add(where + ": a Depth prop is scenery and never collides, so its Toughness, Hurts, Give, HiddenUntil or BreaksOn does nothing");
                }
            }
        }

        /// <summary>A pit with no width can never be fallen into, and two that overlap are one pit written twice.</summary>
        private static void ValidatePits(LevelBuildCommand command, List<string> problems)
        {
            if (command.BottomY.HasValue && command.BottomY.Value <= 768.0f)
            {
                problems.Add("BottomY is " + command.BottomY.Value + ", no deeper than one screen (768), so it changes nothing");
            }

            if (command.Pits == null)
            {
                return;
            }

            if (command.EveryGapIsAPit && command.Pits.Count > 0)
            {
                problems.Add("EveryGapIsAPit is set, so the " + command.Pits.Count + " authored Pits change nothing");
            }

            for (int i = 0; i < command.Pits.Count; i++)
            {
                PitModel pit = command.Pits[i];

                if (pit == null || pit.Width <= 0.0f)
                {
                    problems.Add("Pits[" + i + "] has no width, so nothing can fall into it");
                    continue;
                }

                for (int j = i + 1; j < command.Pits.Count; j++)
                {
                    PitModel other = command.Pits[j];

                    if (other != null && other.Width > 0.0f && pit.X < other.X + other.Width && other.X < pit.X + pit.Width)
                    {
                        problems.Add("Pits[" + i + "] and Pits[" + j + "] overlap; make them one");
                    }
                }
            }
        }

        /// <summary>The legacy chapter-end actor, matched by texture name in <see cref="Level.LoadActors"/>.</summary>
        private const string WarpActorTexture = "SP008ORCH";

        /// <summary>
        /// A chapter needs a way out. Either the old warp actor is present, or a reaction ends it.
        /// Without one the player can walk the whole chapter and simply have nowhere to go, which
        /// looks like a level design problem rather than a missing line in the file.
        /// </summary>
        private static void ValidateEnding(LevelBuildCommand command, List<string> problems)
        {
            bool hasWarpActor = false;

            if (command.LevelActors != null)
            {
                for (int i = 0; i < command.LevelActors.Count && !hasWarpActor; i++)
                {
                    hasWarpActor = string.Equals(command.LevelActors[i].TextureName, WarpActorTexture, StringComparison.OrdinalIgnoreCase);
                }
            }

            bool endsOnSignal = false;

            if (command.Reactions != null)
            {
                for (int i = 0; i < command.Reactions.Count && !endsOnSignal; i++)
                {
                    endsOnSignal = command.Reactions[i].EndsChapter;
                }
            }

            if (!hasWarpActor && !endsOnSignal)
            {
                problems.Add("nothing ends this chapter: no " + WarpActorTexture
                    + " in LevelActors and no reaction with EndsChapter");
            }

            //--- Weather is a fraction, and a chapter that asked for 85 would emit until it stopped.
            if (command.Chapter != null && (command.Chapter.Rain < 0.0f || command.Chapter.Rain > 1.0f))
            {
                problems.Add("Chapter.Rain is " + command.Chapter.Rain + "; it is how hard it rains, 0 to 1");
            }

            //--- A wait, so negative has no meaning; anything under a second is one long flicker.
            if (command.Chapter != null && (command.Chapter.Lightning < 0.0f || (command.Chapter.Lightning > 0.0f && command.Chapter.Lightning < 1.0f)))
            {
                problems.Add("Chapter.Lightning is " + command.Chapter.Lightning + "; it is the seconds between strikes, zero or at least 1");
            }

            if (command.Chapter != null && (command.Chapter.Dust < 0.0f || command.Chapter.Dust > 1.0f || command.Chapter.Light < 0.0f || command.Chapter.Light > 1.0f))
            {
                problems.Add("Chapter.Dust is " + command.Chapter.Dust + " and Chapter.Light " + command.Chapter.Light + "; both are 0 to 1");
            }

            if (!string.IsNullOrWhiteSpace(command.Chapter?.Opening) && !Presentation.Scene.Exists(command.Chapter.Opening))
            {
                problems.Add("Chapter.Opening names \"" + command.Chapter.Opening + "\", but there is no Content/Scenes/" + command.Chapter.Opening + ".json");
            }

            ValidateBackpack(command, problems);
        }

        /// <summary>Every item and page a level names must be in Content/Items.json, or it is taken as nothing and gates nothing open.</summary>
        private static void ValidateBackpack(LevelBuildCommand command, List<string> problems)
        {
            void Item(string id, string where)
            {
                if (!string.IsNullOrWhiteSpace(id) && Backpack.Item(id) == null)
                {
                    problems.Add(where + " names item \"" + id + "\", which is not in Content/Items.json");
                }
            }

            void Hand(string id, string where)
            {
                if (!string.IsNullOrWhiteSpace(id) && Backpack.Hand(id) == null)
                {
                    problems.Add(where + " names \"" + id + "\" to hold, which is not in Content/Items.json Held");
                }
            }

            foreach (string id in command.Chapter?.Carries ?? new List<string>())
            {
                Item(id, "Chapter.Carries");
            }

            for (int i = 0; command.Triggers != null && i < command.Triggers.Count; i++)
            {
                foreach (string item in command.Triggers[i].RequiredItems)
                {
                    Item(item, "Triggers[" + i + "] RequiresItem");
                }
                Item(command.Triggers[i].Spends, "Triggers[" + i + "] Spends");
                Hand(command.Triggers[i].Holding, "Triggers[" + i + "] Holding");

                if (!string.IsNullOrWhiteSpace(command.Triggers[i].Spends) && Backpack.Item(command.Triggers[i].Spends) is ItemModel spent && !spent.Spent)
                {
                    problems.Add("Triggers[" + i + "] Spends \"" + command.Triggers[i].Spends + "\", which is kept, not spent: mark it Spent in Content/Items.json");
                }

                if (command.Triggers[i].TakesHeld && string.IsNullOrWhiteSpace(command.Triggers[i].Holding))
                {
                    problems.Add("Triggers[" + i + "] TakesHeld with no Holding, so it takes nothing");
                }
            }

            for (int i = 0; command.Reactions != null && i < command.Reactions.Count; i++)
            {
                Item(command.Reactions[i].GrantItem, "Reactions[" + i + "] GrantItem");
                Hand(command.Reactions[i].Hands, "Reactions[" + i + "] Hands");

                if (!string.IsNullOrWhiteSpace(command.Reactions[i].Page) && Backpack.Page(command.Reactions[i].Page) == null)
                {
                    problems.Add("Reactions[" + i + "] names page \"" + command.Reactions[i].Page + "\", which is not in Content/Items.json");
                }
            }

            for (int i = 0; command.WorldObjects != null && i < command.WorldObjects.Count; i++)
            {
                string where = "WorldObjects[" + i + "]" + (command.WorldObjects[i].Id == null ? string.Empty : " (" + command.WorldObjects[i].Id + ")");

                if (command.WorldObjects[i] is PickupObjectModel pickup)
                {
                    Item(pickup.Item, where);

                    if (!string.IsNullOrWhiteSpace(pickup.Page) && Backpack.Page(pickup.Page) == null)
                    {
                        problems.Add(where + " names page \"" + pickup.Page + "\", which is not in Content/Items.json");
                    }
                }

                if (command.WorldObjects[i] is RopeObjectModel rope)
                {
                    Item(rope.RequiresItem, where + " RequiresItem");
                }
            }
        }

        /// <summary>
        /// Checkpoints are searched as an ascending list: the first one ahead of the current respawn
        /// point is taken to be the next. One out of order is simply never reached.
        /// </summary>
        private static void ValidateCheckpoints(LevelBuildCommand command, List<string> problems)
        {
            if (command.Checkpoints == null)
            {
                return;
            }

            for (int i = 1; i < command.Checkpoints.Count; i++)
            {
                if (command.Checkpoints[i].X <= command.Checkpoints[i - 1].X)
                {
                    problems.Add(string.Format(
                        "Checkpoints[{0}] is at x {1}, not ahead of Checkpoints[{2}] at x {3}; they must ascend or it is unreachable",
                        i, command.Checkpoints[i].X, i - 1, command.Checkpoints[i - 1].X));
                }
            }

            if (command.PlayerStart.HasValue && command.Checkpoints.Count > 0
                && command.Checkpoints[0].X <= command.PlayerStart.Value.X)
            {
                problems.Add("Checkpoints[0] is at or behind PlayerStart, so it can never be reached");
            }
        }

        /// <summary>
        /// Cross-checks the signal wiring. A misspelt signal is invisible at runtime: nothing throws,
        /// the door simply never opens, so both halves of every name are matched up here instead.
        /// </summary>
        private static void ValidateSignals(LevelBuildCommand command, List<string> problems)
        {
            var published = new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase);

            //--- What a pickup publishes when it is not told what to: a gate may read it, nothing need.
            var takenByDefault = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
            var subscribed = new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase);

            //--- Conditions only read a signal. One may name something an earlier chapter fired,
            //--- so it is answered by any chapter publishing it, not only by this one.
            var conditions = new HashSet<string>(StringComparer.OrdinalIgnoreCase);

            if (command.Triggers != null)
            {
                for (int i = 0; i < command.Triggers.Count; i++)
                {
                    TriggerModel trigger = command.Triggers[i];
                    string where = "Triggers[" + i + "]";

                    Note(published, trigger.OnEnter, where + " OnEnter");
                    Note(published, trigger.OnExit, where + " OnExit");
                    Note(published, trigger.OnFallIn, where + " OnFallIn");
                    Note(published, trigger.OnUse, where + " OnUse");
                    foreach (string lack in trigger.LackingSignals())
                    {
                        Note(published, lack, where + " OnLacking");
                    }

                    //--- Conditions read a signal rather than answering it, so they count as subscribers.
                    Note(subscribed, trigger.After, where + " After");
                    Note(subscribed, trigger.Until, where + " Until");
                    Add(conditions, trigger.After);
                    Add(conditions, trigger.Until);

                    if (string.IsNullOrWhiteSpace(trigger.OnEnter)
                        && string.IsNullOrWhiteSpace(trigger.OnExit)
                        && string.IsNullOrWhiteSpace(trigger.OnFallIn)
                        && string.IsNullOrWhiteSpace(trigger.OnUse)
                        && string.IsNullOrWhiteSpace(trigger.OnLacking))
                    {
                        problems.Add(where + ": publishes nothing");
                    }

                    if (trigger.MinWeight < 0.0f || (trigger.MinWeight > 0.0f && trigger.Requires == TriggerOccupant.Player))
                    {
                        problems.Add(where + ": MinWeight is " + trigger.MinWeight + "; it weighs crates, so it needs Requires Pushable or Either and cannot be negative");
                    }
                }
            }

            if (command.WorldObjects != null)
            {
                for (int i = 0; i < command.WorldObjects.Count; i++)
                {
                    string where = "WorldObjects[" + i + "]";

                    //--- Capabilities name their own signal fields, so a new one is cross-checked
                    //--- without this method learning anything about it.
                    WorldObjectCapabilities.DeclareSignals(
                        command.WorldObjects[i],
                        new CapabilitySignals(published, subscribed, conditions, where));

                    DoorObjectModel door = command.WorldObjects[i] as DoorObjectModel;
                    if (door != null)
                    {
                        Note(subscribed, door.OpensOn, where + " OpensOn");
                        Note(subscribed, door.ClosesOn, where + " ClosesOn");
                        Note(subscribed, door.TogglesOn, where + " TogglesOn");

                        //--- Read at build time rather than answered, so it may name an earlier chapter's signal.
                        Note(subscribed, door.StartsOpenIf, where + " StartsOpenIf");
                        Add(conditions, door.StartsOpenIf);
                    }

                    PushableObjectModel body = command.WorldObjects[i] as PushableObjectModel;
                    if (body != null)
                    {
                        Note(subscribed, body.FallsOn, where + " FallsOn");
                        Note(published, body.ReleaseSignal, where + " ReleaseSignal");
                        Note(published, body.ImpactSignal, where + " ImpactSignal");
                    }

                    //--- One crate everywhere: a level picks its look and what it holds, never how it behaves.
                    if (body is CrateObjectModel crate && (crate.Weight != CrateObjectModel.CrateWeight || crate.Toughness != CrateObjectModel.CrateToughness
                        || crate.BreaksInto != BreakStyle.Planks || crate.BreaksOnLanding != CrateObjectModel.CrateDrop || crate.BreaksUnder != 0.0f || crate.Drags != 0.0f || crate.Round))
                    {
                        problems.Add(where + ": a crate's Weight, Toughness, BreaksInto, BreaksOnLanding, BreaksUnder, Drags and Round are the same for every crate (CrateObjectModel); leave them out");
                    }

                    if (command.WorldObjects[i] is TroughObjectModel trough)
                    {
                        Note(published, trough.KnockSignal, where + " KnockSignal");
                        Note(published, trough.FullSignal, where + " FullSignal");
                        Note(published, trough.CatchSignal, where + " CatchSignal");
                    }

                    if (command.WorldObjects[i] is CarriageObjectModel hung)
                    {
                        Note(published, hung.Arrives, where + " Arrives");
                    }

                    PulleyObjectModel car = command.WorldObjects[i] as PulleyObjectModel;
                    if (car != null)
                    {
                        ValidatePulley(command, car, where, problems);
                        Note(subscribed, car.RunsOn, where + " RunsOn");
                    }

                    IMotionSignalModel platform = command.WorldObjects[i] as IMotionSignalModel;
                    if (platform != null)
                    {
                        Note(subscribed, platform.StartsOn, where + " StartsOn");
                        Note(subscribed, platform.StopsOn, where + " StopsOn");
                        Note(subscribed, platform.TogglesOn, where + " TogglesOn");
                        Note(subscribed, platform.StartsMovingIf, where + " StartsMovingIf");
                        Add(conditions, platform.StartsMovingIf);
                    }

                    if (command.WorldObjects[i] is MovingObjectModel boarded)
                    {
                        Note(published, boarded.BoardedSignal, where + " BoardedSignal");
                    }

                    if (command.WorldObjects[i] is PulleyObjectModel pulley)
                    {
                        Note(published, pulley.Reaches, where + " Reaches");
                    }

                    //--- A pickup publishes as it is taken: its Signal, or one made from its Id.
                    PickupObjectModel pickup = command.WorldObjects[i] as PickupObjectModel;
                    if (pickup != null)
                    {
                        if (string.IsNullOrWhiteSpace(pickup.Signal))
                        {
                            takenByDefault.Add("taken." + (pickup.Id ?? "pickup " + i));
                        }
                        else
                        {
                            Note(published, pickup.Signal, where + " Signal");
                        }
                    }

                    //--- A creature publishes from its own mind, and a companion waits on signals at its stations.
                    CreatureModel creature = command.WorldObjects[i] as CreatureModel;
                    if (creature != null)
                    {
                        Note(published, creature.WakeSignal, where + " WakeSignal");
                        Note(published, creature.HurtSignal, where + " HurtSignal");
                        Note(published, creature.FleeSignal, where + " FleeSignal");
                        Note(published, creature.HideSignal, where + " HideSignal");
                        Note(published, creature.CallSignal, where + " CallSignal");
                        Note(subscribed, creature.WakesOn, where + " WakesOn");
                        Note(subscribed, creature.Until, where + " Until");

                        foreach (DigModel dig in creature.Digs ?? new List<DigModel>())
                        {
                            Note(published, dig.Signal, where + " Digs.Signal");
                        }

                        foreach (StationModel station in creature.Stations ?? new List<StationModel>())
                        {
                            Note(subscribed, station.WaitFor, where + " WaitFor");
                            Note(subscribed, station.HoldOn, where + " HoldOn");
                            Note(subscribed, station.HoldUntil, where + " HoldUntil");
                        }
                    }
                }
            }

            if (command.WorldSprites != null)
            {
                for (int i = 0; i < command.WorldSprites.Count; i++)
                {
                    Note(subscribed, command.WorldSprites[i].SpawnsOn, "WorldSprites[" + i + "] SpawnsOn");

                    //--- An actor publishes when a behaviour takes over, so its brain is a source too.
                    BrainModel brain = command.WorldSprites[i].Character == null ? null : command.WorldSprites[i].Character.Brain;

                    if (brain == null || brain.Behaviors == null)
                    {
                        continue;
                    }

                    for (int b = 0; b < brain.Behaviors.Count; b++)
                    {
                        BehaviorModel behavior = brain.Behaviors[b];
                        string where = "WorldSprites[" + i + "] " + behavior.Kind;

                        Note(published, behavior.Signal, where + " Signal");
                        Note(published, behavior.RepeatSignal, where + " RepeatSignal");

                        //--- A behaviour gate reads a signal, exactly as a trigger's does.
                        Note(subscribed, behavior.After, where + " After");
                        Note(subscribed, behavior.Until, where + " Until");
                        Add(conditions, behavior.After);
                        Add(conditions, behavior.Until);
                    }
                }
            }

            ValidateReactions(command, published, subscribed, problems);
            ValidateEmitters(command, subscribed, problems);

            foreach (var entry in subscribed)
            {
                if (published.ContainsKey(entry.Key) || takenByDefault.Contains(entry.Key))
                {
                    continue;
                }

                if (conditions.Contains(entry.Key) && publishedAnywhere.Contains(entry.Key))
                {
                    continue;
                }

                problems.Add(entry.Value + ": nothing publishes \"" + entry.Key + "\""
                    + (conditions.Contains(entry.Key) ? " in any chapter" : string.Empty));
            }

            foreach (var entry in published)
            {
                if (!subscribed.ContainsKey(entry.Key))
                {
                    problems.Add(entry.Value + ": nothing subscribes to \"" + entry.Key + "\"");
                }
            }
        }

        private static void ValidateReactions(
            LevelBuildCommand command,
            Dictionary<string, string> published,
            Dictionary<string, string> subscribed,
            List<string> problems)
        {
            if (command.Reactions == null)
            {
                return;
            }

            for (int i = 0; i < command.Reactions.Count; i++)
            {
                ReactionModel reaction = command.Reactions[i];
                string where = "Reactions[" + i + "]";

                if (string.IsNullOrWhiteSpace(reaction.On))
                {
                    problems.Add(where + ": On is missing, so nothing can ever fire it");
                }

                Note(subscribed, reaction.On, where + " On");
                Note(published, reaction.Publish, where + " Publish");

                bool doesSomething = !string.IsNullOrWhiteSpace(reaction.Cue)
                    || reaction.Track != null
                    || !string.IsNullOrWhiteSpace(reaction.Publish)
                    || reaction.Shake > 0f
                    || reaction.FocusSeconds > 0f
                    || reaction.Dust.HasValue
                    || reaction.Fade > 0f
                    || !string.IsNullOrWhiteSpace(reaction.Text)
                    || !string.IsNullOrWhiteSpace(reaction.GrantItem)
                    || !string.IsNullOrWhiteSpace(reaction.Page)
                    || reaction.PutBack != null
                    || reaction.LieDown
                    || reaction.Stands
                    || reaction.Hails
                    || reaction.Sits
                    || reaction.Embrace > 0.0f
                    || reaction.GetsUp
                    || !string.IsNullOrWhiteSpace(reaction.Hands)
                    || reaction.Checkpoint
                    || reaction.EndsChapter;

                if (!doesSomething)
                {
                    problems.Add(where + ": has no effect");
                }

                if (reaction.FocusX != 0f && reaction.FocusSeconds <= 0f)
                {
                    problems.Add(where + ": FocusX is set but FocusSeconds is not, so the camera never cuts away");
                }

                if (!string.IsNullOrWhiteSpace(reaction.Cue) && !AudioManager.IsKnownCue(reaction.Cue))
                {
                    problems.Add(where + ": Cue \"" + reaction.Cue + "\" is not in the cue manifest");
                }

                if (!string.IsNullOrEmpty(reaction.Track) && !AudioManager.IsKnownTrack(reaction.Track))
                {
                    problems.Add(where + ": Track \"" + reaction.Track + "\" is not one of the music tracks");
                }
            }
        }

        private static void ValidateEmitters(LevelBuildCommand command, Dictionary<string, string> subscribed, List<string> problems)
        {
            if (command.Emitters == null)
            {
                return;
            }

            for (int i = 0; i < command.Emitters.Count; i++)
            {
                EmitterModel emitter = command.Emitters[i];
                string where = "Emitters[" + i + "] " + (emitter.Name ?? "<unnamed>");

                Note(subscribed, emitter.BurstsOn, where + " BurstsOn");

                if (!emitter.Always && string.IsNullOrWhiteSpace(emitter.BurstsOn))
                {
                    problems.Add(where + ": neither Always nor BurstsOn, so it never runs");
                }

                //--- A name nothing answers to leaves the emitter sitting where it was authored.
                if (!string.IsNullOrWhiteSpace(emitter.Follows)
                    && !string.Equals(emitter.Follows, "player", StringComparison.OrdinalIgnoreCase)
                    && !HasWorldObjectId(command, emitter.Follows))
                {
                    problems.Add(where + ": Follows \"" + emitter.Follows + "\" is neither \"player\" nor the Id of any world object");
                }

                if (emitter.DurationMs <= 0)
                {
                    problems.Add(where + ": DurationMs is " + emitter.DurationMs + ", so every particle dies as it is born");
                }

                //--- A zero interval is clamped at runtime rather than dividing by zero, but it is never what was meant.
                if (emitter.Interval.Max <= 0f)
                {
                    problems.Add(where + ": Interval is " + emitter.Interval.Min + ".." + emitter.Interval.Max
                        + "; it is milliseconds between emissions and must be above zero");
                }

                if (emitter.Opacity <= 0 || emitter.Opacity > 255)
                {
                    problems.Add(where + ": Opacity is " + emitter.Opacity + ", outside 1-255");
                }

                //--- Above 1 is not drag, it is a particle that accelerates until it leaves the world.
                if (emitter.Drag <= 0f || emitter.Drag > 1f)
                {
                    problems.Add(where + ": Drag is " + emitter.Drag + "; it is the fraction of velocity kept each frame, so it must be above 0 and at most 1");
                }
            }
        }

        private static bool LooksLikeHex(string colour)
        {
            string digits = colour.TrimStart('#');
            int ignored;

            return digits.Length == 6
                && int.TryParse(digits, System.Globalization.NumberStyles.HexNumber, System.Globalization.CultureInfo.InvariantCulture, out ignored);
        }

        private static bool HasWorldObjectId(LevelBuildCommand command, string id)
        {
            if (command.WorldObjects == null)
            {
                return false;
            }

            for (int i = 0; i < command.WorldObjects.Count; i++)
            {
                if (string.Equals(command.WorldObjects[i].Id, id, StringComparison.OrdinalIgnoreCase))
                {
                    return true;
                }
            }

            return false;
        }

        /// <summary>Records the first place a signal name is used, ignoring the blanks that mean "not wired".</summary>
        private static void Note(Dictionary<string, string> into, string signal, string where)
        {
            if (!string.IsNullOrWhiteSpace(signal) && !into.ContainsKey(signal))
            {
                into[signal] = where;
            }
        }

        /// <summary>
        /// Lets a capability report its signal fields into the same three tables the hand-written
        /// checks fill. The capability names only the field; which world object it sits on is this
        /// object's business, so a new capability is cross-checked without the validator being told
        /// it exists.
        /// </summary>
        private sealed class CapabilitySignals : ICapabilitySignals
        {
            private readonly Dictionary<string, string> published;
            private readonly Dictionary<string, string> subscribed;
            private readonly HashSet<string> conditions;
            private readonly string where;

            public CapabilitySignals(
                Dictionary<string, string> published,
                Dictionary<string, string> subscribed,
                HashSet<string> conditions,
                string where)
            {
                this.published = published;
                this.subscribed = subscribed;
                this.conditions = conditions;
                this.where = where;
            }

            public void Publishes(string signal, string field)
            {
                Note(published, signal, where + " " + field);
            }

            public void Subscribes(string signal, string field)
            {
                Note(subscribed, signal, where + " " + field);
            }

            public void Reads(string signal, string field)
            {
                //--- A condition is a subscriber for the "nothing publishes this" check, and is also
                //--- allowed to name a signal an earlier chapter fired, which is what conditions holds.
                Note(subscribed, signal, where + " " + field);
                Add(conditions, signal);
            }
        }

        private static void ValidateWorldObjects(LevelBuildCommand command, List<string> problems)
        {
            if (command.WorldObjects == null)
            {
                return;
            }

            for (int i = 0; i < command.WorldObjects.Count; i++)
            {
                SpriteModelBase model = command.WorldObjects[i];
                string where = "WorldObjects[" + i + "] " + (model.TextureName ?? "<no texture>");

                //--- A creature is drawn from its own parts, and a fall, a mist band, a leaf fall or a spring's jet from code or its own list; what any names as a texture is only a label.
                bool drawnInCode = model is CreatureModel || model is FallsObjectModel || model is MistObjectModel || model is LeavesObjectModel || model is SpringObjectModel || model is GrassObjectModel;

                if (string.IsNullOrWhiteSpace(model.TextureName) && !drawnInCode)
                {
                    problems.Add(where + ": TextureName is missing");
                }

                if (model is FallsObjectModel fall && (fall.Size.X <= 0 || fall.Size.Y <= 0))
                {
                    problems.Add(where + ": a fall needs a Size, wide and tall");
                }

                if (model is WheelObjectModel wheel && !command.WorldObjects.OfType<CarriageObjectModel>().Any(c => string.Equals(c.Id, wheel.Drives, StringComparison.OrdinalIgnoreCase)))
                {
                    problems.Add(where + ": Drives \"" + wheel.Drives + "\" is not the Id of any carriage");
                }

                if (model is CarriageObjectModel carriage && (carriage.Reach <= 0.0f || carriage.Box == null || carriage.Box.Length != 4))
                {
                    problems.Add(where + ": a carriage needs a Reach and a Box [x, y, w, h]");
                }

                if (model is GrassObjectModel grassModel && (grassModel.Line == null || grassModel.Line.Length < 2 || grassModel.Line.Any(p => p == null || p.Length != 2)))
                {
                    problems.Add(where + ": grass needs a Line of two or more [x, y] points");
                }

                if (model is FenceObjectModel fenceModel && (fenceModel.Box == null || fenceModel.Box.Length != 4))
                {
                    problems.Add(where + ": a fence needs a Box [x, y, w, h], its line in the picture");
                }

                if (model is WaterObjectModel pool && string.Equals(pool.Look, "Plane", StringComparison.OrdinalIgnoreCase)
                    && (pool.Lens == null || pool.Lens.Length != 5 || pool.Across == null || pool.Across.Length != 2))
                {
                    problems.Add(where + ": a Plane look needs Lens [x0, ground, camT, f, eye] and Across [far, near]");
                }

                if (model.Scale <= 0f && !drawnInCode)
                {
                    problems.Add(where + ": Scale is " + model.Scale + ", must be greater than 0");
                }

                //--- Everything any world object can be authored with refuses its own mistakes.
                WorldObjectCapabilities.Validate(model, where, problems);

                List<SurfaceModel> surfaces = SurfacesOf(model);
                if (surfaces == null)
                {
                    continue;
                }

                for (int s = 0; s < surfaces.Count; s++)
                {
                    ValidateSurface(surfaces[s], where + " surface " + s, problems);
                }
            }
        }

        /// <summary>
        /// A pulley is two cars on one rope, and every way of getting that wrong is silent: the car
        /// sits there and the level reads as if nothing was authored on it at all.
        /// </summary>
        private static void ValidatePulley(LevelBuildCommand command, PulleyObjectModel car, string where, List<string> problems)
        {
            if (car.Rise <= 0f && car.Drop <= 0f)
            {
                problems.Add(where + ": a pulley car with no Rise and no Drop cannot move at all");
            }

            if (string.IsNullOrWhiteSpace(car.Ropes))
            {
                //--- Legitimate: exactly one of the pair names the other, and this is the far car.
                return;
            }

            if (string.Equals(car.Ropes, car.Id, StringComparison.OrdinalIgnoreCase))
            {
                problems.Add(where + ": Ropes names this car itself");
                return;
            }

            PulleyObjectModel far = FindPulley(command, car.Ropes);

            if (far == null)
            {
                problems.Add(where + ": Ropes \"" + car.Ropes + "\" is not the Id of any pulley car");
                return;
            }

            //--- Both driving would move the pair twice a frame and at cross purposes.
            if (!string.IsNullOrWhiteSpace(far.Ropes))
            {
                problems.Add(where + ": both cars name each other; only one of the pair may carry Ropes");
            }

            if (car.Wheel == Point.Zero)
            {
                problems.Add(where + ": no Wheel, so the rope is not drawn and the pair reads as two unrelated platforms");
            }
        }

        private static PulleyObjectModel FindPulley(LevelBuildCommand command, string id)
        {
            for (int i = 0; i < command.WorldObjects.Count; i++)
            {
                PulleyObjectModel car = command.WorldObjects[i] as PulleyObjectModel;

                if (car != null && string.Equals(car.Id, id, StringComparison.OrdinalIgnoreCase))
                {
                    return car;
                }
            }

            return null;
        }

        private static List<SurfaceModel> SurfacesOf(SpriteModelBase model)
        {
            SlopedObjectModel sloped = model as SlopedObjectModel;
            if (sloped != null)
            {
                return sloped.Surfaces;
            }

            SlopedMovingObjectModel slopedMoving = model as SlopedMovingObjectModel;
            return slopedMoving == null ? null : slopedMoving.Surfaces;
        }

        /// <summary>
        /// A surface must be a height field: one Y for any X, left to right. SurfaceSolver looks
        /// up ground by X, so a segment that doubles back or stands vertical is silently ignored.
        /// </summary>
        private static void ValidateSurface(SurfaceModel surface, string where, List<string> problems)
        {
            if (surface == null || surface.Vertices == null || surface.Vertices.Count < 2)
            {
                problems.Add(where + ": needs at least 2 vertices");
                return;
            }

            List<Vector2> v = surface.Vertices;

            for (int i = 0; i < v.Count - 1; i++)
            {
                float run = v[i + 1].X - v[i].X;

                if (run < 0f)
                {
                    problems.Add(string.Format(
                        "{0}: segment {1} goes backwards in X ({2} -> {3}); it doubles back over itself. A sprite collides with each segment and is fine with that; a crate or a rock reads only the topmost line at an x and cannot climb such a piece",
                        where, i, v[i].X, v[i + 1].X));
                }
                else if (run == 0f)
                {
                    problems.Add(string.Format(
                        "{0}: segment {1} is vertical at X {2}; a height field cannot represent it",
                        where, i, v[i].X));
                }
            }
        }
    }
}
