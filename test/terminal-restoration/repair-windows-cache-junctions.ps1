# Copyright (c) Microsoft Corporation. All rights reserved.
# Licensed under the MIT License. See License.txt in the project root.
[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)][string]$Source,
    [Parameter(Mandatory=$true)][string]$FormerSource,
    [Parameter(Mandatory=$true)][string[]]$Links,
    [Parameter(Mandatory=$true)][string]$Receipt
)
$ErrorActionPreference = 'Stop'
$root = [IO.Path]::GetFullPath($Source).TrimEnd('\')
$former = [IO.Path]::GetFullPath($FormerSource).TrimEnd('\')
$receiptPath = [IO.Path]::GetFullPath($Receipt)
if ([IO.Path]::GetFileName($root) -ne 'src' -or $root -eq $former -or
    ((Get-Item -LiteralPath $root -Force).Attributes -band [IO.FileAttributes]::ReparsePoint)) {
    throw 'Require a physical src cache and a different explicit former source root.'
}
if (!$Links.Count -or (Test-Path -LiteralPath $receiptPath) -or
    !(Test-Path (Split-Path $receiptPath) -PathType Container) -or
    $receiptPath.StartsWith($root + '\', [StringComparison]::OrdinalIgnoreCase)) {
    throw 'Require explicit links and a fresh receipt outside the cache.'
}
$plan = @()
foreach ($relative in $Links) {
    if ($relative -notmatch '^[A-Za-z0-9_.@/-]+([\\][A-Za-z0-9_.@/-]+)*$' -or
        [IO.Path]::IsPathRooted($relative) -or ($relative -split '[\\/]') -contains '..') {
        throw "Invalid relative cache link: $relative"
    }
    $path = [IO.Path]::GetFullPath((Join-Path $root $relative))
    if ($plan.path -contains $path) { throw 'Duplicate cache link.' }
    $item = Get-Item -LiteralPath $path -Force
    if ($item.LinkType -ne 'Junction' -or @($item.Target).Count -ne 1) {
        throw "Expected one directory junction: $relative"
    }
    $oldTarget = [IO.Path]::GetFullPath([string]$item.Target[0]).TrimEnd('\')
    if (!$oldTarget.StartsWith($former + '\', [StringComparison]::OrdinalIgnoreCase) -or
        (Test-Path -LiteralPath $oldTarget)) {
        throw "Junction must be broken and point inside the declared former source: $relative"
    }
    $suffix = $oldTarget.Substring($former.Length + 1)
    $newTarget = [IO.Path]::GetFullPath((Join-Path $root $suffix))
    if (!(Test-Path -LiteralPath $newTarget -PathType Container)) {
        throw "Replacement target is missing: $newTarget"
    }
    # Reject indirect/outbound ancestors for both the junction and its new target.
    foreach ($start in @((Split-Path $path), $newTarget)) {
        for ($parent = $start; $parent -ne $root; $parent = Split-Path $parent) {
            if (!$parent.StartsWith($root + '\', [StringComparison]::OrdinalIgnoreCase) -or
                ((Get-Item -LiteralPath $parent -Force).Attributes -band [IO.FileAttributes]::ReparsePoint)) {
                throw "Replacement must stay inside physical cache directories: $relative"
            }
        }
    }
    $plan += [pscustomobject]@{path=$path; oldTarget=$oldTarget; newTarget=$newTarget; applied=$false}
}
function Save-Receipt {
    [IO.File]::WriteAllText($receiptPath, (@{source=$root; formerSource=$former; links=$plan} |
        ConvertTo-Json -Depth 5), [Text.UTF8Encoding]::new($false))
}
# Record recovery targets before modifying any link. Never recursively remove
# a junction: Directory.Delete(path) removes only the directory link itself.
Save-Receipt
foreach ($entry in $plan) {
    $current = Get-Item -LiteralPath $entry.path -Force
    if ($current.LinkType -ne 'Junction' -or [string]$current.Target[0] -ne $entry.oldTarget) {
        throw 'Cache junction changed after validation; inspect the receipt.'
    }
    [IO.Directory]::Delete($entry.path)
    try {
        New-Item -ItemType Junction -Path $entry.path -Target $entry.newTarget | Out-Null
        $entry.applied = $true
        Save-Receipt
    } catch {
        # Keep the recorded original target even if Windows refuses to recreate
        # a dangling link. Do not touch either target's files during recovery.
        Save-Receipt
        throw
    }
}
Write-Output "PASS: repaired $($plan.Count) declared broken cache junctions; receipt: $receiptPath"
exit 0
