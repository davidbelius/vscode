# Copyright (c) Microsoft Corporation. All rights reserved.
# Licensed under the MIT License. See License.txt in the project root.
[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)][string]$Source,
    [Parameter(Mandatory=$true)][string]$Destination,
    [Parameter(Mandatory=$true)][string]$DiagnosticLog
)
$ErrorActionPreference = 'Stop'
$from = [IO.Path]::GetFullPath($Source).TrimEnd('\')
$to = [IO.Path]::GetFullPath($Destination).TrimEnd('\')
if ([IO.Path]::GetFileName($from) -ne 'src' -or [IO.Path]::GetFileName($to) -ne 'src' -or
    $from -eq $to -or $from.StartsWith($to + '\', [StringComparison]::OrdinalIgnoreCase) -or
    $to.StartsWith($from + '\', [StringComparison]::OrdinalIgnoreCase)) {
    throw 'Require separate explicit src directories.'
}
foreach ($path in @($from, $to)) {
    if (!(Test-Path -LiteralPath $path -PathType Container)) { throw "Missing inspection directory: $path" }
}
$log = [IO.Path]::GetFullPath($DiagnosticLog)
if ((Test-Path -LiteralPath $log) -or !(Test-Path (Split-Path $log) -PathType Container)) {
    throw 'Require a new diagnostic log in an existing directory.'
}
$excluded = @('.git', 'out', 'out-build', 'out-vscode', 'out-vscode-min') | ForEach-Object { Join-Path $from $_ }
# /L is essential: this observes differences/errors without copying or deleting.
# Retain directory names, unlike the normal quiet copy, to locate failed paths.
& "$env:WINDIR\System32\robocopy.exe" $from $to /L /E /XD $excluded /FP /NFL /NP /R:0 /W:0 "/LOG:$log"
$result = $LASTEXITCODE
@{inspectionOnly=$true; source=$from; destination=$to; diagnosticLog=$log;
  robocopyExitCode=$result; observedAt=(Get-Date).ToUniversalTime().ToString('o')} |
    ConvertTo-Json -Compress
# Completion of a read-only inspection is not a successful source-cache copy.
exit 0
