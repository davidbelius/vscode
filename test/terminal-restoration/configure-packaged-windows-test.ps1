[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)][string]$App,
    [Parameter(Mandatory=$true)][ValidatePattern('^[0-9a-f]{40}$')][string]$ExpectedCommit
)
$ErrorActionPreference = 'Stop'
$appPath = [IO.Path]::GetFullPath($App)
if ([IO.Path]::GetFileName($appPath) -ne 'Code - OSS.exe' -or
    !(Test-Path -LiteralPath $appPath -PathType Leaf)) {
    throw 'Select an explicit existing Code - OSS.exe test package, not an official installation.'
}
$productPath = Join-Path (Split-Path $appPath) 'resources\app\product.json'
$product = Get-Content -LiteralPath $productPath -Raw | ConvertFrom-Json
if ($product.commit -ne $ExpectedCommit) { throw 'Product commit differs from the pinned test candidate.' }
if (Get-CimInstance Win32_Process -Filter "Name='Code - OSS.exe'" |
    Where-Object { $_.ExecutablePath -and [IO.Path]::GetFullPath($_.ExecutablePath) -eq $appPath }) {
    throw 'The selected test package is running; stop its scoped test window first.'
}
if (!$product.win32VersionedUpdate) {
    Write-Output 'Test package already disables the unsupported versioned updater.'
    return
}
# Official Electron implements appUpdate; stock source-build Electron does
# not. Copying this branding flag otherwise makes Win32UpdateService throw,
# even when automatic updates are disabled in the test profile.
$backup = $productPath + '.previous-' + (Get-Date).ToUniversalTime().ToString('yyyyMMddTHHmmssfffffffZ')
Copy-Item -LiteralPath $productPath -Destination $backup -ErrorAction Stop
$product | Add-Member -NotePropertyName win32VersionedUpdate -NotePropertyValue $false -Force
$utf8 = New-Object System.Text.UTF8Encoding($false)
[IO.File]::WriteAllText($productPath, ($product | ConvertTo-Json -Depth 100), $utf8)
$verified = Get-Content -LiteralPath $productPath -Raw | ConvertFrom-Json
if ($verified.commit -ne $ExpectedCommit -or $verified.win32VersionedUpdate) {
    throw "Test-product verification failed; recover original metadata from $backup"
}
@{ commit = $ExpectedCommit; product = $productPath; backup = $backup;
   sha256 = (Get-FileHash -LiteralPath $productPath -Algorithm SHA256).Hash.ToLower() } | ConvertTo-Json
