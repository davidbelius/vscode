[CmdletBinding()]
param(
    [string]$IntegrationCommit = '6129346e66b019488298d302166b9c32ed292259'
)

$ErrorActionPreference = 'Stop'
$root = Join-Path $env:LOCALAPPDATA 'vscode-terminal-restoration-insiders-test'
$output = Join-Path $root 'VSCode-win32-x64-stable'
if (-not (Test-Path $output)) { $output = Join-Path $root 'VSCode-win32-x64' }
$officialRoot = Join-Path $root 'official-stable-1.135.0'
$officialProductFile = Get-ChildItem $officialRoot -Filter product.json -Recurse |
    Where-Object { $_.FullName -match '[\\/]resources[\\/]app[\\/]product\.json$' } |
    Select-Object -First 1
if (-not $officialProductFile) { throw "Official product.json was not found below $officialRoot" }

$app = Join-Path $output 'resources\app'
$officialApp = Split-Path $officialProductFile.FullName
$product = Get-Content $officialProductFile.FullName -Raw | ConvertFrom-Json
$product.commit = $IntegrationCommit
$product.version = '1.135.0'
$product.quality = 'stable'
$product.win32VersionedUpdate = $false
$product.PSObject.Properties.Remove('checksums')
$product.PSObject.Properties.Remove('checksumFailMoreInfoUrl')
$utf8NoBom = New-Object System.Text.UTF8Encoding($false)
[IO.File]::WriteAllText((Join-Path $app 'product.json'), ($product | ConvertTo-Json -Depth 100), $utf8NoBom)
New-Item -ItemType Directory -Force (Join-Path $app 'node_modules\vsda') | Out-Null
& robocopy (Join-Path $officialApp 'node_modules\vsda') (Join-Path $app 'node_modules\vsda') /MIR /R:2 /W:1 /NFL /NDL /NP
if ($LASTEXITCODE -ge 8) { throw "VSDA copy failed: $LASTEXITCODE" }

$defaultOutput = Join-Path $root 'VSCode-win32-x64'
if ($output -ne $defaultOutput) {
    Remove-Item $defaultOutput -Recurse -Force -ErrorAction SilentlyContinue
    Move-Item $output $defaultOutput
    $output = $defaultOutput
}
@{
    integrationCommit = $IntegrationCommit
    builtAt = (Get-Date).ToString('o')
} | ConvertTo-Json | Set-Content -Encoding ascii (Join-Path $root 'stable-remote-layout-rewrite-build.json')
Write-Host "BUILD READY: $output ($IntegrationCommit)"
$global:LASTEXITCODE = 0
