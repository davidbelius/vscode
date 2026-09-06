[CmdletBinding()]
param([switch]$ResumeBuild)
$ErrorActionPreference = 'Stop'
$root = Join-Path $env:LOCALAPPDATA 'vscode-hidden-client-current'
$source = Join-Path $root 'src'
$archive = Join-Path $env:USERPROFILE 'Downloads\panel-incomplete-revival-independent-source.tar.gz'
$candidate = 'b63e9f4cc483306cf4fcb09b501a6fbddb928ac5'
$base = '3c8330bd096a23b853e26b151d5b4645582ff444'
$ready = Join-Path $root 'build-ready.json'
$app = Join-Path $root 'VSCode-win32-x64'
$backup = Join-Path $root 'VSCode-win32-x64-panel-diagnosis-3c8330bd096'
$sourceBackup = Join-Path $root 'source-src-panel-diagnosis-3c8330bd096'
if ((Get-FileHash -Algorithm SHA256 $archive).Hash.ToLowerInvariant() -ne '1e6e93fb6c54aebb5aa91b57ef5eff4b02c4e1fe73616a40976865b50dffef89') {
    throw 'Canonical independent-fix archive checksum mismatch.'
}
if (-not $ResumeBuild -and (Get-Content $ready -Raw | ConvertFrom-Json).sourceCommit -ne $base) {
    throw 'Expected the verified panel-revival diagnostic baseline.'
}
if (Get-CimInstance Win32_Process | Where-Object { $_.ExecutablePath -and $_.ExecutablePath.StartsWith($app + '\', [System.StringComparison]::OrdinalIgnoreCase) }) {
    throw 'Scoped test application is running; finish its test before staging.'
}
if (-not $ResumeBuild) {
if ((Test-Path $backup) -or (Test-Path $sourceBackup)) { throw 'Backup exists; inspect before resuming.' }
Move-Item $app $backup
Move-Item (Join-Path $source 'src') $sourceBackup
Move-Item $ready (Join-Path $root 'panel-diagnosis-3c833-control-build-ready.json')
# The fresh src subtree excludes integration-only files absent from this
# independent branch. Manifests/build tooling/extensions match the baseline.
tar.exe -xf $archive -C $source
if ($LASTEXITCODE) { throw 'Independent-fix archive extraction failed.' }
} elseif (-not (Test-Path $backup) -or -not (Test-Path $sourceBackup) -or (Test-Path $ready)) {
    throw 'ResumeBuild requires the interrupted staged build and both preserved backups.'
}
& (Join-Path $PSScriptRoot 'build-hidden-client-current-windows.ps1') -SourceCommit $candidate -Resume -RebuildCoreOnly
& (Join-Path $PSScriptRoot 'apply-windows-vm-current-official-identity.ps1') -ServerCommit $candidate -TargetApp (Join-Path $app 'resources\app')
