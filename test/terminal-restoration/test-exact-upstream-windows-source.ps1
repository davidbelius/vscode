[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)][string]$Manifest,
    [Parameter(Mandatory=$true)][ValidatePattern('^[a-zA-Z0-9_-]+$')][string]$RunName
)
$ErrorActionPreference = 'Stop'
$spec = Get-Content -LiteralPath $Manifest -Raw | ConvertFrom-Json
if ($spec.rootName -notmatch '^vscode-[a-z0-9-]+$' -or $spec.commit -notmatch '^[a-f0-9]{40}$') {
    throw 'Require a scoped build root and full upstream commit.'
}
$root = Join-Path $env:LOCALAPPDATA $spec.rootName
$source = Join-Path $root 'src'
$task = Get-ScheduledTask -TaskName $spec.buildTask
$info = Get-ScheduledTaskInfo -TaskName $spec.buildTask
if ($task.State -eq 'Running' -or $info.LastTaskResult -ne 0) { throw 'The exact source build has not completed successfully.' }
$ready = Get-Content -LiteralPath (Join-Path $root 'build-ready.json') -Raw | ConvertFrom-Json
if ($ready.sourceCommit -ne $spec.commit -or ([DateTimeOffset]$ready.builtAt).UtcDateTime -lt $info.LastRunTime.ToUniversalTime()) {
    throw 'Build receipt does not match the completed source task.'
}
foreach ($entry in $spec.fileSha256.PSObject.Properties) {
    if ($entry.Name -notmatch '^[a-zA-Z0-9_./-]+$' -or ($entry.Name.Split('/') -contains '..') -or $entry.Name.StartsWith('/')) {
        throw 'Invalid pinned source path.'
    }
    if ((Get-FileHash -LiteralPath (Join-Path $source $entry.Name) -Algorithm SHA256).Hash.ToLower() -ne $entry.Value) {
        throw "Source input differs from exact upstream head: $($entry.Name)"
    }
}
if ($spec.testModule -notmatch '^src/vs/[a-zA-Z0-9_/-]+/test/[a-zA-Z0-9_/-]+\.test\.ts$' -or $spec.testModule.Contains('..')) {
    throw 'Require an explicit source test module.'
}
$nodeVersion = (Get-Content -LiteralPath (Join-Path $source '.nvmrc') -Raw).Trim()
if ($nodeVersion -notmatch '^\d+\.\d+\.\d+$') { throw 'Invalid source Node version.' }
$nodeRoot = Join-Path $env:LOCALAPPDATA ('vscode-terminal-restoration-insiders-test\tools\node-v'+$nodeVersion+'-win-x64')
$node = Join-Path $nodeRoot 'node.exe'
if (!(Test-Path -LiteralPath $node -PathType Leaf)) { throw 'Pinned Node is missing.' }
$evidence = Join-Path $root ('source-regressions\'+$RunName)
if (Test-Path -LiteralPath $evidence) { throw 'Evidence already exists; inspect it rather than rerunning.' }
New-Item -ItemType Directory -Path $evidence | Out-Null
$env:Path = "$nodeRoot;C:\Windows\System32;C:\Windows;C:\Program Files\Git\cmd;$env:Path"
$env:NODE_OPTIONS = '--max-old-space-size=2048'
$env:VSCODE_QUALITY = 'insider'
$env:BUILD_SOURCEVERSION = $spec.commit
Remove-Item Env:ELECTRON_RUN_AS_NODE -ErrorAction SilentlyContinue
Push-Location $source
try {
    Write-Output 'Transpiling the exact upstream source for its existing Electron regression...'
    $ErrorActionPreference = 'Continue'
    try {
        & $node (Join-Path $nodeRoot 'node_modules\npm\bin\npm-cli.js') run transpile-client *> (Join-Path $evidence 'transpile.log')
        $transpileExit = $LASTEXITCODE
    } finally { $ErrorActionPreference = 'Stop' }
    if ($transpileExit -ne 0) { throw "Transpilation failed: $transpileExit" }
    # Use the repository's own Windows Electron preparation and test command.
    Write-Output 'Running the unchanged upstream Electron regression (including leak checks)...'
    $ErrorActionPreference = 'Continue'
    try {
        & (Join-Path $source 'scripts\test.bat') --run $spec.testModule *> (Join-Path $evidence 'electron.log')
        $testExit = $LASTEXITCODE
    } finally { $ErrorActionPreference = 'Stop' }
    if ($testExit -ne 0) { throw "Upstream regression failed: $testExit" }
    foreach ($entry in $spec.fileSha256.PSObject.Properties) {
        if ((Get-FileHash -LiteralPath (Join-Path $source $entry.Name) -Algorithm SHA256).Hash.ToLower() -ne $entry.Value) {
            throw "Pinned source changed during validation: $($entry.Name)"
        }
    }
    @{commit=$spec.commit; testModule=$spec.testModule; sourceHashes=$spec.fileSha256;
      completed=(Get-Date).ToUniversalTime().ToString('o'); status='passed'; guiAcceptance=$false} |
        ConvertTo-Json -Depth 10 | Set-Content -LiteralPath (Join-Path $evidence 'result.json') -Encoding ascii
    Write-Output "Upstream source regression passed; evidence: $evidence"
} finally { Pop-Location }
exit 0
