#!/usr/bin/env pwsh
# Verifies that the local HEAD commit matches the remote origin HEAD.
# Usage: run from the repo root: ./scripts/verify_push.ps1
$ErrorActionPreference = 'Stop'

Write-Output "Checking local HEAD..."
$local = (git rev-parse HEAD).Trim()
if (-not $local) {
    Write-Error "Failed to read local HEAD"
    exit 1
}

Write-Output "Fetching remote refs (shallow)..."
try {
    git fetch origin --depth=1 2>$null
}
catch {
    # ignore fetch errors
}

Write-Output "Reading remote HEAD..."
$remote = $null
try {
    $lsRemoteHead = git ls-remote origin HEAD 2>$null
    if ($lsRemoteHead) {
        $remote = ($lsRemoteHead | Select-Object -First 1).Split()[0]
    }
}
catch {
    $remote = $null
}

if (-not $remote) {
    try {
        $lsRemoteMain = git ls-remote origin refs/heads/main 2>$null
        if ($lsRemoteMain) {
            $remote = ($lsRemoteMain | Select-Object -First 1).Split()[0]
        }
    }
    catch {
        $remote = $null
    }
}

if (-not $remote) {
    Write-Error "Failed to read remote HEAD from origin (repo may not exist)"
    exit 2
}

Write-Output "Local HEAD : $local"
Write-Output "Remote HEAD: $remote"

if ($local -eq $remote) {
    Write-Output "OK: pushed - local and remote match ($local)"
    exit 0
}
else {
    Write-Output "Mismatch: local $local != remote $remote"
    exit 3
}
