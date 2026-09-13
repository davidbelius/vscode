param(
    [string]$Python = "$env:LOCALAPPDATA\vscode-terminal-restoration-insiders-test\tools\python-3.13.7-embed-amd64\pythonw.exe",
    [string]$Script = "$env:USERPROFILE\Downloads\windows-vm-gui-input.py",
    [ValidatePattern('^VSCode[A-Za-z0-9-]+$')][string]$TaskName = 'VSCodeGuiInputV1'
)

$ErrorActionPreference = 'Stop'
if (-not (Test-Path $Python)) { throw "Interactive Python executable missing: $Python" }
$action = New-ScheduledTaskAction -Execute $Python -Argument $Script
$identity = [Security.Principal.WindowsIdentity]::GetCurrent().Name
$principal = New-ScheduledTaskPrincipal -UserId $identity -LogonType Interactive
# The worker shuts itself down after five idle minutes. A fixed task timeout
# can kill it between palette chords; a new console worker then steals focus.
$settings = New-ScheduledTaskSettingsSet -ExecutionTimeLimit (New-TimeSpan -Seconds 0) -MultipleInstances IgnoreNew -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries
Register-ScheduledTask -TaskName $TaskName -Action $action -Principal $principal -Settings $settings -Force | Out-Null
Write-Host "Installed interactive GUI input task $TaskName"
