[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)][string]$Source,
    [Parameter(Mandatory=$true)][string]$Archive,
    [Parameter(Mandatory=$true)][ValidatePattern('^[a-f0-9]{64}$')][string]$ArchiveSha256,
    [Parameter(Mandatory=$true)][ValidatePattern('^[a-f0-9]{40}$')][string]$BaselineCommit,
    [string]$Python = (Join-Path $env:LOCALAPPDATA 'vscode-terminal-restoration-insiders-test\tools\python-3.13.7-embed-amd64\python.exe')
)
$ErrorActionPreference = 'Stop'
$sourcePath = [IO.Path]::GetFullPath($Source).TrimEnd('\')
$sourceItem = Get-Item -LiteralPath $sourcePath
if ($sourceItem.Name -ne 'src' -or !$sourceItem.PSIsContainer -or
    ($sourceItem.Attributes -band [IO.FileAttributes]::ReparsePoint)) {
    throw 'Require an explicit physical source directory named src.'
}
$core = Join-Path $sourcePath 'src'
$coreItem = Get-Item -LiteralPath $core
if (!$coreItem.PSIsContainer -or ($coreItem.Attributes -band [IO.FileAttributes]::ReparsePoint)) {
    throw 'Existing core source must be a physical directory.'
}
if ((Get-FileHash -LiteralPath $Archive -Algorithm SHA256).Hash.ToLower() -ne $ArchiveSha256) {
    throw 'Archive checksum mismatch; source was not changed.'
}
$reader = Join-Path $PSScriptRoot 'windows-source-archive.py'
if (!(Test-Path -LiteralPath $Python -PathType Leaf) -or !(Test-Path -LiteralPath $reader -PathType Leaf)) {
    throw 'UTF-8 archive reader or pinned Python is missing; source was not changed.'
}
$inventory = & $Python $reader inventory --archive $Archive --sha256 $ArchiveSha256
if ($LASTEXITCODE -ne 0) { throw 'Cannot inspect archive; source was not changed.' }
$decodedInventory = ConvertFrom-Json -InputObject $inventory
# PowerShell 5 emits a JSON array as one pipeline object. Assign it first so
# the following pipeline enumerates names, not a single wrapped array.
$expected = @($decodedInventory | Sort-Object)
if ($expected.Count -eq 0) { throw 'Archive contains no core source files.' }
$backup = Join-Path (Split-Path $sourcePath) ('core-backups\'+$BaselineCommit)
if (Test-Path -LiteralPath $backup) { throw 'Core backup already exists; inspect it instead of restaging.' }
# Preserve the complete old core, including files absent in the new branch.
# An archive overlay alone would leave those old production/test files behind.
New-Item -ItemType Directory -Path $backup | Out-Null
Move-Item -LiteralPath $core -Destination (Join-Path $backup 'src')
foreach ($name in @('out', 'out-build', 'out-vscode', 'out-vscode-min')) {
    $output = Join-Path $sourcePath $name
    if (Test-Path -LiteralPath $output) {
        Move-Item -LiteralPath $output -Destination (Join-Path $backup $name)
    }
}
& $Python $reader extract --archive $Archive --sha256 $ArchiveSha256 --source $sourcePath | Out-Null
if ($LASTEXITCODE -ne 0) { throw "Archive extraction failed; original core is retained at $backup" }
$actual = @(Get-ChildItem -LiteralPath $core -Recurse -File -Force | ForEach-Object {
    $_.FullName.Substring($sourcePath.Length+1).Replace('\','/')
} | Sort-Object)
if (Compare-Object -ReferenceObject $expected -DifferenceObject $actual -CaseSensitive) {
    throw "Extracted core inventory differs; original core is retained at $backup"
}
@{archiveSha256=$ArchiveSha256; baseline=$BaselineCommit; backup=$backup;
  coreFileCount=$actual.Count; staged=(Get-Date).ToUniversalTime().ToString('o')} |
    ConvertTo-Json | Set-Content -LiteralPath (Join-Path $backup 'staged-core.json') -Encoding ascii
Write-Output "Staged exact archive core ($($actual.Count) files); previous core retained at $backup"
$global:LASTEXITCODE = 0
