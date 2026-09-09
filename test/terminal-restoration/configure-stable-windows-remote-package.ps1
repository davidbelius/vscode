[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)][ValidatePattern('^vscode-[a-z0-9-]+$')][string]$RootName,
    [Parameter(Mandatory=$true)][ValidatePattern('^[a-f0-9]{40}$')][string]$ExpectedCommit,
    [Parameter(Mandatory=$true)][string]$OfficialProductJson,
    [Parameter(Mandatory=$true)][ValidatePattern('^[a-f0-9]{64}$')][string]$OfficialProductSha256,
    [ValidateSet('stable', 'insider')][string]$Quality = 'stable',
    [ValidatePattern('^1\.[0-9]+\.[0-9]+$')][string]$ExpectedVersion
)
$ErrorActionPreference = 'Stop'
$root = Join-Path $env:LOCALAPPDATA $RootName
$package = Join-Path $root 'VSCode-win32-x64'
$app = Join-Path $package 'resources/app'
$executable = Join-Path $package 'Code - OSS.exe'
$productPath = Join-Path $app 'product.json'
$backup = Join-Path $root 'packaged-product-original.json'
if (Test-Path $backup) { throw 'Product already configured; inspect its receipt instead of configuring twice.' }
if ((Get-Content (Join-Path $root 'build-ready.json') -Raw | ConvertFrom-Json).sourceCommit -ne $ExpectedCommit) {
    throw 'Completed build receipt does not match the expected source commit.'
}
$product = Get-Content $productPath -Raw | ConvertFrom-Json
$packageJson = Get-Content (Join-Path $app 'package.json') -Raw | ConvertFrom-Json
if (!$ExpectedVersion) { $ExpectedVersion = if ($Quality -eq 'insider') { '1.138.0' } else { '1.135.0' } }
if ($product.commit -ne $ExpectedCommit -or $packageJson.version -ne $ExpectedVersion) {
    throw 'Actual package identity is not the expected maintained release-line candidate.'
}
if (Get-CimInstance Win32_Process -Filter "Name='Code - OSS.exe'" |
    Where-Object { $_.ExecutablePath -and [IO.Path]::GetFullPath($_.ExecutablePath) -eq [IO.Path]::GetFullPath($executable) }) {
    throw 'The selected test package is running.'
}
if ((Get-FileHash $OfficialProductJson -Algorithm SHA256).Hash.ToLower() -ne $OfficialProductSha256) {
    throw 'Official compatibility template checksum mismatch.'
}
$compat = Get-Content $OfficialProductJson -Raw | ConvertFrom-Json
if ($compat.commit -ne '08d4889f9ec4a1685d257b9b95de036c8e1ce1e5' -or $compat.quality -ne 'stable') {
    throw 'Official compatibility template is not the maintained Stable base.'
}
$main = [IO.Path]::GetFullPath((Join-Path $app $packageJson.main))
if (!$main.StartsWith([IO.Path]::GetFullPath($app) + '\', [StringComparison]::OrdinalIgnoreCase)) {
    throw 'Package entry point is outside the application.'
}
$payloads = @{}
foreach ($path in @($executable, (Join-Path $app 'package.json'), $main,
    (Join-Path $app 'out/vs/workbench/workbench.desktop.main.js'))) {
    $payloads[$path] = (Get-FileHash $path -Algorithm SHA256).Hash.ToLower()
}
$sourceVsda = Join-Path (Split-Path $OfficialProductJson) 'node_modules/vsda'
$targetVsda = Join-Path $app 'node_modules/vsda'
if (!(Test-Path $sourceVsda -PathType Container)) { throw 'Official compatibility module is missing.' }
Copy-Item $productPath $backup
$compat.commit = $ExpectedCommit
$compat | Add-Member -NotePropertyName version -NotePropertyValue $ExpectedVersion -Force
$compat.quality = $Quality
if ($Quality -eq 'insider') {
    $compat | Add-Member -NotePropertyName serverDataFolderName -NotePropertyValue '.vscode-server-oss' -Force
    $compat | Add-Member -NotePropertyName serverApplicationName -NotePropertyValue 'code-server-insiders' -Force
}
$compat | Add-Member -NotePropertyName win32VersionedUpdate -NotePropertyValue $false -Force
$compat.PSObject.Properties.Remove('checksums')
$compat.PSObject.Properties.Remove('checksumFailMoreInfoUrl')
[IO.File]::WriteAllText($productPath, ($compat | ConvertTo-Json -Depth 100), (New-Object Text.UTF8Encoding($false)))
& "$env:WINDIR\System32\robocopy.exe" $sourceVsda $targetVsda /E /NFL /NDL /NP /R:1 /W:1
if ($LASTEXITCODE -ge 8) { throw "Compatibility-module copy failed: $LASTEXITCODE; original metadata is in $backup" }
$global:LASTEXITCODE = 0
foreach ($entry in $payloads.GetEnumerator()) {
    if ((Get-FileHash $entry.Key -Algorithm SHA256).Hash.ToLower() -ne $entry.Value) {
        throw "Production payload changed during metadata configuration: $($entry.Key)"
    }
}
$verified = Get-Content $productPath -Raw | ConvertFrom-Json
if ($verified.commit -ne $ExpectedCommit -or $verified.win32VersionedUpdate) { throw 'Configured product mismatch.' }
$receipt = @{commit=$ExpectedCommit; version=$packageJson.version; main=$packageJson.main; quality=$Quality;
    payloadSha256=$payloads; productSha256=(Get-FileHash $productPath -Algorithm SHA256).Hash.ToLower();
    originalProduct=$backup; officialProductSha256=$OfficialProductSha256;
    configured=(Get-Date).ToUniversalTime().ToString('o')}
$receipt | ConvertTo-Json -Depth 10 | Set-Content -Encoding ascii (Join-Path $root 'package-qualified.json')
$receipt | ConvertTo-Json -Depth 10
