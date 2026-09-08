$ErrorActionPreference = 'Stop'
$script = Join-Path $PSScriptRoot 'configure-packaged-windows-test.ps1'
$fixture = Join-Path ([IO.Path]::GetTempPath()) ('vscode-product-fixture-' + [guid]::NewGuid().ToString('N'))
$app = Join-Path $fixture 'Code - OSS.exe'
$productPath = Join-Path $fixture 'resources\app\product.json'
$commit = 'a' * 40
New-Item -ItemType Directory -Path (Split-Path $productPath) | Out-Null
New-Item -ItemType File -Path $app | Out-Null
$utf8 = New-Object System.Text.UTF8Encoding($false)
[IO.File]::WriteAllText($productPath, (@{ commit=$commit; win32VersionedUpdate=$true; retained='sentinel' } | ConvertTo-Json), $utf8)
$original = (Get-FileHash -LiteralPath $productPath).Hash
$rejected = $false
try { & $script -App $app -ExpectedCommit ('b' * 40) | Out-Null } catch { $rejected = $true }
if (!$rejected -or (Get-FileHash -LiteralPath $productPath).Hash -ne $original) { throw 'Wrong-commit validation changed metadata' }
& $script -App $app -ExpectedCommit $commit | Out-Null
$product = Get-Content -LiteralPath $productPath -Raw | ConvertFrom-Json
$backups = @(Get-ChildItem -LiteralPath (Split-Path $productPath) -Filter 'product.json.previous-*')
$bytes = [IO.File]::ReadAllBytes($productPath)
if ($product.win32VersionedUpdate -or $product.commit -ne $commit -or $product.retained -ne 'sentinel' -or
    $backups.Count -ne 1 -or (Get-FileHash -LiteralPath $backups[0].FullName).Hash -ne $original -or
    ($bytes.Length -ge 3 -and $bytes[0] -eq 239 -and $bytes[1] -eq 187 -and $bytes[2] -eq 191)) {
    throw 'Metadata/backup/no-BOM assertion failed'
}
& $script -App $app -ExpectedCommit $commit | Out-Null
if (@(Get-ChildItem -LiteralPath (Split-Path $productPath) -Filter 'product.json.previous-*').Count -ne 1) { throw 'Idempotent run made another backup' }
$official = Join-Path $fixture 'Code.exe'
New-Item -ItemType File -Path $official | Out-Null
$rejected = $false
try { & $script -App $official -ExpectedCommit $commit | Out-Null } catch { $rejected = $true }
if (!$rejected) { throw 'Official-executable guard failed' }
Write-Output "PASS: wrong-commit refusal, metadata/backup/no-BOM, idempotence, official-executable refusal; fixture: $fixture"
