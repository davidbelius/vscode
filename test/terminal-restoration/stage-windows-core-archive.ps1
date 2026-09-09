[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)][string]$Source,
    [Parameter(Mandatory=$true)][string]$Archive,
    [Parameter(Mandatory=$true)][ValidatePattern('^[a-f0-9]{64}$')][string]$ArchiveSha256,
    [Parameter(Mandatory=$true)][ValidatePattern('^[a-f0-9]{40}$')][string]$BaselineCommit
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
$tar = Join-Path $env:WINDIR 'System32\tar.exe'
$members = @(& $tar -tf $Archive)
if ($LASTEXITCODE -ne 0) { throw 'Cannot inspect archive; source was not changed.' }
foreach ($name in $members) {
    if ($name.StartsWith('/') -or $name.Contains(':') -or $name.Contains('\') -or ($name.Split('/') -contains '..')) {
        throw 'Unsafe archive member; source was not changed.'
    }
}
$expected = @($members | Where-Object { $_.StartsWith('src/') -and !$_.EndsWith('/') } | Sort-Object)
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
& $tar -xf $Archive -C $sourcePath --exclude='extensions/terminal-suggest/src/test/fixtures/symlink-test/symlink-executable.sh'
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
