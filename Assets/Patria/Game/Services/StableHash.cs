namespace PMGuanabo2x4.Services
{
    /// <summary>A string's hash that is the same in every run, unlike string.GetHashCode, which .NET varies per process.</summary>
    public static class StableHash
    {
        /// <summary>FNV-1a of the text, as a non-negative int for a Random seed.</summary>
        public static int Of(string text)
        {
            uint h = 2166136261;

            foreach (char c in text ?? string.Empty)
            {
                h = (h ^ c) * 16777619;
            }

            return (int)(h & 0x7FFFFFFF);
        }
    }
}
