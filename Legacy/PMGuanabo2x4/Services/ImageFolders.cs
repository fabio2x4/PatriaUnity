using System;
using System.Collections.Generic;
using System.IO;
using Microsoft.Xna.Framework.Content;

namespace PMGuanabo2x4.Services
{
    /// <summary>
    /// Content/Images in six folders (Fabio, 2026-12-15): Backdrops, Terrain, Props, Creatures, Sprites, Interface (tools/media/pictures.py).
    /// The code and the levels still name a picture bare, Images\NAME; this finds the folder it was sorted into.
    /// </summary>
    public static class ImageFolders
    {
        private const string Prefix = @"Images\";

        //--- The flat folders, nearest first; Unused last, and a loose file (a stale build's) only when no folder has it.
        private static readonly string[] Flat = { "Terrain", "Props", "Creatures", "Sprites", "Interface", "Unused" };

        //--- The folders they were in before.
        private static readonly Dictionary<string, string> Old = new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase)
        {
            { "0001BG", "Backdrops" }, { "0002PE", "Interface" }, { "0003MN", "Interface" }, { "0004CM", "Interface" },
        };

        private static Dictionary<string, string> index;

        /// <summary>The asset name as built: Images\NAME (or an old folder's) to Images\Folder\NAME; anything else as asked.</summary>
        public static string Resolve(string assetName)
        {
            string name = assetName.Replace('/', '\\');

            while (name.Contains(@"\\"))
            {
                name = name.Replace(@"\\", @"\");
            }

            if (!name.StartsWith(Prefix, StringComparison.OrdinalIgnoreCase))
            {
                return assetName;
            }

            string rest = name.Substring(Prefix.Length);
            int slash = rest.IndexOf('\\');

            if (slash >= 0 && Old.TryGetValue(rest.Substring(0, slash), out string folder))
            {
                if (folder == "Backdrops")
                {
                    return Prefix + folder + rest.Substring(slash);
                }

                rest = rest.Substring(rest.LastIndexOf('\\') + 1);
            }
            else if (slash >= 0)
            {
                return assetName;
            }

            return Index().TryGetValue(rest, out string sorted) ? Prefix + sorted + @"\" + rest : Prefix + rest;
        }

        /// <summary>True when the pipeline built this picture, wherever it was sorted.</summary>
        public static bool Has(string assetName)
        {
            string built = Path.Combine(AppContext.BaseDirectory, "Content", Resolve(assetName).Replace('\\', Path.DirectorySeparatorChar) + ".xnb");
            return File.Exists(built);
        }

        private static Dictionary<string, string> Index()
        {
            if (index != null)
            {
                return index;
            }

            index = new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase);
            string images = Path.Combine(AppContext.BaseDirectory, "Content", "Images");

            foreach (string folder in Flat)
            {
                string dir = Path.Combine(images, folder);

                if (!Directory.Exists(dir))
                {
                    continue;
                }

                foreach (string file in Directory.EnumerateFiles(dir, "*.xnb"))
                {
                    string bare = Path.GetFileNameWithoutExtension(file);

                    if (!index.ContainsKey(bare))
                    {
                        index[bare] = folder;
                    }
                }
            }

            return index;
        }
    }

    /// <summary>A content manager that loads a picture from the folder of Images it was sorted into (ImageFolders).</summary>
    public class SortedContent : ContentManager
    {
        public SortedContent(IServiceProvider services, string rootDirectory) : base(services, rootDirectory) { }

        public override T Load<T>(string assetName)
        {
            return base.Load<T>(ImageFolders.Resolve(assetName));
        }

        public override void UnloadAsset(string assetName)
        {
            base.UnloadAsset(ImageFolders.Resolve(assetName));
        }
    }
}
