$ErrorActionPreference = 'Stop'
$task = 'VSCodeRestoration-TaskOwnerFixture-20260914-r1'
$log = Join-Path $PSScriptRoot 'task-owner-fixture-20260914-r1.log'
& (Join-Path $PSScriptRoot 'start-windows-build-task.ps1') -TaskName $task -Script (Join-Path $PSScriptRoot 'task-owner-fixture.ps1') -Log $log | Out-Null
if (!$?) { throw 'Fixture task launch failed' }
& (Join-Path $PSScriptRoot 'query-windows-build-task.ps1') -TaskName $task -Log $log
