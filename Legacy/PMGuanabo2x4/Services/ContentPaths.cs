using System;
using System.Collections.Generic;
using System.IO;

namespace PMGuanabo2x4.Services
{
    /// <summary>Where the JSON content lives: the pak beside a shipped exe, else the project's own Content in a dev tree, else the loose copy beside the exe.</summary>
    public static class ContentPaths
    {
        private static string root;
        private static Dictionary<string, string> pak;

        /// <summary>The Content directory itself.</summary>
        public static string Root
        {
            get
            {
                if (root == null)
                {
                    root = ResolveRoot();
                }

                return root;
            }
        }

        /// <summary>True in a shipped build: the JSON is inside the pak, and nothing is written beside it.</summary>
        public static bool Packed
        {
            get { return Root != null && pak != null; }
        }

        /// <summary>A picture's JSON (Images, NAME.rig.json and the like) is in Content/Rigs since the pictures were sorted into folders (Fabio, 2026-12-15).</summary>
        private static string[] Sorted(string[] parts)
        {
            if (parts.Length == 2 && string.Equals(parts[0], "Images", StringComparison.OrdinalIgnoreCase)
                && (parts[1].EndsWith(".json", StringComparison.OrdinalIgnoreCase) || parts[1].EndsWith(".warnings", StringComparison.OrdinalIgnoreCase)))
            {
                return new[] { "Rigs", parts[1] };
            }

            return parts;
        }

        /// <summary>Full path of something under Content, given the parts below it.</summary>
        public static string Under(params string[] parts)
        {
            parts = Sorted(parts);
            string path = Root;

            for (int i = 0; i < parts.Length; i++)
            {
                path = Path.Combine(path, parts[i]);
            }

            return path;
        }

        /// <summary>True when a JSON file under Content is there to read, loose or in the pak.</summary>
        public static bool Exists(params string[] parts)
        {
            parts = Sorted(parts);
            return Packed ? pak.ContainsKey(PakName(parts)) : File.Exists(Under(parts));
        }

        /// <summary>The text of a JSON file under Content, loose or from the pak.</summary>
        public static string ReadText(params string[] parts)
        {
            parts = Sorted(parts);
            if (!Packed)
            {
                return File.ReadAllText(Under(parts));
            }

            if (!pak.TryGetValue(PakName(parts), out string text))
            {
                throw new FileNotFoundException("Not in " + Pak.FileName + ": " + PakName(parts));
            }

            return text;
        }

        private static string PakName(string[] parts)
        {
            return string.Join("/", parts).Replace('\\', '/');
        }

        private static string ResolveRoot()
        {
            string beside = Path.Combine(AppContext.BaseDirectory, "Content");
            string packed = Path.Combine(beside, Pak.FileName);

            if (File.Exists(packed))
            {
                pak = Pak.Read(packed);
                return beside;
            }

            DirectoryInfo dir = new DirectoryInfo(AppContext.BaseDirectory);

            for (int depth = 0; depth < 6 && dir != null; depth++)
            {
                if (dir.GetFiles("*.csproj").Length > 0)
                {
                    return Path.Combine(dir.FullName, "Content");
                }

                dir = dir.Parent;
            }

            return beside;
        }
    }
}
