# PowerShell 7 (pwsh), not bash; cd C:\Users\Fabio\source\repos\pmguanabo2x4 (the repo root) and run the lines below.
# Strips every old version of media files (versions not in HEAD) from git history, to keep Bitbucket under its size limit.
#   pwsh tools/git/strip-old-media.ps1                 # dry run: what would go and how much it frees
#   pwsh tools/git/strip-old-media.ps1 -Apply          # backup clone beside the repo, then rewrite history
#   pwsh tools/git/strip-old-media.ps1 -Apply -Push    # same, then force-push master
# Current files never change: the HEAD tree is checked identical before anything is pushed.
# Every rewrite changes commit ids, so the push re-uploads the whole history; it refuses to rewrite for less than -MinMiB.
# Needs git-filter-repo: py -m pip install --user git-filter-repo
param(
    [string]$Path = '.',
    [string[]]$Extensions = @('.png', '.jpg', '.jpeg', '.bmp', '.wav', '.ogg', '.mp3', '.xwb'),
    [int]$MinMiB = 50,
    [switch]$Apply,
    [switch]$Push,
    [string]$Branch = 'master'
)
$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = [Text.Encoding]::UTF8

function Invoke-Git { $out = & git -c core.quotepath=false @args; if ($LASTEXITCODE) { throw "git $args failed" }; $out }
function Get-PackMiB { [double]((Invoke-Git count-objects -v | Where-Object { $_ -like 'size-pack:*' }) -replace '\D') / 1024 }

$repo = (Resolve-Path $Path).Path
Set-Location (& git -C $repo rev-parse --show-toplevel)
$repo = (Get-Location).Path
if ($Push -and -not $Apply) { throw '-Push needs -Apply.' }
if ((Invoke-Git branch --show-current) -ne $Branch) { throw "Check out $Branch first." }
if ($Apply -and (Invoke-Git status --porcelain --untracked-files=no)) { throw 'Tracked files have changes; commit or stash them first.' }

# Blobs that must stay: HEAD, plus every stash's work tree, index and untracked parts
$keep = [Collections.Generic.HashSet[string]]::new()
$trees = @('HEAD') + @(Invoke-Git stash list --format=%H | ForEach-Object { $_; "$_^2"; "$_^3" })
foreach ($t in $trees) {
    & git rev-parse -q --verify "$t^{tree}" *> $null
    if ($LASTEXITCODE) { continue }
    Invoke-Git ls-tree -r --format='%(objectname)' $t | ForEach-Object { [void]$keep.Add($_) }
}

# Every media blob in history that is not kept
$paths = @{}
Invoke-Git rev-list --objects --all | ForEach-Object {
    $id, $p = $_ -split ' ', 2
    if ($p -and -not $paths.ContainsKey($id)) { $paths[$id] = $p }
}
$media = $paths.Keys | Where-Object { -not $keep.Contains($_) -and $Extensions -contains [IO.Path]::GetExtension($paths[$_]).ToLower() }
$strip = @($media | git cat-file --batch-check='%(objectname) %(objecttype) %(objectsize:disk)' | ForEach-Object {
    $id, $type, $disk = $_ -split ' '
    if ($type -eq 'blob') { [pscustomobject]@{ Id = $id; Path = $paths[$id]; MiB = [long]$disk / 1MB } }
})

$total = [double]($strip | Measure-Object MiB -Sum).Sum
'{0} old media versions, about {1:N0} MiB of {2:N0} MiB packed history.' -f $strip.Count, $total, (Get-PackMiB)
$strip | Group-Object Path | ForEach-Object { [pscustomobject]@{ MiB = [math]::Round(($_.Group | Measure-Object MiB -Sum).Sum, 1); Versions = $_.Count; Path = $_.Name } } |
    Sort-Object MiB -Descending | Select-Object -First 20 | Format-Table -AutoSize | Out-Host
if (-not $strip) { 'Nothing to strip.'; return }
if ($total -lt $MinMiB) { 'Only {0:N0} MiB to gain, under -MinMiB {1}: not worth a rewrite and a full re-upload.' -f $total, $MinMiB; return }
if (-not $Apply) { 'Dry run. Add -Apply to rewrite history (and -Push to force-push).'; return }

& py -m git_filter_repo --version *> $null
if ($LASTEXITCODE) { throw 'git-filter-repo missing: py -m pip install --user git-filter-repo' }

# The remote's tip must already be in local history: nothing is lost, and the push can lease on it
$remote = Invoke-Git remote get-url origin
$remoteTip = ((Invoke-Git ls-remote origin "refs/heads/$Branch") -split '\s')[0]
if ($remoteTip) {
    & git cat-file -e "$remoteTip^{commit}" 2>$null
    if ($LASTEXITCODE) { throw "origin/$Branch ($remoteTip) is not in local history; push or pull until they match, then run again." }
    & git merge-base --is-ancestor $remoteTip HEAD
    if ($LASTEXITCODE) { throw "origin/$Branch has commits that are not in local $Branch; pull them first." }
}
$upstream = & git config "branch.$Branch.merge"

$backup = Join-Path (Split-Path $repo) ("{0} - backup {1}" -f (Split-Path $repo -Leaf), (Get-Date -Format 'MM.dd.yyyy'))
if (Test-Path $backup) { $backup += ' ' + (Get-Date -Format 'HHmm') }
"Backing up the full history to $backup"
Invoke-Git clone --quiet --no-local $repo $backup | Out-Null

$tree = Invoke-Git rev-parse 'HEAD^{tree}'
$list = Join-Path ([IO.Path]::GetTempPath()) 'strip-old-media.txt'
[IO.File]::WriteAllText($list, (($strip.Id) -join "`n") + "`n")
# Each run is its own filtering, so drop the marker that makes filter-repo ask about continuing the last one
Remove-Item (Join-Path (Invoke-Git rev-parse --absolute-git-dir) 'filter-repo\already_ran') -ErrorAction SilentlyContinue
& py -m git_filter_repo --force --strip-blobs-with-ids $list
if ($LASTEXITCODE) { throw 'git-filter-repo failed; the backup is untouched.' }
Remove-Item $list
# filter-repo leaves hash-named files in .git when it rewrites stashes on Windows; git warns they are ambiguous
Get-ChildItem (Invoke-Git rev-parse --absolute-git-dir) -File | Where-Object Name -match '^[0-9a-f]{40}$' | Remove-Item

if ((Invoke-Git rev-parse 'HEAD^{tree}') -ne $tree) { throw "HEAD tree changed; do not push. Full history is in $backup" }
# filter-repo drops origin and the branch's upstream; put both back so a plain push and pull keep working
if (-not ((Invoke-Git remote) -contains 'origin')) { Invoke-Git remote add origin $remote }
Invoke-Git config "branch.$Branch.remote" origin
Invoke-Git config "branch.$Branch.merge" ($upstream ? $upstream : "refs/heads/$Branch")
'HEAD tree unchanged. Packed history now {0:N0} MiB.' -f (Get-PackMiB)

# Lease on the tip read before the rewrite: the push fails rather than overwrite anything pushed since
$lease = $remoteTip ? "--force-with-lease=${Branch}:$remoteTip" : '--force'
if ($Push) {
    Invoke-Git push $lease -u origin $Branch
    "Pushed $Branch. Bitbucket shows the smaller size after its garbage collection; ask Atlassian support if it does not drop."
} else {
    "Not pushed. When ready, run exactly: git push $lease -u origin $Branch"
}
