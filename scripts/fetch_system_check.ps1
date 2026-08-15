#!/usr/bin/env pwsh
# Downloads latest "system-check-report" artifact and prints pipeline status
# Prereqs: `gh` authenticated, run from the repo root
$ErrorActionPreference = 'Stop'

Write-Output "Finding latest GitHub Actions run..."
$runId = gh run list --limit 1 --json id --jq '.[0].id'
if (-not $runId) { Write-Error "No GitHub Actions run found. Wait for Actions to start."; exit 1 }

Write-Output "Downloading artifact 'system-check-report' for run $runId into ./artifacts/..."
gh run download $runId -n system-check-report -D artifacts
if (-not (Test-Path artifacts\system-check.json)) { Write-Error "artifact system-check.json not found in artifacts/"; exit 1 }

Write-Output "Parsing artifact and printing pipeline status..."
python - <<'PY'
import json, os
p = os.path.join('artifacts', 'system-check.json')
with open(p, 'r', encoding='utf-8') as f:
    d = json.load(f)
pipeline = d.get('RAG', {}).get('pipeline') or d.get('pipeline') or d.get('Pipeline')
print(pipeline or 'Pipeline info not found')
PY
