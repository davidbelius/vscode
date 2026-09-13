# Read-only scoped build-storage inventory; never follows directory reparse points.
[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)][ValidatePattern('^vscode-[a-z0-9-]+$')][string]$RootName,
    [Parameter(Mandatory=$true)][ValidatePattern('^[a-f0-9]{40}$')][string]$ExpectedCommit
)
$ErrorActionPreference = 'Stop'
$root = [IO.Path]::GetFullPath((Join-Path $env:LOCALAPPDATA $RootName))
$item = Get-Item -LiteralPath $root
if (!$item.PSIsContainer -or ($item.Attributes -band [IO.FileAttributes]::ReparsePoint)) {
    throw 'Require a physical test-build root.'
}
$readyPath = Join-Path $root 'build-ready.json'
$readyRaw = [IO.File]::ReadAllText($readyPath)
$ready = $readyRaw | ConvertFrom-Json
if ($ready.sourceCommit -ne $ExpectedCommit) { throw 'Build receipt commit mismatch.' }
$groups = @()
foreach ($top in @(Get-ChildItem -LiteralPath $root -Force)) {
    $stack = New-Object 'System.Collections.Generic.Stack[System.IO.FileSystemInfo]'
    $stack.Push($top)
    [long]$bytes = 0; [long]$files = 0; [long]$reparse = 0
    while ($stack.Count -gt 0) {
        $entry = $stack.Pop()
        if ($entry.Attributes -band [IO.FileAttributes]::ReparsePoint) { $reparse++; continue }
        if ($entry -is [IO.DirectoryInfo]) {
            foreach ($child in $entry.EnumerateFileSystemInfos()) { $stack.Push($child) }
        } else { $bytes += $entry.Length; $files++ }
    }
    $groups += [pscustomobject]@{path=$top.FullName; apparentBytes=$bytes; files=$files; skippedReparsePoints=$reparse}
}
# Report only identities, not command lines that might contain credentials.
$processes = @(Get-CimInstance Win32_Process | Where-Object {
    ($_.ExecutablePath -and $_.ExecutablePath.StartsWith($root + '\', [StringComparison]::OrdinalIgnoreCase)) -or
    ($_.CommandLine -and $_.CommandLine.IndexOf($root, [StringComparison]::OrdinalIgnoreCase) -ge 0)
} | Select-Object ProcessId, ParentProcessId, ExecutablePath)
$drive = New-Object IO.DriveInfo ([IO.Path]::GetPathRoot($root))
[ordered]@{observedAt=(Get-Date).ToUniversalTime().ToString('o'); root=$root;
    buildReadyRaw=$readyRaw; availableBytes=$drive.AvailableFreeSpace;
    groups=$groups; matchingProcesses=$processes;
    note='Apparent regular-file bytes, not a guarantee of recoverable physical space; reparse points skipped.'} |
    ConvertTo-Json -Depth 5
