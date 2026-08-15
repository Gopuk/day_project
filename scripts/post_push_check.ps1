#!/usr/bin/env pwsh
# Runs `verify_push.ps1` then, if `gh` is available, downloads and parses the latest system-check artifact.
# Usage: run from repo root after `git push`.
$ErrorActionPreference = 'Stop'

Write-Output "Running push verification..."
& "${PSScriptRoot}\verify_push.ps1"

Write-Output "Checking for GitHub CLI (gh)..."
try {
    gh --version > $null 2>&1
    $hasGh = $true
} catch {
    $hasGh = $false
}

if (-not $hasGh) {
    Write-Output "gh CLI not found. To download artifacts automatically, install GitHub CLI:"
    Write-Output "  winget install --id GitHub.cli -e    # or https://cli.github.com/"
    Write-Output "After installing and authenticating (gh auth login), run ./scripts/fetch_system_check.ps1"
    exit 0
}

Write-Output "gh found — attempting to download and parse latest system-check artifact..."
& "${PSScriptRoot}\fetch_system_check.ps1"
