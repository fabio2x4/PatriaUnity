// The collection classes below are MonoGame 3.8.6.1's own (Game.cs), copied so components update and draw in the same order.
// MonoGame - Copyright (C) MonoGame Foundation, Inc. MIT licence, see Math/MonoGame-LICENSE.txt.

using System;
using System.Collections.Generic;
using Microsoft.Xna.Framework.Content;
using Microsoft.Xna.Framework.Graphics;

namespace Microsoft.Xna.Framework
{
    /// <summary>XNA's Game: the host steps it with Tick (one fixed update and one draw), the components run in MonoGame's order.</summary>
    public class Game : IDisposable
    {
        private readonly SortingFilteringCollection<IDrawable> _drawables =
            new SortingFilteringCollection<IDrawable>(
                d => d.Visible,
                (d, handler) => d.VisibleChanged += handler,
                (d, handler) => d.VisibleChanged -= handler,
                (d1, d2) => Comparer<int>.Default.Compare(d1.DrawOrder, d2.DrawOrder),
                (d, handler) => d.DrawOrderChanged += handler,
                (d, handler) => d.DrawOrderChanged -= handler);

        private readonly SortingFilteringCollection<IUpdateable> _updateables =
            new SortingFilteringCollection<IUpdateable>(
                u => u.Enabled,
                (u, handler) => u.EnabledChanged += handler,
                (u, handler) => u.EnabledChanged -= handler,
                (u1, u2) => Comparer<int>.Default.Compare(u1.UpdateOrder, u2.UpdateOrder),
                (u, handler) => u.UpdateOrderChanged += handler,
                (u, handler) => u.UpdateOrderChanged -= handler);

        private readonly GameTime gameTime = new GameTime();
        private bool initialized;
        private bool shouldExit;
        private bool suppressDraw;

        public Game()
        {
            Components = new GameComponentCollection();
            Services = new GameServiceContainer();
            Content = new ContentManager(Services);
            Window = new GameWindow();
            Current = this;
        }

        /// <summary>The one game; the host reaches it here.</summary>
        public static Game Current { get; private set; }

        public GameComponentCollection Components { get; }
        public GameServiceContainer Services { get; }
        public ContentManager Content { get; set; }
        public GameWindow Window { get; }
        public bool IsActive { get; set; } = true;
        public bool IsMouseVisible { get; set; }
        public bool IsFixedTimeStep { get; set; } = true;
        public TimeSpan TargetElapsedTime { get; set; } = TimeSpan.FromTicks(166667);
        public TimeSpan InactiveSleepTime { get; set; } = TimeSpan.FromSeconds(0.02);
        public TimeSpan MaxElapsedTime { get; set; } = TimeSpan.FromMilliseconds(500);
        public LaunchParameters LaunchParameters { get; } = new LaunchParameters();

        /// <summary>True once Exit was asked for and the host should stop.</summary>
        public bool Exited { get; private set; }

        public GraphicsDevice GraphicsDevice
        {
            get { return GraphicsDeviceManager.Current?.GraphicsDevice; }
        }

        public event EventHandler<EventArgs> Activated;
        public event EventHandler<EventArgs> Deactivated;
        public event EventHandler<EventArgs> Exiting;

        public void Exit()
        {
            shouldExit = true;
        }

        public void ResetElapsedTime() { }

        public void SuppressDraw()
        {
            suppressDraw = true;
        }

        /// <summary>Headless: runs until Exit, one fixed step and one draw a loop, as fast as it goes.</summary>
        public void Run()
        {
            Start();

            while (!Exited)
            {
                Tick();
            }
        }

        /// <summary>As MonoGame's Run before its loop: the device, Initialize (and so LoadContent), BeginRun, then one Update of zero time.</summary>
        public void Start()
        {
            if (initialized)
            {
                return;
            }

            GraphicsDeviceManager.Current?.CreateDevice();
            Initialize();

            for (int i = 0; i < Components.Count; ++i)
            {
                Categorize(Components[i]);
            }

            Components.ComponentAdded += (sender, e) => { e.GameComponent.Initialize(); Categorize(e.GameComponent); };
            Components.ComponentRemoved += (sender, e) => Decategorize(e.GameComponent);
            initialized = true;
            BeginRun();
            Update(new GameTime());
        }

        /// <summary>One fixed update of TargetElapsedTime, then one draw, as MonoGame's Tick does at full speed.</summary>
        public void Tick()
        {
            Tick(1);
        }

        /// <summary>As MonoGame's fixed step: this many updates of TargetElapsedTime, then one draw that sees their total time.</summary>
        public void Tick(int updates)
        {
            if (!initialized)
            {
                Start();
            }

            if (updates <= 0)
            {
                return;
            }

            gameTime.ElapsedGameTime = TargetElapsedTime;

            for (int i = 0; i < updates && !shouldExit; i++)
            {
                gameTime.TotalGameTime += TargetElapsedTime;
                Update(gameTime);
            }

            gameTime.ElapsedGameTime = TimeSpan.FromTicks(TargetElapsedTime.Ticks * updates);
            gameTime.IsRunningSlowly = updates > 1;

            if (suppressDraw)
            {
                suppressDraw = false;
            }
            else if (BeginDraw())
            {
                Draw(gameTime);
                EndDraw();
            }

            if (shouldExit)
            {
                shouldExit = false;
                Exiting?.Invoke(this, EventArgs.Empty);
                OnExiting(this, EventArgs.Empty);
                UnloadContent();
                EndRun();
                Exited = true;
            }
        }

        public void SetActive(bool active)
        {
            if (active == IsActive)
            {
                return;
            }

            IsActive = active;

            if (active)
            {
                OnActivated(this, EventArgs.Empty);
                Activated?.Invoke(this, EventArgs.Empty);
            }
            else
            {
                OnDeactivated(this, EventArgs.Empty);
                Deactivated?.Invoke(this, EventArgs.Empty);
            }
        }

        protected virtual bool BeginDraw() { return true; }

        protected virtual void EndDraw()
        {
            GraphicsDevice?.Present();
        }

        protected virtual void BeginRun() { }
        protected virtual void EndRun() { }
        protected virtual void LoadContent() { }
        protected virtual void UnloadContent() { }

        protected virtual void Initialize()
        {
            for (int i = 0; i < Components.Count; ++i)
            {
                Components[i].Initialize();
            }

            if (GraphicsDevice != null)
            {
                LoadContent();
            }
        }

        protected virtual void Draw(GameTime gameTime)
        {
            _drawables.ForEachFilteredItem((drawable, time) => drawable.Draw(time), gameTime);
        }

        protected virtual void Update(GameTime gameTime)
        {
            _updateables.ForEachFilteredItem((updateable, time) => updateable.Update(time), gameTime);
        }

        protected virtual void OnExiting(object sender, EventArgs args) { }
        protected virtual void OnActivated(object sender, EventArgs args) { }
        protected virtual void OnDeactivated(object sender, EventArgs args) { }

        private void Categorize(IGameComponent component)
        {
            if (component is IUpdateable updateable)
            {
                _updateables.Add(updateable);
            }

            if (component is IDrawable drawable)
            {
                _drawables.Add(drawable);
            }
        }

        private void Decategorize(IGameComponent component)
        {
            if (component is IUpdateable updateable)
            {
                _updateables.Remove(updateable);
            }

            if (component is IDrawable drawable)
            {
                _drawables.Remove(drawable);
            }
        }

        public void Dispose()
        {
            Dispose(true);
            GC.SuppressFinalize(this);
        }

        protected virtual void Dispose(bool disposing)
        {
            Content?.Dispose();
        }

        class SortingFilteringCollection<T> : ICollection<T>
        {
            private readonly List<T> _items;
            private readonly List<AddJournalEntry<T>> _addJournal;
            private readonly Comparison<AddJournalEntry<T>> _addJournalSortComparison;
            private readonly List<int> _removeJournal;
            private readonly List<T> _cachedFilteredItems;
            private bool _shouldRebuildCache;

            private readonly Predicate<T> _filter;
            private readonly Comparison<T> _sort;
            private readonly Action<T, EventHandler<EventArgs>> _filterChangedSubscriber;
            private readonly Action<T, EventHandler<EventArgs>> _filterChangedUnsubscriber;
            private readonly Action<T, EventHandler<EventArgs>> _sortChangedSubscriber;
            private readonly Action<T, EventHandler<EventArgs>> _sortChangedUnsubscriber;

            public SortingFilteringCollection(
                Predicate<T> filter,
                Action<T, EventHandler<EventArgs>> filterChangedSubscriber,
                Action<T, EventHandler<EventArgs>> filterChangedUnsubscriber,
                Comparison<T> sort,
                Action<T, EventHandler<EventArgs>> sortChangedSubscriber,
                Action<T, EventHandler<EventArgs>> sortChangedUnsubscriber)
            {
                _items = new List<T>();
                _addJournal = new List<AddJournalEntry<T>>();
                _removeJournal = new List<int>();
                _cachedFilteredItems = new List<T>();
                _shouldRebuildCache = true;

                _filter = filter;
                _filterChangedSubscriber = filterChangedSubscriber;
                _filterChangedUnsubscriber = filterChangedUnsubscriber;
                _sort = sort;
                _sortChangedSubscriber = sortChangedSubscriber;
                _sortChangedUnsubscriber = sortChangedUnsubscriber;

                _addJournalSortComparison = CompareAddJournalEntry;
            }

            private int CompareAddJournalEntry(AddJournalEntry<T> x, AddJournalEntry<T> y)
            {
                int result = _sort(x.Item, y.Item);
                if (result != 0)
                    return result;
                return x.Order - y.Order;
            }

            public void ForEachFilteredItem<TUserData>(Action<T, TUserData> action, TUserData userData)
            {
                if (_shouldRebuildCache)
                {
                    ProcessRemoveJournal();
                    ProcessAddJournal();

                    // Rebuild the cache
                    _cachedFilteredItems.Clear();
                    for (int i = 0; i < _items.Count; ++i)
                        if (_filter(_items[i]))
                            _cachedFilteredItems.Add(_items[i]);

                    _shouldRebuildCache = false;
                }

                for (int i = 0; i < _cachedFilteredItems.Count; ++i)
                    action(_cachedFilteredItems[i], userData);

                // If the cache was invalidated as a result of processing items,
                // now is a good time to clear it and give the GC (more of) a
                // chance to do its thing.
                if (_shouldRebuildCache)
                    _cachedFilteredItems.Clear();
            }

            public void Add(T item)
            {
                // NOTE: We subscribe to item events after items in _addJournal
                //       have been merged.
                _addJournal.Add(new AddJournalEntry<T>(_addJournal.Count, item));
                InvalidateCache();
            }

            public bool Remove(T item)
            {
                if (_addJournal.Remove(AddJournalEntry<T>.CreateKey(item)))
                    return true;

                var index = _items.IndexOf(item);
                if (index >= 0)
                {
                    UnsubscribeFromItemEvents(item);
                    _removeJournal.Add(index);
                    InvalidateCache();
                    return true;
                }
                return false;
            }

            public void Clear()
            {
                for (int i = 0; i < _items.Count; ++i)
                {
                    _filterChangedUnsubscriber(_items[i], Item_FilterPropertyChanged);
                    _sortChangedUnsubscriber(_items[i], Item_SortPropertyChanged);
                }

                _addJournal.Clear();
                _removeJournal.Clear();
                _items.Clear();

                InvalidateCache();
            }

            public bool Contains(T item)
            {
                return _items.Contains(item);
            }

            public void CopyTo(T[] array, int arrayIndex)
            {
                _items.CopyTo(array, arrayIndex);
            }

            public int Count
            {
                get { return _items.Count; }
            }

            public bool IsReadOnly
            {
                get { return false; }
            }

            public IEnumerator<T> GetEnumerator()
            {
                return _items.GetEnumerator();
            }

            System.Collections.IEnumerator System.Collections.IEnumerable.GetEnumerator()
            {
                return ((System.Collections.IEnumerable)_items).GetEnumerator();
            }

            private static readonly Comparison<int> RemoveJournalSortComparison =
                (x, y) => Comparer<int>.Default.Compare(y, x); // Sort high to low
            private void ProcessRemoveJournal()
            {
                if (_removeJournal.Count == 0)
                    return;

                // Remove items in reverse.  (Technically there exist faster
                // ways to bulk-remove from a variable-length array, but List<T>
                // does not provide such a method.)
                _removeJournal.Sort(RemoveJournalSortComparison);
                for (int i = 0; i < _removeJournal.Count; ++i)
                    _items.RemoveAt(_removeJournal[i]);
                _removeJournal.Clear();
            }

            private void ProcessAddJournal()
            {
                if (_addJournal.Count == 0)
                    return;

                // Prepare the _addJournal to be merge-sorted with _items.
                // _items is already sorted (because it is always sorted).
                _addJournal.Sort(_addJournalSortComparison);

                int iAddJournal = 0;
                int iItems = 0;

                while (iItems < _items.Count && iAddJournal < _addJournal.Count)
                {
                    var addJournalItem = _addJournal[iAddJournal].Item;
                    // If addJournalItem is less than (belongs before)
                    // _items[iItems], insert it.
                    if (_sort(addJournalItem, _items[iItems]) < 0)
                    {
                        SubscribeToItemEvents(addJournalItem);
                        _items.Insert(iItems, addJournalItem);
                        ++iAddJournal;
                    }
                    // Always increment iItems, either because we inserted and
                    // need to move past the insertion, or because we didn't
                    // insert and need to consider the next element.
                    ++iItems;
                }

                // If _addJournal had any "tail" items, append them all now.
                for (; iAddJournal < _addJournal.Count; ++iAddJournal)
                {
                    var addJournalItem = _addJournal[iAddJournal].Item;
                    SubscribeToItemEvents(addJournalItem);
                    _items.Add(addJournalItem);
                }

                _addJournal.Clear();
            }

            private void SubscribeToItemEvents(T item)
            {
                _filterChangedSubscriber(item, Item_FilterPropertyChanged);
                _sortChangedSubscriber(item, Item_SortPropertyChanged);
            }

            private void UnsubscribeFromItemEvents(T item)
            {
                _filterChangedUnsubscriber(item, Item_FilterPropertyChanged);
                _sortChangedUnsubscriber(item, Item_SortPropertyChanged);
            }

            private void InvalidateCache()
            {
                _shouldRebuildCache = true;
            }

            private void Item_FilterPropertyChanged(object sender, EventArgs e)
            {
                InvalidateCache();
            }

            private void Item_SortPropertyChanged(object sender, EventArgs e)
            {
                var item = (T)sender;
                var index = _items.IndexOf(item);

                _addJournal.Add(new AddJournalEntry<T>(_addJournal.Count, item));
                _removeJournal.Add(index);

                // Until the item is back in place, we don't care about its
                // events.  We will re-subscribe when _addJournal is processed.
                UnsubscribeFromItemEvents(item);
                InvalidateCache();
            }
        }

        private struct AddJournalEntry<T>
        {
            public readonly int Order;
            public readonly T Item;

            public AddJournalEntry(int order, T item)
            {
                Order = order;
                Item = item;
            }

            public static AddJournalEntry<T> CreateKey(T item)
            {
                return new AddJournalEntry<T>(-1, item);
            }

            public override int GetHashCode()
            {
                return Item.GetHashCode();
            }

            public override bool Equals(object obj)
            {
                if (!(obj is AddJournalEntry<T>))
                    return false;

                return object.Equals(Item, ((AddJournalEntry<T>)obj).Item);
            }
        }
    }

    public sealed class LaunchParameters : Dictionary<string, string> { }

    /// <summary>The window as the game sees it; the host keeps its size and raises ClientSizeChanged.</summary>
    public class GameWindow
    {
        public Rectangle ClientBounds { get; private set; } = new Rectangle(0, 0, 1366, 768);
        public string Title { get; set; }
        public bool AllowUserResizing { get; set; }
        public bool IsBorderless { get; set; }
        public IntPtr Handle { get { return IntPtr.Zero; } }
        public event EventHandler<EventArgs> ClientSizeChanged;

        public void SetClientBounds(int width, int height)
        {
            if (ClientBounds.Width == width && ClientBounds.Height == height)
            {
                return;
            }

            ClientBounds = new Rectangle(0, 0, width, height);
            ClientSizeChanged?.Invoke(this, EventArgs.Empty);
        }
    }

    /// <summary>XNA's device manager: the preferred size goes to the host, which owns the real window.</summary>
    public class GraphicsDeviceManager : IGraphicsDeviceService, IDisposable
    {
        public const int DefaultBackBufferWidth = 800;
        public const int DefaultBackBufferHeight = 480;

        private readonly Game game;

        public GraphicsDeviceManager(Game game)
        {
            this.game = game;
            Current = this;
            game.Services.AddService(typeof(IGraphicsDeviceService), this);
        }

        public static GraphicsDeviceManager Current { get; private set; }

        /// <summary>The host's say on a size change: (width, height, full screen).</summary>
        public static Action<int, int, bool> Apply = (w, h, full) => { };

        public GraphicsDevice GraphicsDevice { get; private set; }
        public int PreferredBackBufferWidth { get; set; } = DefaultBackBufferWidth;
        public int PreferredBackBufferHeight { get; set; } = DefaultBackBufferHeight;
        public SurfaceFormat PreferredBackBufferFormat { get; set; } = SurfaceFormat.Color;
        public DepthFormat PreferredDepthStencilFormat { get; set; } = DepthFormat.Depth24;
        public bool IsFullScreen { get; set; }
        public bool HardwareModeSwitch { get; set; } = true;
        public bool PreferMultiSampling { get; set; }
        public bool SynchronizeWithVerticalRetrace { get; set; } = true;
        public GraphicsProfile GraphicsProfile { get; set; } = GraphicsProfile.HiDef;

        public event EventHandler<EventArgs> DeviceCreated;
        public event EventHandler<EventArgs> DeviceDisposing;
        public event EventHandler<EventArgs> DeviceReset;
        public event EventHandler<EventArgs> DeviceResetting;

        internal void CreateDevice()
        {
            if (GraphicsDevice != null)
            {
                return;
            }

            GraphicsDevice = new GraphicsDevice(PreferredBackBufferWidth, PreferredBackBufferHeight);
            game.Window.SetClientBounds(PreferredBackBufferWidth, PreferredBackBufferHeight);
            ApplyChanges();
            DeviceCreated?.Invoke(this, EventArgs.Empty);
        }

        public void ApplyChanges()
        {
            Apply(PreferredBackBufferWidth, PreferredBackBufferHeight, IsFullScreen);
        }

        public void ToggleFullScreen()
        {
            IsFullScreen = !IsFullScreen;
            ApplyChanges();
        }

        public void Dispose()
        {
            DeviceDisposing?.Invoke(this, EventArgs.Empty);
        }
    }
}
