# Agentic Item Classifier 

Projeto de estudo e portfólio de classificação de produtos em lotes com FastAPI, LangChain, OpenAI e MCP. Uma API de catálogo independente gerencia as categorias no PostgreSQL.

## Executar com Docker

```bash
docker compose up --build
```

O Compose sobe a API de classificação, o servidor MCP, a API de catálogo e o PostgreSQL. Na primeira inicialização, o banco recebe as nove categorias originais e seus exemplos. O volume `postgres-data` guarda as categorias entre execuções.

Abra o Swagger do catálogo em <http://localhost:8002/docs> e use `GET /categories` para listar as categorias em ordem de ID. Para cadastrar, use `POST /categories` com um corpo como `{"id":"books","name":"Livros"}`. O cadastro devolve `201 Created` e aparece imediatamente na listagem e no MCP. Se o ID já existir, a API devolve `409 Conflict`.

Use `GET /categories/books` para consultar uma categoria, `PATCH /categories/books` com `{"name":"Livros e revistas"}` para editar o nome e `DELETE /categories/books` para excluí-la. A exclusão retorna `200 OK` com `{"message":"Categoria excluída com sucesso"}`. A categoria `other` é reservada para a classificação e sua exclusão retorna `409 Conflict`.

Na porta 8000 ficam a classificação em `POST /batch_item_classifier` e a verificação de saúde em `GET /health`. O Swagger do classificador fica em <http://localhost:8000/docs>.

Para rodar apenas o catálogo e o banco, use `docker compose up --build catalog-api`.

Para usar a rota de classificação, copie `.env.example` para `.env` e preencha `OPENAI_API_KEY`. A listagem e o cadastro de categorias funcionam sem essa chave.

## Arquitetura

```text
Classificação -> API de classificação -> ClassifierService -> Agente LangChain -> OpenAI
                                                |                    |
                                                +----> MCP <---------+
                                                        |
                                                        v
Cadastro e listagem ----------------------------> API de catálogo -> PostgreSQL
```

O serviço busca o catálogo MCP para validar a resposta e faz uma nova consulta caso o agente retorne uma categoria ausente da primeira leitura. O agente recebe as ferramentas via `langchain-mcp-adapters` e deve consultá-las antes de produzir a saída estruturada.
O MCP lê as categorias por HTTP na API de catálogo. Essa API é a única que se conecta ao PostgreSQL.

## Executar localmente no Windows

Pré-requisito: Python 3.11+ instalado e disponível como `python`.

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -e ".[dev]"
Copy-Item .env.example .env
```

Preencha `OPENAI_API_KEY` em `.env` para classificar. No CMD, ative com `.venv\Scripts\activate.bat`. Antes de iniciar os processos Python, suba o banco com `docker compose up -d --wait postgres` ou configure um PostgreSQL local seguindo o guia de desenvolvimento.

Terminal 1:

```powershell
uvicorn app.catalog_api:app --reload --host 127.0.0.1 --port 8002
```

Terminal 2:

```powershell
python -m app.mcp.server
```

Terminal 3:

```powershell
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Abra <http://localhost:8000/docs>. Os atalhos opcionais são `./scripts/run_mcp.ps1` e `./scripts/run_api.ps1`; os comandos Python acima não dependem de política de execução do PowerShell.

Exemplo:

```powershell
Invoke-RestMethod -Method Post http://localhost:8000/batch_item_classifier -ContentType 'application/json' -Body '{"items":[{"id":"123","description":"Smartphone Samsung Galaxy S24 256GB"},{"id":"456","description":"Arroz branco tipo 1 pacote 5kg"}]}'
```

## Testes e qualidade

```powershell
python -m pytest
ruff check .
mypy app
```

`make test` e `make lint` são somente atalhos opcionais para quem usa Make.

## Pipeline de CI/CD

O [workflow do GitHub Actions](.github/workflows/ci-cd.yml) roda em pull requests e pushes para `main` e pode ser iniciado manualmente pela aba **Actions**.

1. **Teste** executa pytest, Ruff e mypy.
2. **Build** gera uma imagem Docker identificada pelo SHA do commit e a disponibiliza como artefato do workflow.
3. **Deploy** usa essa imagem para subir a stack com Docker Compose em um ambiente temporário no runner. O job verifica a saúde das APIs, cadastra e lista uma categoria e confirma que ela aparece via MCP. Ao final, remove a stack e o banco desse teste.

O pipeline roda sem chave da OpenAI e cobre a integração do catálogo e do MCP. A classificação com a OpenAI pode ser exercitada no ambiente local com uma chave configurada.

## Kubernetes

Os manifestos estão em `deploy/k8s/` e são aplicados com `kubectl apply -k .` na raiz. O [guia de Kubernetes](docs/kubernetes.md) mostra como preparar a imagem e os Secrets, subir o cluster com Kind e acessar as duas APIs.

## Nomad

O job em `deploy/nomad/agentic-item-classifier.nomad.hcl` executa os quatro componentes no Nomad. O [guia de deploy no Nomad](docs/nomad.md) mostra como configurar o cliente, o volume e as credenciais.

## Documentação

- [Arquitetura](docs/architecture.md), [desenvolvimento local](docs/local-development.md), [Docker](docs/docker.md)
- [LangChain](docs/langchain.md), [MCP](docs/mcp.md), [batching assíncrono](docs/async-batching.md), [structured output](docs/structured-output.md)
- [testes](docs/testing.md), [segurança](docs/security.md), [troubleshooting](docs/troubleshooting.md)
- [guia de entrevista](docs/interview-guide.md), [evolução](docs/evolution.md), [avaliação](docs/evaluation.md), [plano de commits](docs/commit-plan.md)
- [ADRs](docs/adr/)

Comece pelo [STUDY_GUIDE.md](STUDY_GUIDE.md).
