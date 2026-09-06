[CmdletBinding()]
param()
$ErrorActionPreference = 'Stop'
$root = Join-Path $env:LOCALAPPDATA 'vscode-hidden-client-current'
$source = Join-Path $root 'src'
$archive = Join-Path $env:USERPROFILE 'Downloads\panel-incomplete-revival-diagnosis-source.tar.gz'
$candidate = '3c8330bd096a23b853e26b151d5b4645582ff444'
$base = '5c600f8a6f101337444d519286c0e064b7c68422'
$ready = Join-Path $root 'build-ready.json'
$app = Join-Path $root 'VSCode-win32-x64'
$backup = Join-Path $root 'VSCode-win32-x64-pending-editor-control-5c600f8a6f'
if ((Get-FileHash -Algorithm SHA256 $archive).Hash.ToLowerInvariant() -ne 'a1c2c63f6bd6e33c5117d99986441b76cc1b589ad90079bc913f08026e347dec') {
    throw 'Canonical diagnosis archive checksum mismatch.'
}
if ((Get-Content $ready -Raw | ConvertFrom-Json).sourceCommit -ne $base) {
    throw 'Expected the verified pending-editor candidate source baseline.'
}
if (Get-CimInstance Win32_Process | Where-Object { $_.ExecutablePath -and $_.ExecutablePath.StartsWith($app + '\', [System.StringComparison]::OrdinalIgnoreCase) }) {
    throw 'Scoped test application is running; finish its test before staging.'
}
if (Test-Path $backup) { throw 'Backup already exists; inspect before resuming.' }
Move-Item $app $backup
Move-Item $ready (Join-Path $root 'pending-editor-5c600-control-build-ready.json')
# Canonical diff: only terminalService.ts and remoteTerminalBackend.ts logging.
# Dependencies, extension source and build tooling match the packaged baseline.
tar.exe -xf $archive -C $source
if ($LASTEXITCODE) { throw 'Diagnosis archive extraction failed.' }
& (Join-Path $PSScriptRoot 'build-hidden-client-current-windows.ps1') -SourceCommit $candidate -Resume -RebuildCoreOnly
& (Join-Path $PSScriptRoot 'apply-windows-vm-current-official-identity.ps1') -ServerCommit $candidate -TargetApp (Join-Path $app 'resources\app')
