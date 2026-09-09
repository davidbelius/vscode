$ErrorActionPreference = 'Stop'
$fixtureRoot = Join-Path ([IO.Path]::GetTempPath()) ('vscode-build-task-fixture-' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $fixtureRoot | Out-Null
$global:buildTaskFixture = @{registered=$false; arguments=$null; identity=$null; starts=0}
# Mock only Task Scheduler operations. Exercise actual script encoding,
# PowerShell argument binding, current-token lookup, file checksums and exit.
function Get-ScheduledTask { param($TaskName,$ErrorAction) if($global:buildTaskFixture.registered) { @{State='Ready'} } }
function New-ScheduledTaskPrincipal {
    param($UserId,$LogonType,$RunLevel)
    $global:buildTaskFixture.identity=$UserId
    $global:buildTaskFixture.logonType=$LogonType
    @{}
}
function New-ScheduledTaskAction { param($Execute,$Argument) $global:buildTaskFixture.arguments=$Argument; @{} }
function New-ScheduledTaskSettingsSet {
    param($ExecutionTimeLimit,$MultipleInstances,[switch]$AllowStartIfOnBatteries,[switch]$DontStopIfGoingOnBatteries)
    @{}
}
function Register-ScheduledTask { param($TaskName,$Action,$Principal,$Settings) $global:buildTaskFixture.registered=$true }
function Start-ScheduledTask { param($TaskName) $global:buildTaskFixture.starts++ }
try {
    $scriptPath=Join-Path $fixtureRoot 'argument fixture.ps1'
    $logPath=Join-Path $fixtureRoot 'result.log'
    [IO.File]::WriteAllText($scriptPath, 'param([string]$Value,[switch]$Enabled) if($Value -eq "fail") {throw "intentional fixture failure"}; Write-Output ($Value + "|" + $Enabled)')
    $value="apostrophe ' and " + [char]0x2211
    $helper=Join-Path $PSScriptRoot 'start-windows-build-task.ps1'
    & $helper -TaskName 'VSCodeRestoration-Fixture' -Script $scriptPath -Parameters @{Value=$value; Enabled=$true} -Log $logPath | Out-Null
    if($global:buildTaskFixture.identity -ne [Security.Principal.WindowsIdentity]::GetCurrent().Name) {throw 'Wrong task identity'}
    if($global:buildTaskFixture.logonType -ne 'S4U') {
        throw 'Background build/copy task must use a non-interactive desktop, not merely a hidden console'
    }
    if($global:buildTaskFixture.arguments -notmatch '(?i)(?:^|\s)-WindowStyle\s+Hidden(?:\s|$)') {
        throw 'Background build/copy task must not create a visible elevated console on the GUI desktop'
    }
    $encoded=($global:buildTaskFixture.arguments -split ' ')[-1]
    & "$env:WINDIR\System32\WindowsPowerShell\v1.0\powershell.exe" -NoProfile -ExecutionPolicy Bypass -EncodedCommand $encoded
    if($LASTEXITCODE -ne 0 -or (Get-Content -LiteralPath $logPath -Raw).Trim() -ne ($value+'|True')) {throw 'Named arguments/switch/Unicode were not preserved'}
    $rejected=$false
    try { & $helper -TaskName 'VSCodeRestoration-Fixture' -Script $scriptPath -Log $logPath | Out-Null } catch { $rejected=$_.Exception.Message -like 'Task already exists*' }
    if(!$rejected -or $global:buildTaskFixture.starts -ne 1) {throw 'Existing task was not rejected'}
    $global:buildTaskFixture.registered=$false
    & $helper -TaskName 'VSCodeRestoration-FailureFixture' -Script $scriptPath -Parameters @{Value='fail'} -Log $logPath | Out-Null
    $encoded=($global:buildTaskFixture.arguments -split ' ')[-1]
    & "$env:WINDIR\System32\WindowsPowerShell\v1.0\powershell.exe" -NoProfile -ExecutionPolicy Bypass -EncodedCommand $encoded
    if($LASTEXITCODE -ne 1 -or (Get-Content -LiteralPath $logPath -Raw) -notmatch 'intentional fixture failure') {throw 'Failure exit/log was not preserved'}
    Write-Output 'PASS: token identity, named parameters, Unicode, switch, duplicate refusal and failure propagation'
} finally {
    Remove-Item -LiteralPath $fixtureRoot -Recurse -Force
}
exit 0
