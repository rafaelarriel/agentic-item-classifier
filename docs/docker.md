# Docker

O Compose executa as APIs e o MCP a partir do mesmo Dockerfile e inclui o PostgreSQL:

```text
Host
 ├─ :8000 -> classifier-api
 ├─ :8001 -> mcp-server
 ├─ :8002 -> catalog-api
 └─ 127.0.0.1:5432 -> postgres
```

Execute `docker compose up --build`. A API de classificação consulta o MCP em `http://mcp-server:8001/mcp`. O MCP consulta `http://catalog-api:8002` por HTTP. A API de catálogo acessa `postgres:5432` por uma rede do Compose compartilhada somente com o banco. A porta publicada do banco é local. Se ela estiver ocupada, configure `POSTGRES_PORT` em `.env` para escolher outra porta no host.

O PostgreSQL aplica `db/init.sql` quando cria o volume pela primeira vez. `docker compose down` para os serviços e preserva o volume. `docker compose down -v` apaga também as categorias cadastradas.

Configure `OPENAI_API_KEY` para classificar produtos. Para listar e cadastrar categorias com a API de classificação e o MCP desligados, execute `docker compose up --build catalog-api` e acesse o Swagger em `http://localhost:8002/docs`.
