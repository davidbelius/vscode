[CmdletBinding()]
param([string]$Configurer = (Join-Path $PSScriptRoot 'configure-stable-windows-remote-package.ps1'))
$ErrorActionPreference = 'Stop'
$name = 'vscode-package-fixture-' + [Guid]::NewGuid().ToString('N')
$root = Join-Path $env:LOCALAPPDATA $name
New-Item -ItemType Directory $root | Out-Null
$app = Join-Path $root 'VSCode-win32-x64/resources/app'
$official = Join-Path $root 'official'
New-Item -ItemType Directory -Force (Join-Path $app 'out/vs/workbench'), (Join-Path $official 'node_modules/vsda') | Out-Null
$commit = 'a' * 40
@{sourceCommit=$commit} | ConvertTo-Json | Set-Content -Encoding ascii (Join-Path $root 'build-ready.json')
@{commit=$commit} | ConvertTo-Json | Set-Content -Encoding ascii (Join-Path $app 'product.json')
@{version='1.135.0';main='./out/main.js'} | ConvertTo-Json | Set-Content -Encoding ascii (Join-Path $app 'package.json')
foreach ($path in @((Join-Path $root 'VSCode-win32-x64/Code - OSS.exe'),
    (Join-Path $app 'out/main.js'), (Join-Path $app 'out/vs/workbench/workbench.desktop.main.js'),
    (Join-Path $official 'node_modules/vsda/fixture.txt'))) {
    Set-Content -Encoding ascii $path 'unchanged fixture payload'
}
@{commit='08d4889f9ec4a1685d257b9b95de036c8e1ce1e5';quality='stable';win32VersionedUpdate=$true;checksums=@{fixture='old'}} |
    ConvertTo-Json | Set-Content -Encoding ascii (Join-Path $official 'product.json')
$template = Join-Path $official 'product.json'
$hash = (Get-FileHash $template -Algorithm SHA256).Hash.ToLower()
$argsMap = @{RootName=$name;ExpectedCommit=$commit;OfficialProductJson=$template;OfficialProductSha256=$hash}
$insiderName = $name + '-insider'
$insiderRoot = Join-Path $env:LOCALAPPDATA $insiderName
Copy-Item -LiteralPath $root -Destination $insiderRoot -Recurse
$insiderApp = Join-Path $insiderRoot 'VSCode-win32-x64/resources/app'
@{version='1.138.0';main='./out/main.js'} | ConvertTo-Json | Set-Content -Encoding ascii (Join-Path $insiderApp 'package.json')
$prName = $name + '-pr'
$prRoot = Join-Path $env:LOCALAPPDATA $prName
Copy-Item -LiteralPath $root -Destination $prRoot -Recurse
$prApp = Join-Path $prRoot 'VSCode-win32-x64/resources/app'
@{version='1.137.0';main='./out/main.js'} | ConvertTo-Json | Set-Content -Encoding ascii (Join-Path $prApp 'package.json')
$originalHash = (Get-FileHash (Join-Path $app 'product.json') -Algorithm SHA256).Hash
function Expect-Rejection([hashtable]$Parameters, [string]$Message) {
    $rejected = $false
    try { & $Configurer @Parameters | Out-Null } catch {
        if ($_.Exception.Message -notlike ('*' + $Message + '*')) { throw }
        $rejected = $true
    }
    if (!$rejected) { throw "Expected rejection: $Message" }
}
$bad = $argsMap.Clone(); $bad.ExpectedCommit = 'b' * 40
Expect-Rejection $bad 'build receipt'
$bad = $argsMap.Clone(); $bad.OfficialProductSha256 = '0' * 64
Expect-Rejection $bad 'checksum mismatch'
if ((Get-FileHash (Join-Path $app 'product.json') -Algorithm SHA256).Hash -ne $originalHash -or
    (Test-Path (Join-Path $root 'packaged-product-original.json'))) { throw 'Rejected inputs changed metadata.' }
& $Configurer @argsMap | Out-Null
$result = Get-Content (Join-Path $root 'package-qualified.json') -Raw | ConvertFrom-Json
$actual = Get-Content (Join-Path $app 'product.json') -Raw | ConvertFrom-Json
if ($result.commit -ne $commit -or $actual.win32VersionedUpdate -or $actual.PSObject.Properties['checksums']) {
    throw 'Configured metadata does not retain identity/disable unsupported checks.'
}
if ((Get-FileHash (Join-Path $root 'packaged-product-original.json') -Algorithm SHA256).Hash -ne $originalHash) {
    throw 'Original metadata backup mismatch.'
}
if ([IO.File]::ReadAllBytes((Join-Path $app 'product.json'))[0] -ne 123) { throw 'Product JSON has a BOM.' }
Expect-Rejection $argsMap 'already configured'
$insiderArgs = $argsMap.Clone(); $insiderArgs.RootName = $insiderName
Expect-Rejection $insiderArgs 'release-line candidate'
$insiderArgs.Quality = 'insider'
& $Configurer @insiderArgs | Out-Null
$insiderActual = Get-Content (Join-Path $insiderApp 'product.json') -Raw | ConvertFrom-Json
$insiderReceipt = Get-Content (Join-Path $insiderRoot 'package-qualified.json') -Raw | ConvertFrom-Json
if ($insiderActual.quality -ne 'insider' -or $insiderActual.version -ne '1.138.0' -or
    $insiderActual.commit -ne $commit -or $insiderActual.serverDataFolderName -ne '.vscode-server-oss' -or
    $insiderActual.serverApplicationName -ne 'code-server-insiders' -or $insiderActual.win32VersionedUpdate -or
    $insiderReceipt.quality -ne 'insider') { throw 'Insiders identity/bootstrap configuration mismatch.' }
$prArgs = $argsMap.Clone(); $prArgs.RootName = $prName; $prArgs.Quality = 'insider'
Expect-Rejection $prArgs 'release-line candidate'
$prArgs.ExpectedVersion = '1.136.0'
Expect-Rejection $prArgs 'release-line candidate'
if (Test-Path (Join-Path $prRoot 'packaged-product-original.json')) { throw 'Wrong PR version changed metadata.' }
$prArgs.ExpectedVersion = '1.137.0'
& $Configurer @prArgs | Out-Null
$prActual = Get-Content (Join-Path $prApp 'product.json') -Raw | ConvertFrom-Json
$prReceipt = Get-Content (Join-Path $prRoot 'package-qualified.json') -Raw | ConvertFrom-Json
if ($prActual.version -ne '1.137.0' -or $prActual.quality -ne 'insider' -or
    $prActual.commit -ne $commit -or $prReceipt.version -ne '1.137.0') { throw 'Explicit upstream PR version mismatch.' }
Write-Output "PASS: mismatched build/template/release refusal, unchanged payloads, original backup, BOM-free configuration, repeated-call refusal, explicit Insiders server identity and pinned upstream PR version. Evidence: $root"
exit 0
