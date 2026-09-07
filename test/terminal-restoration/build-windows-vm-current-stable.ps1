[CmdletBinding()]
param(
    [string]$IntegrationCommit = '6129346e66b019488298d302166b9c32ed292259'
)

$ErrorActionPreference = 'Stop'

$root = Join-Path $env:LOCALAPPDATA 'vscode-terminal-restoration-insiders-test'
$source = Join-Path $root 'src-current-stable-integration'
$tools = Join-Path $root 'tools'
$archive = Join-Path $env:USERPROFILE 'Downloads\stable-remote-layout-rewrite-source.tar.gz'
$output = Join-Path $root 'VSCode-win32-x64'
$officialRoot = Join-Path $root 'official-stable-1.135.0'
$officialArchive = Join-Path $root 'downloads\official-stable-1.135.0.zip'

if (-not (Test-Path $archive)) { throw "Source archive is missing: $archive" }
Remove-Item $source -Recurse -Force -ErrorAction SilentlyContinue
New-Item -ItemType Directory -Force -Path $source | Out-Null
tar.exe -xf $archive -C $source
if ($LASTEXITCODE -ne 0) { throw "Source extraction failed: $LASTEXITCODE" }

$nodeVersion = (Get-Content (Join-Path $source '.nvmrc') -Raw).TrimStart('v').Trim()
$nodeRoot = Join-Path $tools "node-v$nodeVersion-win-x64"
if (-not (Test-Path (Join-Path $nodeRoot 'node.exe'))) { throw "Required Node toolchain is missing: $nodeRoot" }
$python = Get-ChildItem $tools -Directory -Filter 'python-*-embed-amd64' | Select-Object -First 1
if (-not $python) { throw 'Embedded Python is missing.' }

$signToolDir = 'C:\Program Files (x86)\Windows Kits\10\bin\10.0.26100.0\x64'
$env:Path = "$nodeRoot;$signToolDir;C:\Windows\System32;C:\Windows;C:\Program Files\Git\cmd;$env:Path"
$env:VSCODE_QUALITY = 'stable'
$env:BUILD_SOURCEVERSION = $IntegrationCommit
$env:npm_config_arch = 'x64'
$env:NODE_OPTIONS = '--max-old-space-size=4096'
$env:PYTHON = Join-Path $python.FullName 'python.exe'
$env:npm_config_python = $env:PYTHON

Push-Location $source
try {
    & 'C:\Program Files\Git\cmd\git.exe' init
    if ($LASTEXITCODE -ne 0) { throw "git init failed: $LASTEXITCODE" }
    & 'C:\Program Files\Git\cmd\git.exe' config user.name 'David Belius'
    & 'C:\Program Files\Git\cmd\git.exe' config user.email 'david.belius@cantab.net'
    & 'C:\Program Files\Git\cmd\git.exe' commit --allow-empty -m 'Synthetic source archive HEAD'
    if ($LASTEXITCODE -ne 0) { throw "synthetic git commit failed: $LASTEXITCODE" }

    $savedPreference = $ErrorActionPreference
    $ErrorActionPreference = 'Continue'
    & (Join-Path $nodeRoot 'npm.cmd') ci
    $npmExit = $LASTEXITCODE
    $ErrorActionPreference = $savedPreference
    if ($npmExit -ne 0) { throw "npm ci failed: $npmExit" }

    $ErrorActionPreference = 'Continue'
    & (Join-Path $nodeRoot 'node.exe') (Join-Path $source 'node_modules\gulp\bin\gulp.js') vscode-win32-x64
    $gulpExit = $LASTEXITCODE
    $ErrorActionPreference = $savedPreference
    if ($gulpExit -ne 0) { throw "Windows packaging failed: $gulpExit" }
} finally {
    $ErrorActionPreference = 'Stop'
    Pop-Location
}

if (-not (Test-Path (Join-Path $officialRoot 'Code.exe'))) {
    New-Item -ItemType Directory -Force (Split-Path $officialArchive) | Out-Null
    if (-not (Test-Path $officialArchive)) {
        Invoke-WebRequest -UseBasicParsing -Uri 'https://update.code.visualstudio.com/commit:08d4889f9ec4a1685d257b9b95de036c8e1ce1e5/win32-x64-archive/stable' -OutFile $officialArchive
    }
    Remove-Item $officialRoot -Recurse -Force -ErrorAction SilentlyContinue
    Expand-Archive -Path $officialArchive -DestinationPath $officialRoot
}

$app = Join-Path $output 'resources\app'
$officialProductFile = Get-ChildItem $officialRoot -Filter product.json -Recurse |
    Where-Object { $_.FullName -match '[\\/]resources[\\/]app[\\/]product\.json$' } |
    Select-Object -First 1
if (-not $officialProductFile) { throw "Official product.json was not found below $officialRoot" }
$officialApp = Split-Path $officialProductFile.FullName
$product = Get-Content (Join-Path $officialApp 'product.json') -Raw | ConvertFrom-Json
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

@{
    integrationCommit = $IntegrationCommit
    builtAt = (Get-Date).ToString('o')
} | ConvertTo-Json | Set-Content -Encoding ascii (Join-Path $root 'stable-remote-layout-rewrite-build.json')
Write-Host "BUILD READY: $output ($IntegrationCommit)"
# Robocopy returns 0..7 for success; do not leak its last native exit code to
# the PowerShell caller after every stage has already been validated.
$global:LASTEXITCODE = 0
