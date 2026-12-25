using System;
using System.IO;
using System.Runtime.CompilerServices;

namespace Patria.Headless
{
    /// <summary>Before the game's Main: the content is the repo's StreamingAssets copy, and nothing draws.</summary>
    internal static class Setup
    {
        [ModuleInitializer]
        internal static void Run()
        {
            DirectoryInfo dir = new DirectoryInfo(AppContext.BaseDirectory);

            while (dir != null && !Directory.Exists(Path.Combine(dir.FullName, "Assets", "StreamingAssets", "Content")))
            {
                dir = dir.Parent;
            }

            if (dir == null)
            {
                throw new DirectoryNotFoundException("No Assets/StreamingAssets/Content above " + AppContext.BaseDirectory);
            }

            Patria.Xna.Backend.ContentRoot = Path.Combine(dir.FullName, "Assets", "StreamingAssets", "Content");
            Patria.Xna.Backend.DataRoot = dir.FullName;
            string[] args = Environment.GetCommandLineArgs();
            int parity = Array.IndexOf(args, "--pixel-parity");

            if (parity >= 0)
            {
                Environment.Exit(PixelParity.Run(args[parity + 1], Array.IndexOf(args, "--fix") >= 0));
            }

            //--- Only for game runs: registered before an Exit from this initializer, it hung the process on the way out.
            AppDomain.CurrentDomain.ProcessExit += (sender, e) => ListMissing();
        }

        //--- Pictures the run asked for that the slice's content lacks: what import_art.py missed.
        private static void ListMissing()
        {
            var missing = new System.Collections.Generic.List<string>(Microsoft.Xna.Framework.Content.ContentManager.Missing);
            missing.Sort(StringComparer.OrdinalIgnoreCase);

            if (missing.Count > 0)
            {
                Console.Error.WriteLine("[content] " + missing.Count + " pictures missing: " + string.Join(", ", missing));
            }
        }
    }
}
