using System;
using System.IO;
using System.Linq;

namespace Patria.Xna
{
    /// <summary>The .NET 8 calls the game made that Unity's .NET Standard 2.1 lacks, done the long way.</summary>
    public static class Polyfills
    {
        public static void Move(string from, string to, bool overwrite)
        {
            if (overwrite && File.Exists(to))
            {
                File.Delete(to);
            }

            File.Move(from, to);
        }

        /// <summary>TimeSpan.FromSeconds as .NET 8 has it, to the tick: Unity's rounds to whole milliseconds, which made the game's 1/60 s step 17 ms.</summary>
        public static TimeSpan Seconds(double seconds)
        {
            return TimeSpan.FromTicks((long)(seconds * TimeSpan.TicksPerSecond));
        }

        /// <summary>Split with RemoveEmptyEntries and TrimEntries.</summary>
        public static string[] SplitTrimmed(string text, char separator)
        {
            return text.Split(separator).Select(s => s.Trim()).Where(s => s.Length > 0).ToArray();
        }

        public static T[] Values<T>() where T : struct, Enum
        {
            return (T[])Enum.GetValues(typeof(T));
        }

        public static byte[] Sha256(byte[] data)
        {
            using (var sha = System.Security.Cryptography.SHA256.Create())
            {
                return sha.ComputeHash(data);
            }
        }
    }
}

namespace System.Runtime.CompilerServices
{
    //--- C# 11's required members and C# 9's init, for code that keeps them.
    internal static class IsExternalInit { }
}
