# Deploy no Nomad

O job `deploy/nomad/agentic-item-classifier.nomad.hcl` executa o classificador, o MCP, a API de catálogo e o PostgreSQL em uma única alocação. As duas APIs publicam as portas 8000 e 8002 no cliente Nomad e usam health checks registrados no próprio Nomad. O MCP e o PostgreSQL escutam no loopback da alocação. O MCP consulta o catálogo por HTTP, e a API de catálogo é a única aplicação que recebe a senha do banco.

O PostgreSQL usa o volume do cliente `agentic-postgres`. Na primeira inicialização, ele aplica o mesmo `db/init.sql` usado pelo Compose e pelo Kubernetes. O volume guarda as categorias quando a alocação é recriada no mesmo cliente.

## Executar localmente

Use um cliente Linux com Nomad, Docker e os [plugins CNI](https://developer.hashicorp.com/nomad/docs/networking/cni) instalados em `/opt/cni/bin`. A partir da raiz do repositório, prepare o volume e inicie o agente de desenvolvimento em um terminal.

```bash
sudo mkdir -p /var/lib/nomad/agentic-postgres
sudo nomad agent -dev -config=deploy/nomad/client.example.hcl
```

Em outro terminal, também na raiz, construa a imagem e configure a senha do PostgreSQL em uma variável do Nomad. Use a mesma senha ao reaproveitar um volume já inicializado.

```bash
docker build -t agentic-item-classifier:local .

read -rsp 'Senha do PostgreSQL: ' NOMAD_POSTGRES_PASSWORD
printf '\n'
printf '%s' "$NOMAD_POSTGRES_PASSWORD" | nomad var put -out=none \
  nomad/jobs/agentic-item-classifier/stack postgres_password=-
unset NOMAD_POSTGRES_PASSWORD

nomad job validate deploy/nomad/agentic-item-classifier.nomad.hcl
nomad job run deploy/nomad/agentic-item-classifier.nomad.hcl
nomad job status agentic-item-classifier
```

No cliente local, acesse o [Swagger do classificador](http://localhost:8000/docs) e o [Swagger do catálogo](http://localhost:8002/docs). Se as portas estiverem em uso pelo Docker Compose, pare essa stack ou passe `-var="classifier_port=18000" -var="catalog_port=18002"` antes do caminho do arquivo no comando `nomad job run`.

Para usar a classificação, grave a chave da OpenAI na variável do classificador. A partir de uma variável de ambiente `OPENAI_API_KEY` já preenchida no terminal, execute o comando abaixo. O template do Nomad recarrega a configuração do classificador.

```bash
printf '%s' "$OPENAI_API_KEY" | nomad var put -out=none \
  nomad/jobs/agentic-item-classifier/stack/classifier-api api_key=-
```

Para parar o job, use `nomad job stop agentic-item-classifier`. O diretório de dados do PostgreSQL permanece no cliente.

## Usar outro cluster

Configure o volume `agentic-postgres` no cliente que hospeda os dados. Publique a imagem em um registry acessível aos clientes e passe `-var="app_image=registry.exemplo/agentic-item-classifier:versao"` no `nomad job run`. Se necessário, informe o datacenter com `-var="datacenter=nome"`. Os caminhos das variáveis do Nomad são relativos ao namespace em que o job for implantado.
