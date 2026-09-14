# Run the package verifier's real Windows filesystem tests, not mock results.
[CmdletBinding()]
param()
$ErrorActionPreference = 'Stop'
$python = Join-Path $env:LOCALAPPDATA 'vscode-terminal-restoration-insiders-test/tools/python-3.13.7-embed-amd64/python.exe'
if (!(Test-Path -LiteralPath $python -PathType Leaf)) { throw 'Qualified Windows Python is missing.' }
& $python (Join-Path $PSScriptRoot 'test-package-tree-manifest.py')
if ($LASTEXITCODE -ne 0) { throw "Package verifier tests failed: $LASTEXITCODE" }
