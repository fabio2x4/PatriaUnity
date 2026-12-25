using System;
using System.Collections.Generic;

namespace PMGuanabo2x4.Services
{
    /// <summary>One line told on the road (Voice Narration), kept for the jolongo's log under the place it was told in.</summary>
    public sealed class LogEntry
    {
        public string Place { get; set; }
        public string Text { get; set; }
    }

    /// <summary>
    /// Everything that survives a death but not a new game: score, health, what he has gathered. There are no lives: a death
    /// puts him back at the last checkpoint, as often as it takes (Fabio, 2026-12-17: more Limbo and Inside than Mario).
    /// These lived as loose statics on Game2x4 and UserControlledSprite, reset by hand in two
    /// different places, which is why a restart could leave one of them stale.
    /// </summary>
    public sealed class RunState
    {
        public const int MaxPlayerLife = 100;

        public int Score;
        public int PlayerLife = MaxPlayerLife;

        /// <summary>Signals a reaction asked to be remembered. The only thing one chapter can tell the next.</summary>
        public readonly HashSet<string> RememberedSignals = new HashSet<string>(StringComparer.OrdinalIgnoreCase);

        /// <summary>What is in the jolongo, by item Id. Kept through deaths, checkpoints and chapters.</summary>
        public readonly HashSet<string> Items = new HashSet<string>(StringComparer.OrdinalIgnoreCase);

        /// <summary>Diary pages found, by Id, in the order they were found.</summary>
        public readonly List<string> Pages = new List<string>();

        /// <summary>How many of each spent thing he carries, by item Id: the hachos, the oranges. Kept as the kept things are.</summary>
        public readonly Dictionary<string, int> Counts = new Dictionary<string, int>(StringComparer.OrdinalIgnoreCase);

        /// <summary>The narration told so far, oldest first, never shown in play: the jolongo's log.</summary>
        public readonly List<LogEntry> Log = new List<LogEntry>();

        /// <summary>How many times each prompt verb has been worked, by its English key: a verb used enough shows only the dot.</summary>
        public readonly Dictionary<string, int> Verbs = new Dictionary<string, int>(StringComparer.OrdinalIgnoreCase);

        /// <summary>The kinds counted under the life bottle: stones off the ground, armfuls of leaves, things into the jolongo.</summary>
        public const string Stones = "stone", Leaves = "leaves", Things = "item";

        /// <summary>How many of each kind he has gathered this run, by Stones, Leaves or Things.</summary>
        public readonly Dictionary<string, int> Gathered = new Dictionary<string, int>(StringComparer.OrdinalIgnoreCase);

        public int GatheredCount(string kind)
        {
            return Gathered.TryGetValue(kind, out int n) ? n : 0;
        }

        public void Gather(string kind)
        {
            Gathered[kind] = GatheredCount(kind) + 1;
        }

        /// <summary>The tallies a save kept.</summary>
        public void RestoreGathered(Dictionary<string, int> gathered)
        {
            foreach (KeyValuePair<string, int> kind in gathered ?? new Dictionary<string, int>())
            {
                Gathered[kind.Key] = kind.Value;
            }
        }

        /// <summary>Into the log, once: a line told again (a death, a checkpoint) is not written twice.</summary>
        public bool Note(string place, string text)
        {
            if (string.IsNullOrWhiteSpace(text) || Log.Exists(e => e.Place == place && e.Text == text))
            {
                return false;
            }

            Log.Add(new LogEntry { Place = place, Text = text });
            return true;
        }

        public int VerbUses(string verb)
        {
            return verb != null && Verbs.TryGetValue(verb, out int n) ? n : 0;
        }

        public void UsedVerb(string verb)
        {
            if (!string.IsNullOrWhiteSpace(verb))
            {
                Verbs[verb] = VerbUses(verb) + 1;
            }
        }

        /// <summary>The log and the verbs a save kept.</summary>
        public void Restore(List<LogEntry> log, Dictionary<string, int> verbs)
        {
            Log.AddRange(log ?? new List<LogEntry>());
            foreach (KeyValuePair<string, int> verb in verbs ?? new Dictionary<string, int>())
            {
                Verbs[verb.Key] = verb.Value;
            }
        }

        public bool Has(string item)
        {
            return string.IsNullOrWhiteSpace(item) || Items.Contains(item) || Count(item) > 0;
        }

        public int Count(string item)
        {
            return item != null && Counts.TryGetValue(item, out int n) ? n : 0;
        }

        /// <summary>Into the jolongo: a kept thing once, a spent thing one more up to its Most. False when nothing went in.</summary>
        public bool Give(string item)
        {
            ItemModel model = Backpack.Item(item);

            if (model == null || !model.Spent)
            {
                return Items.Add(item);
            }

            int n = Count(item);

            if (n >= model.MostCarried)
            {
                return false;
            }

            Counts[item] = n + 1;
            return true;
        }

        /// <summary>One of a spent thing used up. False when there was none to spend.</summary>
        public bool Spend(string item)
        {
            int n = Count(item);

            if (n <= 0)
            {
                return false;
            }

            if (n == 1)
            {
                Counts.Remove(item);
            }
            else
            {
                Counts[item] = n - 1;
            }

            return true;
        }

        /// <summary>The counts a save kept, added to what he has.</summary>
        public void Restore(Dictionary<string, int> counts)
        {
            foreach (KeyValuePair<string, int> count in counts ?? new Dictionary<string, int>())
            {
                if (count.Value > 0)
                {
                    Counts[count.Key] = count.Value;
                }
            }
        }

        /// <summary>What a chapter or a scene says he has: a kept thing, or at least one of a spent thing.</summary>
        public void Carry(IEnumerable<string> items)
        {
            foreach (string item in items ?? Array.Empty<string>())
            {
                ItemModel model = Backpack.Item(item);

                if (model != null && model.Spent)
                {
                    Counts[item] = Math.Max(1, Count(item));
                }
                else if (!string.IsNullOrWhiteSpace(item))
                {
                    Items.Add(item);
                }
            }
        }

        /// <summary>
        /// Back to a fresh run. The single place this is defined.
        /// </summary>
        public void Reset()
        {
            RememberedSignals.Clear();
            Items.Clear();
            Counts.Clear();
            Pages.Clear();
            Log.Clear();
            Verbs.Clear();
            Gathered.Clear();
            Score = 0;
            PlayerLife = MaxPlayerLife;
        }
    }
}
