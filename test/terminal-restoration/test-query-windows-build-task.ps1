# Copyright (c) Microsoft Corporation. All rights reserved.
# Licensed under the MIT License. See License.txt in the project root.
param([string]$Query = (Join-Path $PSScriptRoot 'query-windows-build-task.ps1'))
$ErrorActionPreference = 'Stop'
# No real scheduled task or user build is changed by these fixtures.
function Get-ScheduledTask { param($TaskName, $ErrorAction)
    if ($TaskName -eq 'VSCodeRestoration-Missing') { throw 'Task not found' }
    [pscustomobject]@{State='Running'}
}
function Get-ScheduledTaskInfo { param($TaskName, $ErrorAction)
    [pscustomobject]@{LastTaskResult=267009;LastRunTime=[datetime]'2026-09-08T20:00:00Z'}
}
$root = Join-Path ([IO.Path]::GetTempPath()) ('vscode-task-status-fixture-' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $root | Out-Null
$log = Join-Path $root 'live.log'
[IO.File]::WriteAllText($log, "line1`nline2`nline3", [Text.Encoding]::UTF8)
$writer = [IO.FileStream]::new($log, [IO.FileMode]::Open, [IO.FileAccess]::Write, [IO.FileShare]::ReadWrite)
try {
    $raw = & $Query -TaskName VSCodeRestoration-Fixture -Log $log -TailLines 2
    $status = $raw | ConvertFrom-Json
    if ($status.state -ne 'Running' -or $status.lastTaskResult -ne 267009 -or
        $status.logWarning -or ($status.tail -join ',') -ne 'line2,line3') { throw 'Live writer observation failed.' }
    if ($raw.Length -gt 1500 -or $raw.Contains('PSProvider')) { throw 'Log metadata escaped into JSON.' }
} finally { $writer.Dispose() }
$exclusive = [IO.FileStream]::new($log, [IO.FileMode]::Open, [IO.FileAccess]::Write, [IO.FileShare]::None)
try {
    $status = & $Query -TaskName VSCodeRestoration-Fixture -Log $log | ConvertFrom-Json
    if ($status.state -ne 'Running' -or !$status.logWarning -or $status.tail.Count) { throw 'Exclusive log lock hid live task state.' }
} finally { $exclusive.Dispose() }
$status = & $Query -TaskName VSCodeRestoration-Fixture -Log (Join-Path $root 'missing.log') | ConvertFrom-Json
if ($status.state -ne 'Running' -or !$status.logWarning) { throw 'Missing log hid live task state.' }
[IO.File]::WriteAllText($log, (('x' * 100000) + "`nfinal1`nfinal2"), [Text.Encoding]::UTF8)
$raw = & $Query -TaskName VSCodeRestoration-Fixture -Log $log -TailLines 2
if (($raw | ConvertFrom-Json).tail -join ',' -ne 'final1,final2') { throw 'Bounded tail lost final lines.' }
if ($raw.Length -gt 1500) { throw 'Tail output was not bounded.' }
foreach ($encoding in @([Text.Encoding]::Unicode, [Text.Encoding]::BigEndianUnicode)) {
    $unicodeTail = 'final-' + [char]0x03bb
    [IO.File]::WriteAllText($log, (('x' * 100000) + "`n$unicodeTail`nfinal2"), $encoding)
    $status = & $Query -TaskName VSCodeRestoration-Fixture -Log $log -TailLines 2 | ConvertFrom-Json
    if ($status.logWarning -or ($status.tail -join ',') -ne ($unicodeTail + ',final2')) {
        throw "UTF16 bounded tail decoding failed: $($encoding.WebName)"
    }
}
try { & $Query -TaskName VSCodeRestoration-Missing; throw 'Missing task accepted.' }
catch { if ($_.Exception.Message -ne 'Task not found') { throw } }
Write-Output "PASS: live writer, compact JSON, exclusive lock, missing log, UTF8/UTF16LE/UTF16BE bounded tails, missing-task refusal; evidence: $root"
