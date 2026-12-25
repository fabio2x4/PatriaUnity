# Builds the folder that goes to Steam: publish\Patria, self-contained for win-x64.
#   pwsh tools\ship\publish.ps1            the shipping build
#   pwsh tools\ship\publish.ps1 -Loose     the same, with content uncompressed and the JSON left as loose files
param(
    [string]$Out,
    [switch]$Loose
)

$ErrorActionPreference = 'Stop'
$repo = (Resolve-Path "$PSScriptRoot\..\..").Path
$project = Join-Path $repo 'PMGuanabo2x4'
if (-not $Out) { $Out = Join-Path $repo 'publish\Patria' }
$cache = Join-Path $repo 'publish\content'

if (Test-Path $Out) { Remove-Item $Out -Recurse -Force }

dotnet publish (Join-Path $project 'PMGuanabo2x4.csproj') -c Release -r win-x64 --self-contained true -p:Ship=true -o $Out --nologo -v quiet
if ($LASTEXITCODE -ne 0) { throw "dotnet publish failed ($LASTEXITCODE)" }

$content = Join-Path $Out 'Content'

if (-not $Loose) {
    # Content.mgcb stays uncompressed so dev builds are quick; the shipped copy is built again, compressed, into its own cache.
    Push-Location $project
    try {
        dotnet mgcb /quiet '/@:Content/Content.mgcb' /platform:DesktopGL /compress:True `
            "/outputDir:$($cache.Replace('\','/'))/out" "/intermediateDir:$($cache.Replace('\','/'))/obj" `
            "/workingDir:$($project.Replace('\','/'))/Content/"
        if ($LASTEXITCODE -ne 0) { throw "mgcb failed ($LASTEXITCODE)" }
    }
    finally { Pop-Location }

    foreach ($built in Get-ChildItem $content -Recurse -File -Include *.xnb, *.ogg) {
        $relative = $built.FullName.Substring($content.Length + 1)
        $compressed = Join-Path "$cache\out" $relative
        if (-not (Test-Path $compressed)) { throw "No compressed copy of $relative" }
        Copy-Item $compressed $built.FullName -Force
    }

    # The JSON goes into one zip with its bytes scrambled; Services/Pak.cs holds the same phrase and reads it back.
    $json = Get-ChildItem $content -Recurse -File -Filter *.json
    $memory = New-Object IO.MemoryStream
    $zip = New-Object IO.Compression.ZipArchive($memory, [IO.Compression.ZipArchiveMode]::Create, $true)
    foreach ($file in $json) {
        $entry = $zip.CreateEntry($file.FullName.Substring($content.Length + 1).Replace('\', '/'), [IO.Compression.CompressionLevel]::Optimal)
        $stream = $entry.Open()
        $bytes = [IO.File]::ReadAllBytes($file.FullName)
        $stream.Write($bytes, 0, $bytes.Length)
        $stream.Dispose()
    }
    $zip.Dispose()

    $pak = $memory.ToArray()
    $key = [Security.Cryptography.SHA256]::HashData([Text.Encoding]::UTF8.GetBytes('Con todos, y para el bien de todos'))
    for ($i = 0; $i -lt $pak.Length; $i++) { $pak[$i] = $pak[$i] -bxor $key[$i % $key.Length] }
    [IO.File]::WriteAllBytes((Join-Path $content 'patria.pak'), $pak)

    $json | Remove-Item -Force
    Get-ChildItem $content -Directory | Where-Object { -not (Get-ChildItem $_.FullName -Recurse -File) } | Remove-Item -Recurse -Force
    "Packed $($json.Count) JSON files into patria.pak ($([int]($pak.Length / 1KB)) KB)"
}

$files = Get-ChildItem $Out -Recurse -File
"{0}: {1} files, {2:N2} GB" -f $Out, $files.Count, (($files | Measure-Object Length -Sum).Sum / 1GB)
