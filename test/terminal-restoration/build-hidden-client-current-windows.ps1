[CmdletBinding()]
param([string]$SourceCommit = 'ade8b90918bbe1738b94fbb60e84509208da567b', [switch]$Resume)
$ErrorActionPreference = 'Stop'
$toolsRoot = Join-Path $env:LOCALAPPDATA 'vscode-terminal-restoration-insiders-test\tools'
$root = Join-Path $env:LOCALAPPDATA 'vscode-hidden-client-current'
$source = Join-Path $root 'src'
if ((Test-Path $source) -and -not $Resume) { throw "Refusing to overwrite existing source: $source" }
if ($Resume -and -not (Test-Path (Join-Path $source 'node_modules\gulp\bin\gulp.js'))) {
    throw 'Resume requires an existing source and completed dependency installation.'
}
New-Item -ItemType Directory -Force $source | Out-Null
Start-Transcript -Path (Join-Path $root 'build.log') -Append
try {
    if (-not $Resume) {
        tar.exe -xf (Join-Path $env:USERPROFILE 'Downloads\vscode-hidden-client-current.tar.gz') -C $source
        if ($LASTEXITCODE) { throw 'Archive extraction failed' }
    }
    $nodeVersion = (Get-Content (Join-Path $source '.nvmrc') -Raw).Trim()
    $nodeRoot = Join-Path $toolsRoot "node-v$nodeVersion-win-x64"
    $python = Get-ChildItem $toolsRoot -Directory -Filter 'python-*-embed-amd64' | Select-Object -First 1
    $env:Path = "$nodeRoot;C:\Windows\System32;C:\Windows;C:\Program Files\Git\cmd;$env:Path"
    $env:PYTHON = Join-Path $python.FullName 'python.exe'
    $env:npm_config_python = $env:PYTHON
    $env:VSCODE_QUALITY = 'insider'
    $env:VSCODE_PUBLISH_COUNTER = '1'
    $env:BUILD_SOURCEVERSION = $SourceCommit
    $env:NODE_OPTIONS = '--max-old-space-size=4096'
    Push-Location $source
    try {
        git init
        # npm postinstall needs repository-local config; package identity is
        # the verified canonical archive commit, not a synthetic local commit.
        $ErrorActionPreference = 'Continue'
        if (-not $Resume) {
            & (Join-Path $nodeRoot 'npm.cmd') ci
            if ($LASTEXITCODE) { throw "npm ci failed: $LASTEXITCODE" }
        }
        & (Join-Path $nodeRoot 'node.exe') 'node_modules\gulp\bin\gulp.js' vscode-win32-x64
        if ($LASTEXITCODE) { throw "Packaging failed: $LASTEXITCODE" }
    } finally { Pop-Location; $ErrorActionPreference = 'Stop' }
    @{sourceCommit=$SourceCommit;builtAt=(Get-Date).ToString('o')} |
        ConvertTo-Json | Set-Content -Encoding ascii (Join-Path $root 'build-ready.json')
} finally { Stop-Transcript }
