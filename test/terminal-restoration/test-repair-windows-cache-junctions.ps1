# Copyright (c) Microsoft Corporation. All rights reserved.
# Licensed under the MIT License. See License.txt in the project root.
param(
    [string]$Repairer = (Join-Path $PSScriptRoot 'repair-windows-cache-junctions.ps1'),
    [string]$Copier = (Join-Path $PSScriptRoot 'copy-windows-build-cache.ps1')
)
$ErrorActionPreference = 'Stop'
$root = Join-Path ([IO.Path]::GetTempPath()) ('vscode-junction-fixture-' + [Guid]::NewGuid().ToString('N'))
$old = Join-Path $root 'former\src'
$source = Join-Path $root 'baseline\src'
$target = Join-Path $root 'candidate\src'
$relative = 'extensions\example\node_modules\mock'
$mock = 'extensions\example\packageMocks\mock'
foreach ($base in @($old, $source)) {
    New-Item -ItemType Directory (Join-Path $base $mock),(Join-Path $base 'extensions\example\node_modules') -Force | Out-Null
    Set-Content (Join-Path $base ($mock + '\index.js')) 'module.exports = 42;'
}
New-Item -ItemType Junction -Path (Join-Path $source $relative) -Target (Join-Path $old $mock) | Out-Null
Move-Item -LiteralPath (Split-Path $old) -Destination (Join-Path $root 'former-retained')
$caught = $false
try { & $Copier -Source $source -Destination $target }
catch { if ($_.Exception.Message -notmatch 'Source-cache copy failed:') { throw }; $caught = $true }
if (!$caught) { throw 'Broken-junction control did not reproduce the copy failure.' }
$receipt = Join-Path $root 'repair.json'
$before = (Get-FileHash (Join-Path $source ($mock + '\index.js')) -Algorithm SHA256).Hash
# A bad second link must prevent any partial mutation of the first valid link.
$caught = $false
try { & $Repairer -Source $source -FormerSource $old -Links @($relative, '..\outside') -Receipt $receipt }
catch { if ($_.Exception.Message -notmatch 'Invalid relative cache link:') { throw }; $caught = $true }
if (!$caught -or (Test-Path $receipt) -or (Test-Path (Join-Path $source ($relative + '\index.js')))) {
    throw 'Validation changed a link or accepted traversal.'
}
& $Repairer -Source $source -FormerSource $old -Links @($relative) -Receipt $receipt
if ($LASTEXITCODE -ne 0) { throw 'Repair fixture failed.' }
$record = Get-Content -LiteralPath $receipt -Raw | ConvertFrom-Json
if (!$record.links[0].applied -or $record.links[0].oldTarget -ne (Join-Path $old $mock)) {
    throw 'Recovery receipt omitted the original junction identity.'
}
& $Copier -Source $source -Destination $target
if ($LASTEXITCODE -ne 0 -or
    (Get-FileHash (Join-Path $source ($mock + '\index.js')) -Algorithm SHA256).Hash -ne $before -or
    (Get-FileHash (Join-Path $target ($relative + '\index.js')) -Algorithm SHA256).Hash -ne $before) {
    throw 'Repaired copy lost dependency bytes or changed target content.'
}
$caught = $false
try { & $Repairer -Source $source -FormerSource $old -Links @($relative) -Receipt (Join-Path $root 'second.json') }
catch { if ($_.Exception.Message -notmatch 'Junction must be broken') { throw }; $caught = $true }
if (!$caught) { throw 'Repairer accepted an already repaired live junction.' }
Write-Output "PASS: broken-cache RED, complete prevalidation, traversal rejection, source bytes, copied runtime, recovery receipt, no repeat; evidence: $root"
exit 0
