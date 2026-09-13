# Move a retired build's generated source/cache tree without deleting any files.
[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)][ValidatePattern('^vscode-[a-z0-9-]+$')][string]$SourceRootName,
    [Parameter(Mandatory=$true)][ValidatePattern('^vscode-[a-z0-9-]+$')][string]$DestinationRootName,
    [Parameter(Mandatory=$true)][ValidatePattern('^[a-f0-9]{40}$')][string]$ExpectedCommit
)
$ErrorActionPreference = 'Stop'
if ($SourceRootName -eq $DestinationRootName) { throw 'Require different build roots.' }
$fromRoot = [IO.Path]::GetFullPath((Join-Path $env:LOCALAPPDATA $SourceRootName))
$toRoot = [IO.Path]::GetFullPath((Join-Path $env:LOCALAPPDATA $DestinationRootName))
$from = Join-Path $fromRoot 'src'
$to = Join-Path $toRoot 'src'
foreach ($path in @($fromRoot,$from)) {
    $item = Get-Item -LiteralPath $path
    if (!$item.PSIsContainer -or ($item.Attributes -band [IO.FileAttributes]::ReparsePoint)) {
        throw 'Require physical source/cache directories.'
    }
}
if (Test-Path -LiteralPath $toRoot) { throw 'Destination build root already exists.' }
$raw = [IO.File]::ReadAllText((Join-Path $fromRoot 'build-ready.json'))
if (($raw | ConvertFrom-Json).sourceCommit -ne $ExpectedCommit) { throw 'Cache commit mismatch.' }
if (Get-CimInstance Win32_Process | Where-Object {
    ($_.ExecutablePath -and $_.ExecutablePath.StartsWith($fromRoot + '\', [StringComparison]::OrdinalIgnoreCase)) -or
    ($_.CommandLine -and $_.CommandLine.IndexOf($fromRoot, [StringComparison]::OrdinalIgnoreCase) -ge 0)
}) { throw 'Source build root has a live process.' }
$hashes = @{}
foreach ($name in @('.nvmrc','.npmrc','package.json','package-lock.json','build/package.json',
    'build/package-lock.json','remote/package.json','remote/package-lock.json')) {
    $hashes[$name] = (Get-FileHash -LiteralPath (Join-Path $from $name) -Algorithm SHA256).Hash.ToLower()
}
if (!(Test-Path -LiteralPath (Join-Path $from 'node_modules/gulp/bin/gulp.js') -PathType Leaf)) {
    throw 'Dependency cache is incomplete.'
}
New-Item -ItemType Directory -Path $toRoot | Out-Null
Move-Item -LiteralPath $from -Destination $to
foreach ($entry in $hashes.GetEnumerator()) {
    if ((Get-FileHash -LiteralPath (Join-Path $to $entry.Key) -Algorithm SHA256).Hash.ToLower() -ne $entry.Value) {
        throw "Moved cache identity mismatch; preserved at $to"
    }
}
$receipt = [ordered]@{movedAt=(Get-Date).ToUniversalTime().ToString('o'); baseline=$ExpectedCommit;
    source=$from; destination=$to; originalBuildReadyRaw=$raw; inputSha256=$hashes;
    note='Source directory relocated, not deleted. Old packaged application and root receipts remain in place.'}
$json = $receipt | ConvertTo-Json -Depth 5
[IO.File]::WriteAllText((Join-Path $toRoot 'moved-cache.json'),$json,(New-Object Text.UTF8Encoding($false)))
$json
