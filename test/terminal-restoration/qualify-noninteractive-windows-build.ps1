# Copyright (c) Microsoft Corporation. All rights reserved.
# Licensed under the MIT License. See License.txt in the project root.
[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)][string]$Receipt,
    [ValidatePattern('^vscode-[a-z0-9-]+$')][string]$CacheRootName = 'vscode-contributed-profile-focus-upstream',
    [ValidateRange(1,300)][int]$HoldSeconds = 180
)
$ErrorActionPreference = 'Stop'
$receiptPath = [IO.Path]::GetFullPath($Receipt)
$downloads = [IO.Path]::GetFullPath((Join-Path $env:USERPROFILE 'Downloads')) + '\'
if (!$receiptPath.StartsWith($downloads, [StringComparison]::OrdinalIgnoreCase) -or
    (Test-Path $receiptPath) -or (Test-Path ($receiptPath + '.complete.json'))) {
    throw 'Choose a fresh receipt below this test account Downloads directory.'
}
$process = Get-Process -Id $PID
if ($process.SessionId -ne 0) { throw 'Build qualification unexpectedly runs in an interactive session.' }
$source = Join-Path (Join-Path $env:LOCALAPPDATA $CacheRootName) 'src'
if (!(Test-Path (Join-Path $source 'node_modules/gulp/bin/gulp.js'))) { throw 'Cached build dependencies are inaccessible.' }
$version = (Get-Content (Join-Path $source '.nvmrc') -Raw).Trim()
$nodeRoot = Join-Path $env:LOCALAPPDATA ('vscode-terminal-restoration-insiders-test/tools/node-v' + $version + '-win-x64')
$env:Path = "$nodeRoot;$env:WINDIR\System32;$env:WINDIR;$env:Path"
$fixture = Join-Path ([IO.Path]::GetTempPath()) ('vscode-noninteractive-build-' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $fixture | Out-Null
try {
    [IO.File]::WriteAllText((Join-Path $fixture 'package.json'), '{"name":"vscode-build-desktop-isolation-probe","version":"1.0.0","private":true}')
    [IO.File]::WriteAllText((Join-Path $fixture 'network.mjs'), @'
const response = await fetch('https://nodejs.org/dist/index.json', {
    method: 'HEAD', signal: AbortSignal.timeout(15000)
});
if (!response.ok) throw new Error(`Public download probe returned ${response.status}`);
console.log(response.status);
'@)
    Push-Location $fixture
    try {
        # Use the same console-title-changing native program that owned the
        # foreground during the failed GUI smoke. Do not suppress its console.
        & (Join-Path $nodeRoot 'npm.cmd') ls --all --parseable --omit=dev
        if ($LASTEXITCODE -ne 0) { throw 'Private npm ls fixture failed.' }
        $childSession = & "$env:WINDIR\System32\WindowsPowerShell\v1.0\powershell.exe" -NoProfile -Command '(Get-Process -Id $PID).SessionId'
        if ($LASTEXITCODE -ne 0 -or [int]$childSession -ne 0) { throw 'Native child escaped the non-interactive session.' }
        $network = & (Join-Path $nodeRoot 'node.exe') (Join-Path $fixture 'network.mjs')
        if ($LASTEXITCODE -ne 0 -or $network -ne '200') { throw 'Public HTTPS download is unavailable under this task logon.' }
    } finally { Pop-Location }
    $facts = @{ pid=$PID; sessionId=$process.SessionId; childSessionId=[int]$childSession;
        identity=[Security.Principal.WindowsIdentity]::GetCurrent().Name;
        localAppData=$env:LOCALAPPDATA; nodeVersion=$version; publicHttpsStatus=$network;
        cacheLockSha256=(Get-FileHash (Join-Path $source 'package-lock.json') -Algorithm SHA256).Hash.ToLower();
        observed=(Get-Date).ToUniversalTime().ToString('o'); status='probe-ready'; acceptancePassed=$false }
    $facts | ConvertTo-Json | Set-Content -LiteralPath $receiptPath -Encoding ascii
    # The asynchronous task stays live while the real GUI smoke uses its
    # separate interactive session. This does not block the monitoring agent.
    Start-Sleep -Seconds $HoldSeconds
    $facts.status='passed'
    $facts.completed=(Get-Date).ToUniversalTime().ToString('o')
    $facts | ConvertTo-Json | Set-Content -LiteralPath ($receiptPath + '.complete.json') -Encoding ascii
} finally {
    Remove-Item -LiteralPath $fixture -Recurse -Force
}
exit 0
