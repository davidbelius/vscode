$ErrorActionPreference = 'Stop'
$name = 'VSCodeRestoration-TaskOwnerFixture-20260914-r1'
$task = Get-ScheduledTask -TaskName $name -ErrorAction Stop
$info = Get-ScheduledTaskInfo -TaskName $name -ErrorAction Stop
if ([string]$task.State -ne 'Ready' -or $info.LastTaskResult -ne 0 -or
    $info.LastRunTime.ToUniversalTime().ToString('o') -ne '2026-09-14T00:31:49.0000000Z') {
    throw 'Fixture is not the exact completed invocation; refusing cleanup'
}
$backup = Join-Path $PSScriptRoot 'task-owner-fixture-20260914-r1.task.xml'
if (Test-Path -LiteralPath $backup) { throw 'Task backup already exists; refusing overwrite' }
[IO.File]::WriteAllText($backup, (Export-ScheduledTask -TaskName $name), [Text.UTF8Encoding]::new($false))
Unregister-ScheduledTask -TaskName $name -Confirm:$false
if (Get-ScheduledTask -TaskName $name -ErrorAction SilentlyContinue) { throw 'Fixture registration remains' }
@{removed=$name; backup=$backup; logRetained=$true} | ConvertTo-Json -Compress
