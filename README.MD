# AquariusHub

Aplicação em desenvolvimento para organizar atividades pessoais e compartilhadas. A proposta do produto inclui tarefas, lembretes, compromissos, hábitos e uma visão diária, com acesso por workspaces.

> **Status atual:** API com rota de health check e frontend React inicial. Os demais módulos descritos no PRD e no roadmap ainda não estão implementados.

## Stack atual

- Python 3.13+
- FastAPI
- Uvicorn
- pytest e FastAPI TestClient
- `uv` para dependências e ambiente do backend
- React, TypeScript, Vite, React Router e Tailwind CSS no frontend
- Node.js 20.19+ ou 22.12+

SQLAlchemy e Alembic já estão declarados como dependências, mas a conexão com banco e as migrações ainda não estão configuradas.

## Requisitos

- Python 3.13 ou superior
- [uv](https://docs.astral.sh/uv/)

## Instalação

No terminal, a partir da raiz do repositório:

```bash
cd backend
uv sync
```

`uv sync` cria/atualiza o ambiente virtual e instala as dependências registradas em `pyproject.toml` e `uv.lock`.

Copie o exemplo de configuração antes de iniciar a API:

```powershell
Copy-Item src/.env.example src/.env
```

## Executar a API

Ainda dentro de `backend/`:

```bash
uv run uvicorn src.main:app --reload
```

A API ficará disponível em `http://127.0.0.1:8000`. O modo `--reload` reinicia o servidor quando os arquivos mudam; use apenas durante o desenvolvimento.

### Rotas disponíveis

| Método | Caminho | Resultado |
|---|---|---|
| `GET` | `/health` | `200 OK` e `{"status":200,"message":"API OK!"}` |

Exemplo de chamada:

```bash
curl http://127.0.0.1:8000/health
```

Documentação interativa gerada pelo FastAPI:

- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`

## Testes

Execute na pasta `backend/`:

```bash
uv run pytest -q
```

O teste atual valida o status HTTP e o JSON retornado por `GET /health`, usando `TestClient`.

## Frontend

Instale e execute a aplicação em outro terminal, a partir da raiz do repositório:

```powershell
cd frontend
Copy-Item .env.example .env
npm install
npm run dev
```

O Vite disponibiliza o web app em `http://localhost:5173`. A Home consulta `GET /health` e exibe o estado da API. O fluxo de sessão ainda não está implementado.

## Estrutura do repositório

```text
.
├── backend/
│   ├── src/
│   │   ├── main.py       # Aplicação FastAPI e rota health
│   │   └── worker.py     # Ponto reservado para o worker; ainda sem implementação
│   ├── tests/
│   │   └── test_health.py
│   ├── pyproject.toml
│   └── uv.lock
├── frontend/
│   ├── src/
│   │   ├── api/           # Cliente HTTP e tipos gerados do OpenAPI
│   │   ├── components/    # Componentes compartilhados
│   │   ├── layouts/       # Estrutura comum das páginas
│   │   ├── pages/         # Páginas
│   │   ├── App.tsx        # Rotas
│   │   └── main.tsx       # Entrada do React Router
│   ├── package.json
│   └── vite.config.ts
├── docs/
│   ├── ARQUITETURA.md
│   ├── DER.md
│   ├── PRD.md
│   └── PRD-TASK-ROADMAP.md
└── README.MD
```

## Documentação do produto

Os documentos em `docs/` registram a proposta e o planejamento, não funcionalidades já disponíveis:

- [PRD](docs/PRD.md): requisitos e escopo planejado.
- [Arquitetura](docs/ARQUITETURA.md): decisões arquiteturais propostas.
- [DER](docs/DER.md): modelo lógico proposto; não é esquema aplicado ao banco.
- [Roadmap](docs/PRD-TASK-ROADMAP.md): etapas planejadas para implementação.
