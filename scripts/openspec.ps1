# Run OpenSpec CLI via Docker (no Node.js install required on host).
# Usage: .\scripts\openspec.ps1 list
#        .\scripts\openspec.ps1 validate --all
#        .\scripts\openspec.ps1 new change "my-change"

param(
    [Parameter(ValueFromRemainingArguments = $true)]
    [string[]]$Args
)

$ErrorActionPreference = "Stop"
$ProjectRoot = Split-Path $PSScriptRoot -Parent
$DockerPath = ($ProjectRoot -replace '\\', '/')

if ($Args.Count -eq 0) {
    $Args = @("--help")
}

$cmd = "npm install -g @fission-ai/openspec@latest >/dev/null 2>&1 && openspec $($Args -join ' ')"

docker run --rm `
    -v "${DockerPath}:/app" `
    -w /app `
    node:22-alpine `
    sh -c $cmd
