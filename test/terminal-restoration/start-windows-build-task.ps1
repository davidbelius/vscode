[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)][ValidatePattern('^VSCodeRestoration-[a-zA-Z0-9_-]+$')][string]$TaskName,
    [Parameter(Mandatory=$true)][string]$Script,
    [hashtable]$Parameters = @{},
    [Parameter(Mandatory=$true)][string]$Log
)
$ErrorActionPreference = 'Stop'
if (Get-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue) {
    throw 'Task already exists; inspect its identity/result instead of restarting it.'
}
$scriptPath = (Get-Item -LiteralPath $Script -ErrorAction Stop).FullName
$logPath = [IO.Path]::GetFullPath($Log)
if ([IO.Path]::GetExtension($scriptPath) -ne '.ps1' -or !(Test-Path (Split-Path $logPath) -PathType Container)) {
    throw 'Expected a PowerShell script and an existing log directory.'
}
# Match the GUI harness: SSH environment account names need not be usable
# Windows principals. Resolve the actual current security token, not USERNAME.
$identity = [Security.Principal.WindowsIdentity]::GetCurrent().Name
# A hidden elevated console can still own foreground input on the interactive
# desktop (observed during npm ls). Isolate the complete build process tree,
# not just the first console window. No password is stored; S4U restricts
# network/EFS access, so inputs must be locally staged/cached.
$principal = New-ScheduledTaskPrincipal -UserId $identity -LogonType S4U -RunLevel Highest
$spec = @{script=$scriptPath; parameters=$Parameters; log=$logPath} | ConvertTo-Json -Depth 20 -Compress
$payload = [Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes($spec))
$code = @'
$ErrorActionPreference = 'Stop'
$spec = [Text.Encoding]::UTF8.GetString([Convert]::FromBase64String('__PAYLOAD__')) | ConvertFrom-Json
$parameters = @{}
foreach ($property in $spec.parameters.PSObject.Properties) { $parameters[$property.Name] = $property.Value }
try {
    & $spec.script @parameters *> $spec.log
    if ($LASTEXITCODE) { exit $LASTEXITCODE }
    exit 0
} catch {
    $_ | Out-String | Add-Content -LiteralPath $spec.log
    exit 1
}
'@
$code = $code.Replace('__PAYLOAD__', $payload)
$encoded = [Convert]::ToBase64String([Text.Encoding]::Unicode.GetBytes($code))
if ($encoded.Length -gt 7000) { throw 'Task parameters are too large; use a checksummed input manifest.' }
$action = New-ScheduledTaskAction -Execute "$env:WINDIR\System32\WindowsPowerShell\v1.0\powershell.exe" `
    -Argument "-NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -EncodedCommand $encoded"
$settings = New-ScheduledTaskSettingsSet -ExecutionTimeLimit (New-TimeSpan -Hours 2) `
    -MultipleInstances IgnoreNew -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries
Register-ScheduledTask -TaskName $TaskName -Action $action -Principal $principal -Settings $settings | Out-Null
Start-ScheduledTask -TaskName $TaskName
$task = Get-ScheduledTask -TaskName $TaskName
@{task=$TaskName; state=[string]$task.State; identity=$identity; script=$scriptPath;
  scriptSha256=(Get-FileHash -LiteralPath $scriptPath -Algorithm SHA256).Hash.ToLower(); log=$logPath} | ConvertTo-Json
