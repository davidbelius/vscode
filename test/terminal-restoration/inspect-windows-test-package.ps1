# Read-only package evidence. Invoke through the checksum-pinned JSON dispatcher.
[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)][ValidatePattern('^vscode-[a-z0-9-]+$')][string]$RootName,
    [Parameter(Mandatory=$true)][ValidatePattern('^[a-f0-9]{40}$')][string]$ExpectedCommit,
    [Parameter(Mandatory=$true)][ValidatePattern('^1\.[0-9]+\.[0-9]+$')][string]$ExpectedVersion,
    [Parameter(Mandatory=$true)][ValidateSet('Code - OSS.exe','Code.exe')][string]$ExecutableName
)
$ErrorActionPreference = 'Stop'
$root = Join-Path $env:LOCALAPPDATA $RootName
$packageRoot = Join-Path $root 'VSCode-win32-x64'
$app = Join-Path $packageRoot 'resources/app'
function Read-Receipt([string]$Path) {
    if (!(Test-Path -LiteralPath $Path -PathType Leaf)) { throw "Missing receipt: $Path" }
    $raw = [IO.File]::ReadAllText($Path)
    [pscustomobject]@{path=$Path; raw=$raw; value=($raw | ConvertFrom-Json)}
}
$ready = Read-Receipt (Join-Path $root 'build-ready.json')
$product = Read-Receipt (Join-Path $app 'product.json')
$manifest = Read-Receipt (Join-Path $app 'package.json')
if ($ready.value.sourceCommit -ne $ExpectedCommit -or $product.value.commit -ne $ExpectedCommit) {
    throw 'Package/build receipt commit mismatch.'
}
if ($manifest.value.version -ne $ExpectedVersion) { throw 'Package version mismatch.' }
if (!$manifest.value.main) { throw 'Package main is missing.' }
$main = [IO.Path]::GetFullPath((Join-Path $app $manifest.value.main))
if (!$main.StartsWith([IO.Path]::GetFullPath($app) + '\', [StringComparison]::OrdinalIgnoreCase)) {
    throw 'Package main escapes app directory.'
}
$payloads = @()
foreach ($path in @((Join-Path $packageRoot $ExecutableName), $main,
    (Join-Path $app 'out/vs/workbench/workbench.desktop.main.js'),
    (Join-Path $app 'product.json'), (Join-Path $app 'package.json'))) {
    if (!(Test-Path -LiteralPath $path -PathType Leaf)) { throw "Missing package payload: $path" }
    $file = Get-Item -LiteralPath $path
    if ($file.Attributes -band [IO.FileAttributes]::ReparsePoint) { throw "Payload is a reparse point: $path" }
    $payloads += [pscustomobject]@{path=$file.FullName; bytes=$file.Length;
        sha256=(Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash.ToLower()}
}
$qualified = $null
if (Test-Path -LiteralPath (Join-Path $root 'package-qualified.json') -PathType Leaf) {
    $qualified = Read-Receipt (Join-Path $root 'package-qualified.json')
    if ($qualified.value.commit -ne $ExpectedCommit) { throw 'Configuration receipt commit mismatch.' }
}
[ordered]@{observedAt=(Get-Date).ToUniversalTime().ToString('o'); root=$root;
    commit=$ExpectedCommit; version=$ExpectedVersion; executable=$ExecutableName;
    buildReady=$ready; product=$product; package=$manifest; configured=$qualified;
    payloads=$payloads} | ConvertTo-Json -Depth 30
