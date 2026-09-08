[CmdletBinding()]
param([Parameter(Mandatory=$true)][string]$Manifest)
$ErrorActionPreference = 'Stop'
$spec = Get-Content -LiteralPath $Manifest -Raw | ConvertFrom-Json
foreach ($name in @($spec.rootName, $spec.cacheRootName)) {
    if ($name -notmatch '^vscode-[a-z0-9-]+$') { throw 'Expected a scoped test-build root name.' }
}
if ($spec.rootName -eq $spec.cacheRootName) { throw 'Do not overwrite the cache source.' }
$root = Join-Path $env:LOCALAPPDATA $spec.rootName
$source = Join-Path $root 'src'
$baselineRoot = Join-Path $env:LOCALAPPDATA $spec.cacheRootName
$baseline = Join-Path $baselineRoot 'src'
$task = Get-ScheduledTask -TaskName $spec.copyTask
$copyResult = (Get-ScheduledTaskInfo -TaskName $spec.copyTask).LastTaskResult
if ($task.State -eq 'Running' -or $copyResult -ge 8) { throw 'The source-cache copy has not succeeded.' }
if ((Get-Content (Join-Path $baselineRoot 'build-ready.json') -Raw | ConvertFrom-Json).sourceCommit -ne $spec.cacheCommit) {
    throw 'Cache identity differs from the verified baseline.'
}
if (-not (Test-Path (Join-Path $source 'node_modules\gulp\bin\gulp.js'))) { throw 'Copied dependencies are missing.' }
if (Test-Path (Join-Path $root 'source-ready.json')) { throw 'Source is already prepared; inspect the existing receipt.' }
$archive = Join-Path $env:USERPROFILE ('Downloads\' + $spec.archiveName)
if ((Get-FileHash $archive -Algorithm SHA256).Hash.ToLower() -ne $spec.archiveSha256) { throw 'Archive checksum mismatch.' }
$builder = Join-Path $PSScriptRoot 'build-hidden-client-current-windows.ps1'
if ((Get-FileHash $builder -Algorithm SHA256).Hash.ToLower() -ne $spec.builderSha256) { throw 'Builder checksum mismatch.' }
Start-Transcript -Path (Join-Path $root 'source-preparation.log')
try {
    # The initial source copy excluded root build outputs. Copy generated
    # extension assets without a global 'out' exclusion before overlaying the
    # canonical archive. Reuse is only authorized after source/lockfile parity.
    & "$env:WINDIR\System32\robocopy.exe" (Join-Path $baseline '.build') (Join-Path $source '.build') /E /NFL /NDL /NP /R:1 /W:1
    if ($LASTEXITCODE -ge 8) { throw "Generated-cache copy failed: $LASTEXITCODE" }
    & "$env:WINDIR\System32\tar.exe" -xf $archive -C $source --exclude='extensions/terminal-suggest/src/test/fixtures/symlink-test/symlink-executable.sh'
    if ($LASTEXITCODE -ne 0) { throw "Archive extraction failed: $LASTEXITCODE" }
    foreach ($entry in $spec.changedFileSha256.PSObject.Properties) {
        if ($entry.Name -notmatch '^src[\\/]' -or $entry.Name.Contains('..')) { throw 'Invalid source-hash path.' }
        if ((Get-FileHash (Join-Path $source $entry.Name) -Algorithm SHA256).Hash.ToLower() -ne $entry.Value) {
            throw "Canonical source hash mismatch: $($entry.Name)"
        }
    }
    Copy-Item $builder (Join-Path $root 'build-windows-client.ps1')
    @{commit=$spec.commit; baseline=$spec.cacheCommit; archiveSha256=$spec.archiveSha256;
      changedFileSha256=$spec.changedFileSha256; prepared=(Get-Date).ToUniversalTime().ToString('o')} |
        ConvertTo-Json -Depth 10 | Set-Content -Encoding ascii (Join-Path $root 'source-ready.json')
} finally { Stop-Transcript }
exit 0
