param(
    [Parameter(Mandatory = $true)]
    [ValidatePattern('^[a-f0-9]{40}$')]
    [string]$IntegrationCommit,
    [string]$BuildScript = (Join-Path $env:USERPROFILE 'Downloads\build-windows-vm-current-stable.ps1'),
    [string]$LogRoot = (Join-Path $env:USERPROFILE 'Downloads\stable-complete-current-build'),
    [switch]$Run
)
$ErrorActionPreference = 'Stop'
if (-not (Test-Path -LiteralPath $BuildScript -PathType Leaf)) { throw "Build script missing: $BuildScript" }
if (Test-Path -LiteralPath $LogRoot) { throw "Choose a fresh build log directory: $LogRoot" }
New-Item -ItemType Directory -Path $LogRoot | Out-Null
$arguments = @('-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', ('"{0}"' -f $BuildScript), '-IntegrationCommit', $IntegrationCommit)
$process = Start-Process -FilePath (Join-Path $PSHOME 'powershell.exe') -ArgumentList $arguments -PassThru -NoNewWindow `
    -RedirectStandardOutput (Join-Path $LogRoot 'stdout.log') -RedirectStandardError (Join-Path $LogRoot 'stderr.log')
# Windows PowerShell 5.1 may otherwise discard the process handle before
# WaitForExit, leaving ExitCode null even for a successful child.
$processHandle = $process.Handle
@{ pid=$process.Id; startedAt=(Get-Date).ToString('o'); commit=$IntegrationCommit; script=$BuildScript } |
    ConvertTo-Json | Set-Content -Encoding ascii (Join-Path $LogRoot 'process.json')
Write-Host "Build process $($process.Id), logs: $LogRoot"
# Keep the old -Run argument accepted; one path handles both invocation forms.
$process.WaitForExit()
$status = $process.ExitCode
if ($null -eq $status) { throw 'Could not observe the child build exit status' }
Set-Content -Encoding ascii -Path (Join-Path $LogRoot 'exit-code.txt') -Value $status
if ($status -ne 0) { throw "Build failed with exit $status; see $LogRoot" }
Write-Host 'Build completed successfully.'
exit 0
