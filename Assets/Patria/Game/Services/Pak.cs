using System;
using System.Collections.Generic;
using System.IO;
using System.IO.Compression;
using System.Security.Cryptography;
using System.Text;

namespace PMGuanabo2x4.Services
{
    /// <summary>The shipped JSON in one file: a zip with its bytes scrambled, written by tools/ship/publish.ps1.</summary>
    public static class Pak
    {
        public const string FileName = "patria.pak";

        //--- The same phrase is in publish.ps1. It stops Notepad, not a determined person.
        private static readonly byte[] Key = Patria.Xna.Polyfills.Sha256(Encoding.UTF8.GetBytes("Con todos, y para el bien de todos"));

        /// <summary>Every file in the pak as text, by its path under Content with forward slashes.</summary>
        public static Dictionary<string, string> Read(string path)
        {
            byte[] bytes = File.ReadAllBytes(path);

            for (int i = 0; i < bytes.Length; i++)
            {
                bytes[i] ^= Key[i % Key.Length];
            }

            var files = new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase);

            using (var zip = new ZipArchive(new MemoryStream(bytes), ZipArchiveMode.Read))
            {
                foreach (ZipArchiveEntry entry in zip.Entries)
                {
                    using (var reader = new StreamReader(entry.Open(), Encoding.UTF8))
                    {
                        files[entry.FullName.Replace('\\', '/')] = reader.ReadToEnd();
                    }
                }
            }

            return files;
        }
    }
}
