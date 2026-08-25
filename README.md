# MoneyTracker

API para organização financeira pessoal, com registro de receitas, despesas e categorias.

## Primeira entrega

- API REST com FastAPI;
- documentação automática em Swagger e ReDoc;
- cadastro e consulta de categorias;
- cadastro e consulta de lançamentos financeiros;
- SQLite para desenvolvimento local;
- PostgreSQL disponível via Docker Compose;
- migrations com Alembic;
- testes automatizados e integração contínua no GitHub Actions.

## Executar localmente

Requisitos: Python 3.12 ou superior.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env
alembic upgrade head
uvicorn app.main:app --reload
```

No Windows PowerShell, ative o ambiente com:

```powershell
.venv\Scripts\Activate.ps1
```

Acesse:

- Swagger: <http://localhost:8000/docs>
- ReDoc: <http://localhost:8000/redoc>
- Health check: <http://localhost:8000/api/v1/health>

## Executar com Docker

```bash
docker compose up --build
```

## Endpoints iniciais

| Método | Endpoint | Finalidade |
|---|---|---|
| `GET` | `/api/v1/health` | Verificar a disponibilidade da API |
| `POST` | `/api/v1/categories` | Cadastrar uma categoria |
| `GET` | `/api/v1/categories` | Listar categorias |
| `POST` | `/api/v1/transactions` | Cadastrar uma receita ou despesa |
| `GET` | `/api/v1/transactions` | Listar lançamentos |

## Próximos passos

1. Completar edição e exclusão de categorias e lançamentos.
2. Implementar recorrências diárias, semanais e mensais.
3. Permitir exceções de recorrência por dia da semana.
4. Adicionar usuários e autenticação.
5. Criar resumos por período, categoria e projeção mensal.
6. Disponibilizar importação e exportação CSV.

