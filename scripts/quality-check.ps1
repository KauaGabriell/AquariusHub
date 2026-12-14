$ErrorActionPreference = 'Stop'
$repositoryRoot = $PSScriptRoot

Write-Host '== Backend quality checks =='
Push-Location (Join-Path $repositoryRoot 'backend')
try {
    uv sync --locked --all-groups
    if ($LASTEXITCODE -ne 0) { throw 'Falha ao instalar dependências do backend.' }
    uv run ruff check .
    if ($LASTEXITCODE -ne 0) { throw 'Ruff encontrou problemas.' }
    uv run ruff format --check .
    if ($LASTEXITCODE -ne 0) { throw 'Ruff format encontrou arquivos fora do padrão.' }
    uv run pytest -q
    if ($LASTEXITCODE -ne 0) { throw 'Testes do backend falharam.' }
}
finally {
    Pop-Location
}

Write-Host '== Frontend quality checks =='
Push-Location (Join-Path $repositoryRoot 'frontend')
try {
    npm ci
    if ($LASTEXITCODE -ne 0) { throw 'Falha ao instalar dependências do frontend.' }
    npm run check:ci
    if ($LASTEXITCODE -ne 0) { throw 'Verificações do frontend falharam.' }
}
finally {
    Pop-Location
}

Write-Host '== PostgreSQL integration checks =='
& (Join-Path $repositoryRoot 'scripts/run-integration-check.ps1')
if ($LASTEXITCODE -ne 0) { throw 'Verificações de integração falharam.' }
