param(
    [Parameter(Mandatory=$true)][string]$Scripts,
    [string]$Python,
    [string]$StateRoot,
    [string]$LaunchTask,
    [string]$InputTask,
    [switch]$VerifyOnly
)
$ErrorActionPreference = 'Stop'
$hashes = Get-Content -LiteralPath (Join-Path $Scripts 'sha256.json') -Raw | ConvertFrom-Json
foreach ($file in $hashes.PSObject.Properties) {
    $path = Join-Path $Scripts $file.Name
    if ((Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash.ToLower() -ne $file.Value) {
        throw "Frozen Windows harness checksum mismatch: $($file.Name)"
    }
}
if ($VerifyOnly) { Write-Output 'Frozen Windows harness verified'; return }
if (!(Test-Path -LiteralPath $Python)) { throw "Python missing: $Python" }
$actualRoot = Join-Path $env:LOCALAPPDATA 'vscode-terminal-restoration-insiders-test'
if ([IO.Path]::GetFullPath($actualRoot).TrimEnd('\') -ne [IO.Path]::GetFullPath($StateRoot).TrimEnd('\')) {
    throw 'Manifest state_root does not match the dedicated Windows helper profile'
}
$identity = [Security.Principal.WindowsIdentity]::GetCurrent().Name
$principal = New-ScheduledTaskPrincipal -UserId $identity -LogonType Interactive
$settings = New-ScheduledTaskSettingsSet -ExecutionTimeLimit (New-TimeSpan -Seconds 0) -MultipleInstances IgnoreNew -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries
$pythonw = Join-Path (Split-Path $Python) 'pythonw.exe'
if (!(Test-Path -LiteralPath $pythonw)) { throw "Interactive Python missing: $pythonw" }
# The controller owns the matrix lock. An idle legacy test worker must not
# also process the new run's input requests through the shared mailbox.
$legacy = Get-ScheduledTask -TaskName VSCodeGuiInputV1 -ErrorAction SilentlyContinue
if ($legacy -and $legacy.State -eq 'Running') { Stop-ScheduledTask -TaskName VSCodeGuiInputV1 }
foreach ($pair in @(@($LaunchTask, 'run-windows-vm-code.py'), @($InputTask, 'windows-vm-gui-input.py'))) {
    if ($pair[0] -notmatch '^VSCodeHarness(Launch|Input)-[a-zA-Z0-9_-]+$') { throw 'Unexpected task name' }
    if (Get-ScheduledTask -TaskName $pair[0] -ErrorAction SilentlyContinue) { throw 'Run task already exists' }
    $script = Join-Path $Scripts $pair[1]
    $action = New-ScheduledTaskAction -Execute $pythonw -Argument ('"{0}"' -f $script) -WorkingDirectory $Scripts
    Register-ScheduledTask -TaskName $pair[0] -Action $action -Principal $principal -Settings $settings | Out-Null
}
Write-Output 'Installed run-specific interactive tasks using the verified snapshot'
