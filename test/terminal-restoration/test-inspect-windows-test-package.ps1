param([string]$Inspector = (Join-Path $PSScriptRoot 'inspect-windows-test-package.ps1'))
$ErrorActionPreference = 'Stop'
$name = 'vscode-inspection-fixture-' + [Guid]::NewGuid().ToString('N')
$root = Join-Path $env:LOCALAPPDATA $name
$app = Join-Path $root 'VSCode-win32-x64/resources/app'
New-Item -ItemType Directory -Force (Join-Path $app 'out/vs/workbench') | Out-Null
$commit = 'a' * 40
@{sourceCommit=$commit} | ConvertTo-Json | Set-Content -Encoding ascii (Join-Path $root 'build-ready.json')
@{commit=$commit;nameShort='Deliberately not the executable name'} | ConvertTo-Json | Set-Content -Encoding ascii (Join-Path $app 'product.json')
$manifest = Join-Path $app 'package.json'
@{version='1.138.0';main='./out/main.js'} | ConvertTo-Json | Set-Content -Encoding ascii $manifest
$exe = [IO.Path]::GetFullPath((Join-Path $root 'VSCode-win32-x64/Code - OSS.exe'))
foreach ($file in @($exe,(Join-Path $app 'out/main.js'),(Join-Path $app 'out/vs/workbench/workbench.desktop.main.js'))) {
    [IO.File]::WriteAllText($file, 'fixture payload')
}
$arguments = @{RootName=$name;ExpectedCommit=$commit;ExpectedVersion='1.138.0';ExecutableName='Code - OSS.exe'}
$before = (Get-FileHash $manifest).Hash
$result = & $Inspector @arguments | ConvertFrom-Json
if ($result.payloads.Count -ne 5 -or $result.executable -ne 'Code - OSS.exe' -or
    $result.buildReady.value.sourceCommit -ne $commit -or !$result.buildReady.raw -or
    ($result.payloads | Where-Object path -eq $exe).sha256 -ne (Get-FileHash $exe).Hash.ToLower()) {
    throw 'Exact executable/receipts/hashes were not collected.'
}
if ((Get-FileHash $manifest).Hash -ne $before) { throw 'Inspection mutated package.' }
function Reject([hashtable]$Parameters, [string]$Message) {
    $failed = $false
    try { & $Inspector @Parameters | Out-Null } catch {
        if ($_.Exception.Message -notlike "*$Message*") { throw }
        $failed = $true
    }
    if (!$failed) { throw "Expected refusal: $Message" }
}
$bad = $arguments.Clone(); $bad.ExpectedCommit = 'b' * 40
Reject $bad 'commit mismatch'
$bad = $arguments.Clone(); $bad.ExpectedVersion = '1.135.0'
Reject $bad 'version mismatch'
$bad = $arguments.Clone(); $bad.ExecutableName = 'Code.exe'
Reject $bad 'Missing package payload'
@{version='1.138.0';main='../../outside.js'} | ConvertTo-Json | Set-Content -Encoding ascii $manifest
Reject $arguments 'escapes app directory'
Write-Output "PASS: exact spaced executable, original receipts, payload hashes, read-only inspection, wrong commit/version, missing executable and escaped main refusal. Fixture: $root"
