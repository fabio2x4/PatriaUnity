using System;
using System.Collections.Generic;

namespace PMGuanabo2x4.Services.Events
{
    /// <summary>Level-scoped signals, so a lever can open a door two screens away without either knowing the other.</summary>
    public sealed class EventBus
    {
        //--- Published now, dispatched at the end of the frame; nothing mutates a list mid-walk.
        private readonly Dictionary<string, List<Action>> handlers = new Dictionary<string, List<Action>>(StringComparer.OrdinalIgnoreCase);
        private readonly Queue<string> pending = new Queue<string>();

        /// <summary>Last signal dispatched, for the debug console.</summary>
        public string LastSignal { get; private set; }

        //--- Kept because a signal that fires and is answered instantly is otherwise invisible in play.
        private const int HistoryLength = 6;
        private readonly List<string> history = new List<string>();

        //--- What has happened in this chapter, so a trigger can ask before it fires.
        private readonly HashSet<string> fired = new HashSet<string>(StringComparer.OrdinalIgnoreCase);

        /// <summary>Everything true of this chapter so far, for a checkpoint to record.</summary>
        public IReadOnlyCollection<string> Fired
        {
            get { return fired; }
        }

        /// <summary>True once this signal has been dispatched, or was carried in from an earlier chapter.</summary>
        public bool HasFired(string signal)
        {
            return !string.IsNullOrWhiteSpace(signal) && fired.Contains(signal);
        }

        /// <summary>Records a signal as already true without dispatching it, for what a previous chapter remembered.</summary>
        public void Seed(string signal)
        {
            if (!string.IsNullOrWhiteSpace(signal))
            {
                fired.Add(signal);
            }
        }

        /// <summary>The most recent signals, newest first, for the debug console.</summary>
        public IReadOnlyList<string> History
        {
            get { return history; }
        }

        public void Subscribe(string signal, Action handler)
        {
            if (string.IsNullOrWhiteSpace(signal) || handler == null)
            {
                return;
            }

            if (!handlers.TryGetValue(signal, out List<Action> list))
            {
                list = new List<Action>();
                handlers[signal] = list;
            }

            list.Add(handler);
        }

        /// <summary>Drops every subscription. Needed before a rebuild, or doors resubscribe on top of themselves.</summary>
        public void Clear()
        {
            handlers.Clear();
            pending.Clear();
            history.Clear();
            fired.Clear();
            LastSignal = null;
        }

        public void Publish(string signal)
        {
            if (!string.IsNullOrWhiteSpace(signal))
            {
                pending.Enqueue(signal);

                //--- Under --trace the whole chapter reads as one timeline, which is the only way to
                //--- tell a signal that never fired from one that fired at the wrong moment.
                if (Game2x4.Trace != null)
                {
                    Game2x4.Trace.WriteLine("    signal: " + signal);
                }
            }
        }

        /// <summary>Dispatches everything queued. Capped, so a handler that republishes its own signal cannot spin.</summary>
        public void Drain()
        {
            int guard = 64;

            while (pending.Count > 0 && guard-- > 0)
            {
                string signal = pending.Dequeue();
                LastSignal = signal;
                fired.Add(signal);

                history.Insert(0, signal);
                if (history.Count > HistoryLength)
                {
                    history.RemoveAt(history.Count - 1);
                }

                if (!handlers.TryGetValue(signal, out List<Action> list))
                {
                    continue;
                }

                for (int i = 0; i < list.Count; i++)
                {
                    list[i]();
                }
            }

            pending.Clear();
        }
    }
}
