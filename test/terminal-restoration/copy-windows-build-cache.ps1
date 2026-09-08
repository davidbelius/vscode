[CmdletBinding()]
param([Parameter(Mandatory=$true)][string]$Source, [Parameter(Mandatory=$true)][string]$Destination)
$ErrorActionPreference = 'Stop'
$from = [IO.Path]::GetFullPath($Source).TrimEnd('\')
$to = [IO.Path]::GetFullPath($Destination).TrimEnd('\')
if ([IO.Path]::GetFileName($from) -ne 'src' -or [IO.Path]::GetFileName($to) -ne 'src') {
    throw 'Cache copying requires explicit src directories.'
}
if ($from -eq $to -or $to.StartsWith($from + '\', [StringComparison]::OrdinalIgnoreCase) -or
    $from.StartsWith($to + '\', [StringComparison]::OrdinalIgnoreCase)) {
    throw 'Cache source and destination must not overlap.'
}
if (-not (Test-Path -LiteralPath $from -PathType Container)) { throw 'Cache source does not exist.' }
# Bare names such as 'out' match dependency output folders too. Exclude only
# these exact root outputs, never node_modules/*/out or built-in extension assets.
$excluded = @('.git', 'out', 'out-build', 'out-vscode', 'out-vscode-min') | ForEach-Object { Join-Path $from $_ }
& "$env:WINDIR\System32\robocopy.exe" $from $to /E /XD $excluded /NFL /NDL /NP /R:1 /W:1
if ($LASTEXITCODE -ge 8) { throw "Source-cache copy failed: $LASTEXITCODE" }
$global:LASTEXITCODE = 0
