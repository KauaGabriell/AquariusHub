# AquariusHub

Aplicação em desenvolvimento para organizar atividades pessoais e compartilhadas. Hoje o projeto tem uma API FastAPI com health check, frontend React inicial e modelos SQLAlchemy de usuários, workspaces e membros.

## Requisitos

- Python 3.13+ e [uv](https://docs.astral.sh/uv/)
- Node.js 20.19+ ou 22.12+
- Docker Desktop ou Docker Engine com Docker Compose

## Executar localmente

No PowerShell, na raiz do repositório, crie os três arquivos de ambiente e inicie o PostgreSQL:

```powershell
Copy-Item .env.example .env
Copy-Item backend/src/.env.example backend/src/.env
Copy-Item frontend/.env.example frontend/.env
docker compose up -d postgres
```

Mantenha `DATABASE_URL` em `backend/src/.env` alinhada às variáveis do banco principal em `.env`.

Em um terminal, inicie a API:

```powershell
cd backend
uv sync
uv run alembic upgrade head
uv run fastapi dev src/main.py
```

### Migrações

Após alterar os models, em `backend/`, gere a migration e revise `migrations/versions/` antes de aplicá-la:

```powershell
uv run alembic revision --autogenerate -m "descricao"
uv run alembic upgrade head
```

Em outro terminal, inicie o frontend:

```powershell
cd frontend
npm install
npm run dev
```

Frontend: `http://localhost:5173` · API: `http://localhost:8000` · Docs da API: `http://localhost:8000/docs`

> [!WARNING]
> A imagem Bitnami Legacy do PostgreSQL está fixada para uso local temporário e não recebe atualizações.

## Verificações automatizadas

Para executar o gate completo no PowerShell, na raiz do repositório:

```powershell
Copy-Item .env.example .env # somente na primeira execução local
./scripts/quality-check.ps1
```

O script sincroniza as dependências travadas, roda Ruff (`check` e `format --check`), pytest, Biome, build e testes do frontend e, por fim, executa os testes de integração PostgreSQL. Qualquer etapa com falha interrompe o gate e retorna erro.

No Linux/macOS ou CI, com as variáveis `POSTGRES_TEST_USER`, `POSTGRES_TEST_PASSWORD` e `POSTGRES_TEST_DATABASE` disponíveis:

```bash
bash scripts/quality-check.sh
```

Para executar somente um grupo, use os comandos a partir de cada pasta:

```powershell
# backend/
uv sync --locked --all-groups
uv run ruff check .
uv run ruff format --check .
uv run pytest -q

# frontend/
npm ci
npm run check:ci
```

### Integração com PostgreSQL

O runner local lê as configurações de teste do ambiente ou de `.env`, escolhe uma porta livre e cria um projeto Docker Compose exclusivo para a execução. Ele aplica migrações antes dos testes e remove o container, rede e dados mesmo em caso de falha. `TEST_DATABASE_URL` aponta sempre para `aquariushub_test`; o script nunca usa a URL do banco de desenvolvimento como fallback.

Para rodar apenas essa parte:

```powershell
./scripts/run-integration-check.ps1
```

O workflow obrigatório em `.github/workflows/quality.yml` executa o mesmo gate em pushes para `main` e pull requests. Credenciais fornecidas ao CI são apenas para o banco efêmero de teste.
