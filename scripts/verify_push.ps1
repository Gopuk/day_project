#!/usr/bin/env pwsh
# Verifies that the local HEAD commit matches the remote origin HEAD.
# Usage: run from the repo root: ./scripts/verify_push.ps1
$ErrorActionPreference = 'Stop'

Write-Output "Checking local HEAD..."
$local = (git rev-parse HEAD).Trim()
if (-not $local) { Write-Error "Failed to read local HEAD"; exit 1 }

Write-Output "Fetching remote refs (shallow)..."
git fetch origin --depth=1 2>$null

Write-Output "Reading remote HEAD..."
$remoteLine = git ls-remote origin HEAD 2>$null
if (-not $remoteLine) {
    $remoteLine = git ls-remote origin refs/heads/main 2>$null
}
if (-not $remoteLine) { Write-Error "Failed to read remote HEAD from origin"; exit 2 }

$remote = $remoteLine.Split("`t")[0].Trim()

Write-Output "Local HEAD : $local"
Write-Output "Remote HEAD: $remote"

if ($local -eq $remote) {
    Write-Output "OK: pushed — local and remote match ($local)"
    exit 0
} else {
    Write-Output "Mismatch: local $local != remote $remote"
    exit 3
}
