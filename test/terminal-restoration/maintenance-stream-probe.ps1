$ErrorActionPreference = 'Stop'
[Console]::Out.WriteLine('windows-probe-stdout')
[Console]::Error.WriteLine('windows-probe-stderr')
[Console]::Out.WriteLine($env:COMPUTERNAME)
