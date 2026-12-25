using System.Text.RegularExpressions;
using UnityEditor;

namespace Patria.Host.Editor
{
    /// <summary>The generated .csproj files as plain C# projects Visual Studio opens without the "Game development with Unity" workload.</summary>
    public sealed class PlainProjects : AssetPostprocessor
    {
        private static string OnGeneratedCSProject(string path, string content)
        {
            content = Regex.Replace(content, @"\s*<ProjectTypeGuids>[^<]*</ProjectTypeGuids>", string.Empty);
            //--- Every assembly comes from Unity's folder (NoStdLib); 4.7.1 only steers the lookup, and its pack comes with that workload.
            content = content.Replace("<TargetFrameworkVersion>v4.7.1</TargetFrameworkVersion>", "<TargetFrameworkVersion>v4.7.2</TargetFrameworkVersion>");
            //--- The shim defines ZipArchive again beside netstandard's, which only the IDE's build sees (Unity's compiler leaves it out).
            return Regex.Replace(content, @"\s*<Reference Include=""System\.IO\.Compression"">\s*<HintPath>[^<]*</HintPath>\s*<Private>False</Private>\s*</Reference>", string.Empty);
        }
    }
}
