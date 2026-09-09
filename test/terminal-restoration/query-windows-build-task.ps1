# Copyright (c) Microsoft Corporation. All rights reserved.
# Licensed under the MIT License. See License.txt in the project root.
[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)][ValidatePattern('^VSCodeRestoration-[a-zA-Z0-9_-]+$')][string]$TaskName,
    [string]$Log,
    [ValidateRange(1,200)][int]$TailLines = 12
)
$ErrorActionPreference = 'Stop'
# Query the real task first. An unreadable/in-progress transcript must not hide
# a live task or turn a monitoring error into a reason to restart a build.
$task = Get-ScheduledTask -TaskName $TaskName -ErrorAction Stop
$info = Get-ScheduledTaskInfo -TaskName $TaskName -ErrorAction Stop
$result = [ordered]@{
    task = $TaskName
    state = [string]$task.State
    lastTaskResult = $info.LastTaskResult
    lastRunTime = $info.LastRunTime.ToUniversalTime().ToString('o')
    observedAt = (Get-Date).ToUniversalTime().ToString('o')
    log = $Log
    logWarning = $null
    tail = @()
}
if ($Log) {
    $stream = $null
    $reader = $null
    try {
        # Live PowerShell/robocopy output is opened for writing. ReadAllLines
        # uses incompatible sharing, and Get-Content strings carry PSPath and
        # provider metadata that ConvertTo-Json can expand into megabytes.
        $stream = [IO.FileStream]::new([IO.Path]::GetFullPath($Log), [IO.FileMode]::Open,
            [IO.FileAccess]::Read, ([IO.FileShare]::ReadWrite -bor [IO.FileShare]::Delete))
        # Seeking past the BOM prevents StreamReader's automatic detection.
        # Windows PowerShell redirection uses UTF16LE; transcript logs may be
        # UTF8 instead. Detect at the start, then align UTF16 tail offsets.
        $first = $stream.ReadByte()
        $second = $stream.ReadByte()
        $encoding = [Text.Encoding]::UTF8
        $unit = 1
        if ($first -eq 255 -and $second -eq 254) { $encoding = [Text.Encoding]::Unicode; $unit = 2 }
        elseif ($first -eq 254 -and $second -eq 255) { $encoding = [Text.Encoding]::BigEndianUnicode; $unit = 2 }
        $offset = [Math]::Max(0, $stream.Length - 65536)
        $offset -= $offset % $unit
        [void]$stream.Seek($offset, [IO.SeekOrigin]::Begin)
        $reader = [IO.StreamReader]::new($stream, $encoding, $true)
        $text = $reader.ReadToEnd()
        $lines = $text -split '\r?\n'
        if ($offset -gt 0 -and $lines.Length -gt 1) { $lines = $lines[1..($lines.Length - 1)] }
        $result.tail = @($lines | Select-Object -Last $TailLines)
    } catch {
        $result.logWarning = $_.Exception.Message
    } finally {
        if ($reader) { $reader.Dispose() }
        elseif ($stream) { $stream.Dispose() }
    }
}
$result | ConvertTo-Json -Depth 3 -Compress
