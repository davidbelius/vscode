[CmdletBinding()]
param(
    [string]$ServerCommit = 'ff52a0da2eeb3d4c590a85cf14ca13a9d6c1b2cd',
    [string]$TargetApp
)

$ErrorActionPreference = 'Stop'
$root = Join-Path $env:LOCALAPPDATA 'vscode-terminal-restoration-insiders-test'
$officialApp = Join-Path $root 'official-insiders\b6234bd719\resources\app'
if (-not $TargetApp) { $TargetApp = Join-Path $root 'VSCode-win32-x64\resources\app' }
$targetApp = $TargetApp

$product = Get-Content (Join-Path $officialApp 'product.json') -Raw | ConvertFrom-Json
$product.commit = $ServerCommit
$product.version = (Get-Content (Join-Path $targetApp 'package.json') -Raw | ConvertFrom-Json).version
$product.serverDataFolderName = '.vscode-server-oss'
$product.serverApplicationName = 'code-server-insiders'
$sha256 = [System.Security.Cryptography.SHA256]::Create()
foreach ($checksumEntry in @($product.checksums.PSObject.Properties)) {
    $compiledFile = Join-Path (Join-Path $targetApp 'out') $checksumEntry.Name
    if (Test-Path $compiledFile) {
        $checksumEntry.Value = [Convert]::ToBase64String(
            $sha256.ComputeHash([System.IO.File]::ReadAllBytes($compiledFile))
        ).TrimEnd('=')
    }
}
$utf8NoBom = New-Object Text.UTF8Encoding($false)
[IO.File]::WriteAllText((Join-Path $targetApp 'product.json'), ($product | ConvertTo-Json -Depth 100), $utf8NoBom)

$sourceVsda = Join-Path $officialApp 'node_modules\vsda'
$targetVsda = Join-Path $targetApp 'node_modules\vsda'
if (-not (Test-Path $sourceVsda)) { throw "Official VSDA module is missing: $sourceVsda" }
New-Item -ItemType Directory -Force -Path $targetVsda | Out-Null
& robocopy $sourceVsda $targetVsda /MIR /R:2 /W:1 /NFL /NDL /NP
if ($LASTEXITCODE -ge 8) { throw "VSDA copy failed: $LASTEXITCODE" }
Write-Host "Applied official Insiders identity and VSDA for server $ServerCommit"
