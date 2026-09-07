param([string]$Wrapper = (Join-Path $PSScriptRoot 'start-windows-vm-stable-build.ps1'))
$ErrorActionPreference = 'Stop'
$testRoot = Join-Path ([IO.Path]::GetTempPath()) ('restoration-build-wrapper-' + [Guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $testRoot | Out-Null
$cases = @(
    @{name='copy-one'; body='param([string]$IntegrationCommit); & $env:ComSpec /d /c "exit 1"; $global:LASTEXITCODE=0; Write-Host "BUILD READY"'; expected=0},
    @{name='copy-seven'; body='param([string]$IntegrationCommit); & $env:ComSpec /d /c "exit 7"; $global:LASTEXITCODE=0; Write-Host "BUILD READY"'; expected=0},
    @{name='failure'; body='param([string]$IntegrationCommit); throw "Deliberate build failure"'; expected=1},
    @{name='exit-seven'; body='param([string]$IntegrationCommit); exit 7'; expected=7}
)
foreach ($case in $cases) {
    $script = Join-Path $testRoot ($case.name + '.ps1')
    Set-Content -Encoding ascii -LiteralPath $script -Value $case.body
    $logRoot = Join-Path $testRoot $case.name
    $arguments = @('-NoProfile', '-File', ('"{0}"' -f $Wrapper), '-IntegrationCommit', ('a' * 40), '-BuildScript', ('"{0}"' -f $script), '-LogRoot', ('"{0}"' -f $logRoot), '-Run')
    $process = Start-Process powershell.exe -ArgumentList $arguments -Wait -PassThru -NoNewWindow
    $actual = [int](Get-Content -LiteralPath (Join-Path $logRoot 'exit-code.txt') -Raw).Trim()
    if ($actual -ne $case.expected) { throw "Wrong child status for $($case.name): got $actual, expected $($case.expected)" }
    if (($process.ExitCode -eq 0) -ne ($case.expected -eq 0)) { throw "Wrapper success/failure does not match its child for $($case.name)" }
    Write-Host "PASS: $($case.name)"
}
Write-Host "PASS: Windows build-wrapper failure propagation; evidence: $testRoot"
exit 0
