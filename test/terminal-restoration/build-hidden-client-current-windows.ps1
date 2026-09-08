[CmdletBinding()]
param(
    [string]$SourceCommit = 'ade8b90918bbe1738b94fbb60e84509208da567b',
    [string]$RootName = 'vscode-hidden-client-current',
    [string]$ArchiveName = 'vscode-hidden-client-current.tar.gz',
    [ValidateSet('insider', 'stable')][string]$Quality = 'insider',
    [switch]$Resume,
    [switch]$PackageOnly,
    [switch]$RebuildCoreOnly
)
$ErrorActionPreference = 'Stop'
$toolsRoot = Join-Path $env:LOCALAPPDATA 'vscode-terminal-restoration-insiders-test\tools'
$root = Join-Path $env:LOCALAPPDATA $RootName
$source = Join-Path $root 'src'
if ($PackageOnly -and $RebuildCoreOnly) { throw 'Choose PackageOnly or RebuildCoreOnly, not both.' }
if ($RebuildCoreOnly -and -not $Resume) { throw 'RebuildCoreOnly requires staged, dependency-identical source and compiled extensions (-Resume).' }
if ((Test-Path $source) -and -not $Resume) { throw "Refusing to overwrite existing source: $source" }
if ($Resume -and -not (Test-Path (Join-Path $source 'node_modules\gulp\bin\gulp.js'))) {
    throw 'Resume requires an existing source and completed dependency installation.'
}
New-Item -ItemType Directory -Force $source | Out-Null
Start-Transcript -Path (Join-Path $root 'build.log') -Append
try {
    if (-not $Resume) {
        # Git archives retain this Unix symlink fixture. Windows tar cannot
        # materialize it, and it is irrelevant to the desktop product build.
        tar.exe -xf (Join-Path $env:USERPROFILE "Downloads\\$ArchiveName") -C $source `
            --exclude='extensions/terminal-suggest/src/test/fixtures/symlink-test/symlink-executable.sh'
        if ($LASTEXITCODE) { throw 'Archive extraction failed' }
    }
    $nodeVersion = (Get-Content (Join-Path $source '.nvmrc') -Raw).Trim()
    $nodeRoot = Join-Path $toolsRoot "node-v$nodeVersion-win-x64"
    $signToolDir = 'C:\Program Files (x86)\Windows Kits\10\bin\10.0.26100.0\x64'
    if (-not (Test-Path (Join-Path $signToolDir 'signtool.exe'))) { throw 'Windows SDK signtool.exe is missing.' }
    $python = Get-ChildItem $toolsRoot -Directory -Filter 'python-*-embed-amd64' | Select-Object -First 1
    $env:Path = "$nodeRoot;$signToolDir;C:\Windows\System32;C:\Windows;C:\Program Files\Git\cmd;$env:Path"
    $env:PYTHON = Join-Path $python.FullName 'python.exe'
    $env:npm_config_python = $env:PYTHON
    $env:VSCODE_QUALITY = $Quality
    if ($Quality -eq 'insider') { $env:VSCODE_PUBLISH_COUNTER = '1' }
    else { Remove-Item Env:VSCODE_PUBLISH_COUNTER -ErrorAction SilentlyContinue }
    $env:BUILD_SOURCEVERSION = $SourceCommit
    $env:NODE_OPTIONS = '--max-old-space-size=4096'
    Push-Location $source
    try {
        git init
        # npm postinstall needs repository-local config; package identity is
        # the verified canonical archive commit, not a synthetic local commit.
        $ErrorActionPreference = 'Continue'
        if (-not $Resume) {
            # npm's default parallel lifecycle phase intermittently races on
            # this VM (one installer removes another package's script before
            # it starts). Foreground scripts serialize that phase and make a
            # failed dependency installation diagnosable rather than partial.
            & (Join-Path $nodeRoot 'npm.cmd') ci --foreground-scripts
            if ($LASTEXITCODE) { throw "npm ci failed: $LASTEXITCODE" }
        }
        if ($RebuildCoreOnly) {
            # Call only after validating unchanged manifests, build tooling and
            # extension sources against the previously built source commit.
            & (Join-Path $nodeRoot 'node.exe') 'node_modules\gulp\bin\gulp.js' copy-codicons compile-api-proposal-names compile-extension-point-names
            if ($LASTEXITCODE) { throw "Core generated-resource preparation failed: $LASTEXITCODE" }
            & (Join-Path $nodeRoot 'node.exe') 'build\next\index.ts' bundle --nls --target desktop --out out-vscode
            if ($LASTEXITCODE) { throw "Core bundle failed: $LASTEXITCODE" }
        }
        $buildTask = if ($PackageOnly -or $RebuildCoreOnly) { 'vscode-win32-x64-ci' } else { 'vscode-win32-x64' }
        & (Join-Path $nodeRoot 'node.exe') 'node_modules\gulp\bin\gulp.js' $buildTask
        if ($LASTEXITCODE) { throw "Packaging failed: $LASTEXITCODE" }
    } finally { Pop-Location; $ErrorActionPreference = 'Stop' }
    @{sourceCommit=$SourceCommit;builtAt=(Get-Date).ToString('o')} |
        ConvertTo-Json | Set-Content -Encoding ascii (Join-Path $root 'build-ready.json')
} finally { Stop-Transcript }
