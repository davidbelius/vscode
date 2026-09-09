[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)][string]$Path,
    [Parameter(Mandatory=$true)][bool]$Resume,
    [Parameter(Mandatory=$true)][int]$Count,
    [hashtable]$TaskParameters = @{}
)
$ErrorActionPreference = 'Stop'
if ($Path -cne 'C:/literal/$HOME/O''Brien/a;$(throw)' -or !$Resume -or $Count -ne 2) {
    throw 'Literal dispatch parameters changed across the transport boundary.'
}
if ($TaskParameters.Count -gt 0 -and
    ($TaskParameters.Count -ne 3 -or $TaskParameters.RootName -cne '$HOME/O''Brien/$(throw)' -or
     $TaskParameters.Quality -cne 'stable' -or $TaskParameters.Resume -isnot [bool] -or !$TaskParameters.Resume)) {
    throw 'Nested task parameter hashtable changed across the transport boundary.'
}
@{test='literal-arguments'; passed=$true; path=$Path; resume=$Resume; count=$Count;
  taskParameters=$TaskParameters; observedUtc=(Get-Date).ToUniversalTime().ToString('o')} | ConvertTo-Json -Depth 8 -Compress
