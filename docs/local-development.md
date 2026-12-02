# Desenvolvimento local

## Windows (suportado oficialmente)

Instale Python 3.11+ pelo instalador oficial e marque a opção para adicioná-lo ao PATH. Em PowerShell, na raiz:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -e ".[dev]"
Copy-Item .env.example .env
```

Preencha `OPENAI_API_KEY` no `.env` para classificar. No CMD, a ativação é `.venv\Scripts\activate.bat`.

Suba somente o banco com `docker compose up -d --wait postgres`. Para usar um PostgreSQL instalado localmente, crie o banco e o usuário, ajuste as variáveis `POSTGRES_*` em `.env` e aplique `db/init.sql` ao banco escolhido usando `psql -v ON_ERROR_STOP=1 -f db/init.sql` com os parâmetros de conexão correspondentes.

Abra um terminal ativado para cada processo.

1. Catálogo com `uvicorn app.catalog_api:app --reload --host 127.0.0.1 --port 8002`.
2. MCP com `python -m app.mcp.server`.
3. Classificador com `uvicorn app.main:app --reload --host 127.0.0.1 --port 8000`.

O Swagger do catálogo está em `http://localhost:8002/docs`. Acesse `http://localhost:8000/docs` para classificar. Se o catálogo rodar em outro endereço, ajuste `CATALOG_API_URL` no `.env`.

`run_*.ps1` são atalhos opcionais. Caso `Activate.ps1` seja bloqueado, use CMD ou execute `.venv\Scripts\python.exe -m pip install -e ".[dev]"` e `.venv\Scripts\python.exe -m uvicorn app.main:app --reload`; não é necessário alterar política global.

Finalize os processos com `Ctrl+C` em cada terminal.

## Linux/macOS

Troque a ativação por `source .venv/bin/activate`; os demais comandos Python são iguais.
