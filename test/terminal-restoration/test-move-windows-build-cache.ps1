param([string]$Mover = (Join-Path $PSScriptRoot 'move-windows-build-cache.ps1'))
$ErrorActionPreference = 'Stop'
$name = 'vscode-move-fixture-' + [Guid]::NewGuid().ToString('N')
$root = Join-Path $env:LOCALAPPDATA $name
$source = Join-Path $root 'src'
New-Item -ItemType Directory -Force (Join-Path $source 'build'),(Join-Path $source 'remote'),
    (Join-Path $source 'node_modules/gulp/bin'),(Join-Path $root 'VSCode-win32-x64') | Out-Null
foreach ($file in @('.nvmrc','.npmrc','package.json','package-lock.json','build/package.json',
    'build/package-lock.json','remote/package.json','remote/package-lock.json','node_modules/gulp/bin/gulp.js')) {
    [IO.File]::WriteAllText((Join-Path $source $file), 'preserved fixture')
}
$commit = 'a' * 40
@{sourceCommit=$commit} | ConvertTo-Json | Set-Content -Encoding ascii (Join-Path $root 'build-ready.json')
$kept = Join-Path $root 'VSCode-win32-x64/Code - OSS.exe'
[IO.File]::WriteAllText($kept, 'old executable stays')
$argsMap = @{SourceRootName=$name;DestinationRootName=($name+'-new');ExpectedCommit=$commit}
function Reject([hashtable]$Parameters, [string]$Message) {
    $failed=$false
    try { & $Mover @Parameters | Out-Null } catch {
        if ($_.Exception.Message -notlike "*$Message*") { throw }; $failed=$true
    }
    if (!$failed) { throw "Expected refusal: $Message" }
}
$bad=$argsMap.Clone(); $bad.ExpectedCommit='b'*40
Reject $bad 'commit mismatch'
$bad=$argsMap.Clone(); $bad.DestinationRootName=$name
Reject $bad 'different build roots'
$taken=$name+'-taken'; New-Item -ItemType Directory (Join-Path $env:LOCALAPPDATA $taken) | Out-Null
$bad=$argsMap.Clone(); $bad.DestinationRootName=$taken
Reject $bad 'already exists'
if (!(Test-Path -LiteralPath $source)) { throw 'Rejected move changed source.' }
$result = & $Mover @argsMap | ConvertFrom-Json
if ((Test-Path -LiteralPath $source) -or !(Test-Path -LiteralPath $result.destination) -or
    $result.baseline -ne $commit -or @($result.inputSha256.PSObject.Properties).Count -ne 8 -or
    [IO.File]::ReadAllText($kept) -ne 'old executable stays') { throw 'Move or preservation invariant failed.' }
Write-Output "PASS: wrong commit/same root/existing destination refuse before mutation; eight inputs preserved; exact source moved; old package retained. Fixture:$root"
