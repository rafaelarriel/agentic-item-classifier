# Deploy no Kubernetes

Os manifestos em `deploy/k8s/` criam um namespace e quatro Deployments com Services internos. As APIs de classificação e catálogo usam as portas 8000 e 8002. O MCP usa a porta 8001 e consulta a API de catálogo pelo DNS do cluster. A API de catálogo é a única aplicação que recebe as credenciais do PostgreSQL.

O PostgreSQL usa um PVC de 1 GiB. O Kustomize gera um ConfigMap a partir de `db/init.sql`, o mesmo arquivo usado pelo Docker Compose. O PostgreSQL executa esse script quando inicializa um volume vazio.

## Executar com Kind

Com Docker, Kind, kubectl e OpenSSL disponíveis, execute na raiz do repositório.

```bash
kind create cluster --name agentic-classifier
docker build -t agentic-item-classifier:local .
kind load docker-image agentic-item-classifier:local --name agentic-classifier

kubectl --context kind-agentic-classifier apply -f deploy/k8s/namespace.yaml
kubectl --context kind-agentic-classifier -n agentic-item-classifier create secret generic \
  postgres-credentials --from-literal=password="$(openssl rand -hex 24)"

kubectl --context kind-agentic-classifier apply -k .
kubectl --context kind-agentic-classifier -n agentic-item-classifier \
  wait --for=condition=Available deployment --all --timeout=180s
kubectl --context kind-agentic-classifier -n agentic-item-classifier get pods,svc,pvc
```

Mantenha o Secret do PostgreSQL ao reaplicar os manifestos em um cluster com dados existentes. A senha é configurada pelo PostgreSQL durante a inicialização do volume.

## Acessar as APIs

Abra um terminal para cada encaminhamento de porta.

```bash
kubectl --context kind-agentic-classifier -n agentic-item-classifier \
  port-forward service/classifier-api 8000:8000
```

```bash
kubectl --context kind-agentic-classifier -n agentic-item-classifier \
  port-forward service/catalog-api 8002:8002
```

O Swagger do classificador fica em <http://localhost:8000/docs> e o do catálogo em <http://localhost:8002/docs>. O catálogo disponibiliza `GET /categories`, `POST /categories` e `GET /categories/{id}/examples`. Para classificar produtos, crie o Secret opcional a partir de uma variável `OPENAI_API_KEY` já preenchida no terminal e reinicie o Deployment.

```bash
kubectl --context kind-agentic-classifier -n agentic-item-classifier create secret generic \
  openai-credentials --from-literal=api-key="$OPENAI_API_KEY"
kubectl --context kind-agentic-classifier -n agentic-item-classifier \
  rollout restart deployment/classifier-api
```

## Imagem e armazenamento em outro cluster

Publique a imagem num registry acessível ao cluster e configure `newName` e `newTag` em `kustomization.yaml`. Os três Deployments da aplicação usam a mesma imagem. O PVC usa a StorageClass padrão do cluster. Em um cluster que exige uma classe explícita, informe `storageClassName` no PVC.
