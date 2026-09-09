param([string]$Stager = (Join-Path $PSScriptRoot 'stage-windows-core-archive.ps1'))
$ErrorActionPreference = 'Stop'
$root = Join-Path ([IO.Path]::GetTempPath()) ('vscode-core-stage-fixture-'+[Guid]::NewGuid().ToString('N'))
$inputRoot = Join-Path $root 'input'
$source = Join-Path $root 'candidate\src'
$legacy = Join-Path $root 'legacy'
foreach ($p in @((Join-Path $inputRoot 'src'),(Join-Path $source 'src'),(Join-Path $source 'node_modules'),(Join-Path $source 'out'),(Join-Path $legacy 'src'))) {
    New-Item -ItemType Directory -Path $p -Force | Out-Null
}
Set-Content -LiteralPath (Join-Path $inputRoot 'src\kept.ts') 'new core'
Set-Content -LiteralPath (Join-Path $source 'src\old-only.ts') 'old production fix'
Set-Content -LiteralPath (Join-Path $source 'out\old.js') 'old compiled output'
Set-Content -LiteralPath (Join-Path $source 'node_modules\runtime.js') 'dependency runtime'
Set-Content -LiteralPath (Join-Path $legacy 'src\old-only.ts') 'old production fix'
$unicodeDirectory = ([string][char]0x00fc)+'m laut'+([char]0x6c49)+([char]0x8bed)
$unicodeLeaf = ([string][char]0x6c49)+([char]0x8bed)+'.txt'
$unicodeInput = Join-Path (Join-Path $inputRoot 'src') $unicodeDirectory
New-Item -ItemType Directory -Path $unicodeInput | Out-Null
Set-Content -LiteralPath (Join-Path $unicodeInput $unicodeLeaf) 'unicode fixture'
$archive = Join-Path $root 'candidate.tar.gz'
$tar = Join-Path $env:WINDIR 'System32\tar.exe'
$python = Join-Path $env:LOCALAPPDATA 'vscode-terminal-restoration-insiders-test\tools\python-3.13.7-embed-amd64\python.exe'
& $python -c 'import sys,tarfile; t=tarfile.open(sys.argv[1],mode=sys.argv[3],encoding=sys.argv[4],format=tarfile.USTAR_FORMAT); t.add(sys.argv[2],arcname=sys.argv[5]); t.close()' $archive (Join-Path $inputRoot 'src') 'w:gz' 'utf-8' 'src'
if ($LASTEXITCODE -ne 0) { throw 'Fixture archive creation failed.' }
$hash = (Get-FileHash -LiteralPath $archive -Algorithm SHA256).Hash.ToLower()
$base = '1111111111111111111111111111111111111111'
& $tar -xf $archive -C $legacy
if ($LASTEXITCODE -ne 0 -or !(Test-Path (Join-Path $legacy 'src\old-only.ts'))) { throw 'Legacy overlay did not reproduce stale core.' }
try {
    & $Stager -Source $source -Archive $archive -ArchiveSha256 ('0'*64) -BaselineCommit $base
    throw 'Wrong checksum was accepted.'
} catch { if ($_.Exception.Message -notmatch 'Archive checksum mismatch') { throw } }
if (!(Test-Path (Join-Path $source 'src\old-only.ts'))) { throw 'Failed prerequisite moved original core.' }
& $Stager -Source $source -Archive $archive -ArchiveSha256 $hash -BaselineCommit $base
if ($LASTEXITCODE -ne 0) { throw 'Staging failed.' }
if (Test-Path (Join-Path $source 'src\old-only.ts')) { throw 'Stale production source survived.' }
if (Test-Path (Join-Path $source 'out')) { throw 'Stale compiled output survived.' }
foreach ($p in @((Join-Path $source 'src\kept.ts'),(Join-Path $source 'node_modules\runtime.js'),
    (Join-Path (Join-Path (Join-Path $source 'src') $unicodeDirectory) $unicodeLeaf),
    (Join-Path (Split-Path $source) "core-backups\$base\src\old-only.ts"),
    (Join-Path (Split-Path $source) "core-backups\$base\out\old.js"))) {
    if (!(Test-Path -LiteralPath $p)) { throw "Expected preserved/staged fixture missing: $p" }
}
try {
    & $Stager -Source $source -Archive $archive -ArchiveSha256 $hash -BaselineCommit $base
    throw 'Existing backup was overwritten.'
} catch { if ($_.Exception.Message -notmatch 'Core backup already exists') { throw } }
Write-Output "PASS: legacy stale-core RED, checksum prerequisite, clean core/output, dependency retention, recoverable backup, restaging refusal; evidence: $root"
exit 0
