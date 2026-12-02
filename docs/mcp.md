# MCP — Model Context Protocol

MCP padroniza como um cliente de IA descobre e invoca ferramentas. O servidor deste projeto expõe `list_categories`, `get_category`, `search_categories` e `get_category_examples` via Streamable HTTP em `/mcp`. Ele funciona no Windows e em containers sem subprocessos Unix.

O agente recebe tools por `langchain-mcp-adapters`; em paralelo, `CategoryCatalogClient` usa MCP para obter o catálogo e validar a saída. Portanto uma categoria inventada pelo LLM é rejeitada antes da resposta HTTP.

O MCP lê os dados por HTTP na API de catálogo configurada em `CATALOG_API_URL`. As ferramentas de listagem, busca e consulta por ID usam `GET /categories`. A ferramenta de exemplos usa `GET /categories/{id}/examples`. A API de catálogo gerencia o PostgreSQL e o MCP padroniza como os agentes usam essas consultas.
