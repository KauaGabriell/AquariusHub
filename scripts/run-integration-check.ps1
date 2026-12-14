$ErrorActionPreference = 'Stop'
$repositoryRoot = Split-Path -Parent $PSScriptRoot
Push-Location (Join-Path $repositoryRoot 'backend')
try {
    uv run --locked --all-groups python scripts/run_integration_check.py
    if ($LASTEXITCODE -ne 0) { throw 'Verificações de integração falharam.' }
}
finally {
    Pop-Location
}
