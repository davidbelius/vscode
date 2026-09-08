param([string]$Copier = (Join-Path $PSScriptRoot 'copy-windows-build-cache.ps1'))
$ErrorActionPreference = 'Stop'
$root = Join-Path ([IO.Path]::GetTempPath()) ('vscode-cache-copy-fixture-' + [Guid]::NewGuid().ToString('N'))
$source = Join-Path $root 'baseline\src'
$target = Join-Path $root 'candidate\src'
$bad = Join-Path $root 'legacy\src'
New-Item -ItemType Directory (Join-Path $source 'out'),(Join-Path $source 'node_modules\example\out') -Force | Out-Null
Set-Content (Join-Path $source 'out\root.js') 'root output'
Set-Content (Join-Path $source 'node_modules\example\out\index.js') 'dependency runtime'
& "$env:WINDIR\System32\robocopy.exe" $source $bad /E /XD out /NFL /NDL /NP /R:1 /W:1 | Out-Null
if ($LASTEXITCODE -ge 8) { throw 'Legacy control copy itself failed.' }
if (Test-Path (Join-Path $bad 'node_modules\example\out\index.js')) { throw 'Legacy exclusion did not reproduce the missing runtime.' }
& $Copier -Source $source -Destination $target
if ($LASTEXITCODE -ne 0) { throw 'Successful copy exit was not normalized.' }
if (Test-Path (Join-Path $target 'out\root.js')) { throw 'Root build output was copied.' }
if (-not (Test-Path (Join-Path $target 'node_modules\example\out\index.js'))) { throw 'Dependency runtime was omitted.' }
try { & $Copier -Source $source -Destination $source; throw 'Overlap was accepted.' }
catch { if ($_.Exception.Message -notmatch 'must not overlap') { throw } }
Write-Output "PASS: legacy RED, exact root exclusion, dependency runtime, exit status, overlap guard; evidence: $root"
exit 0
