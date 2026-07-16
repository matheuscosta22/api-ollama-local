# API LLM - FastAPI + Ollama

API FastAPI servindo o modelo Llama 3.1 8B via Ollama, com logging estruturado em JSON e health checks.

## 🚀 Características

- ✅ FastAPI com endpoints `/health` e `/predict`
- ✅ LLM Llama 3.1 8B via Ollama
- ✅ Chat com suporte a histórico de mensagens
- ✅ Logging estruturado em JSON
- ✅ Docker + Docker Compose
- ✅ Health checks nativos
- ✅ Gerenciamento de dependências com Poetry
- ✅ Configuração com Pydantic Settings (type-safe)

## 📋 Pré-requisitos

- Docker e Docker Compose instalados
- Poetry (opcional, apenas para desenvolvimento local)
- Pelo menos 8GB de RAM disponível (para o modelo Llama 3.1 8B)

## 🛠️ Setup e Execução

### Opção 1: Setup Automático (Recomendado)

Execute o script de setup que faz tudo automaticamente:

```bash
./setup.sh
```

O script irá:
- ✅ Criar arquivo `.env`
- ✅ Iniciar containers Docker
- ✅ Baixar modelo Llama 3.1 8B (~4.7GB)
- ✅ Verificar se tudo está funcionando

### Opção 2: Setup Manual

#### 1. Configure o ambiente

```bash
cp .env.example .env
```

#### 2. Inicie os containers

```bash
docker-compose up -d
```

#### 3. Baixe o modelo Llama 3.1 8B

```bash
docker exec -it ollama ollama pull llama3.1:8b
```

**Nota:** O download pode levar alguns minutos (~4.7GB).

### 4. Verifique o status

```bash
curl http://localhost:8000/health
```

Resposta esperada:
```json
{
  "status": "healthy",
  "ollama_status": "connected",
  "model": "llama3.1:8b",
  "timestamp": "2026-07-14T22:00:00Z"
}
```

## 📡 Endpoints

### GET `/health`

Verifica o status da API e conexão com Ollama.

```bash
curl http://localhost:8000/health
```

### POST `/predict`

Envia mensagens para o LLM e recebe a resposta.

**Exemplo simples:**
```bash
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{
    "messages": [
      {"role": "user", "content": "Olá! Como você está?"}
    ]
  }'
```

**Exemplo com histórico:**
```bash
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{
    "messages": [
      {"role": "user", "content": "Qual é a capital do Brasil?"},
      {"role": "assistant", "content": "A capital do Brasil é Brasília."},
      {"role": "user", "content": "E qual é a população?"}
    ],
    "temperature": 0.7,
    "max_tokens": 500
  }'
```

**Parâmetros:**
- `messages` (obrigatório): Lista de mensagens com `role` (user/assistant/system) e `content`
- `temperature` (opcional): 0.0 a 2.0, padrão 0.7 (controla criatividade)
- `max_tokens` (opcional): 1 a 4096, padrão 500 (limite de tokens na resposta)

### GET `/`

Informações básicas da API.

```bash
curl http://localhost:8000/
```

### GET `/docs`

Documentação interativa (Swagger UI).

Acesse: http://localhost:8000/docs

## ⚙️ Configuração

A aplicação usa **Pydantic Settings** para gerenciar variáveis de ambiente de forma type-safe.

### Variáveis disponíveis (`.env`):

```bash
OLLAMA_HOST=http://ollama:11434    # URL do serviço Ollama
OLLAMA_MODEL=llama3.1:8b           # Modelo a ser usado
API_HOST=0.0.0.0                   # Host da API
API_PORT=8000                      # Porta da API
LOG_LEVEL=INFO                     # Nível de log (DEBUG, INFO, WARNING, ERROR, CRITICAL)
```

Todas as configurações têm valores padrão e são validadas pelo Pydantic. Veja `app/config.py` para mais detalhes.

## 🔧 Desenvolvimento Local com Poetry

### Instalar dependências

```bash
poetry install
```

### Ativar ambiente virtual

```bash
poetry shell
```

### Adicionar nova dependência

```bash
poetry add nome-do-pacote
```

### Rodar API localmente (sem Docker)

Certifique-se de que o Ollama está rodando localmente ou ajuste `OLLAMA_HOST` no `.env`:

```bash
poetry run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## 📊 Logs

A aplicação gera logs estruturados em JSON com os seguintes campos:

- `timestamp`: ISO 8601 timestamp
- `level`: Nível do log (INFO, ERROR, etc.)
- `logger`: Nome do logger
- `message`: Mensagem do log
- `request_id`: ID único da requisição
- Campos extras contextuais

**Visualizar logs:**

```bash
docker-compose logs -f api
```

**Exemplo de log:**
```json
{
  "timestamp": "2026-07-14T22:00:00Z",
  "level": "INFO",
  "logger": "app.main",
  "message": "Request completed",
  "request_id": "abc-123-def",
  "method": "POST",
  "path": "/predict",
  "status_code": 200
}
```

## 🐛 Troubleshooting

### Container Ollama está "unhealthy"

**Isso é normal na primeira execução!** O Ollama precisa:
1. Gerar chave SSH (primeira vez)
2. Ter pelo menos um modelo baixado

**Solução:**
```bash
# Verificar se Ollama está respondendo
curl http://localhost:11434/api/tags

# Baixar o modelo
docker exec -it ollama ollama pull llama3.1:8b

# Verificar modelos instalados
docker exec -it ollama ollama list
```

### Mensagem "Couldn't find id_ed25519"

**Isso é normal!** É apenas o Ollama gerando uma chave SSH na primeira execução. Não é um erro.

### Ollama não conecta

```bash
# Ver logs do Ollama
docker-compose logs ollama

# Verificar status
docker-compose ps

# Testar conexão direta
curl http://localhost:11434/api/tags
```

### API retorna erro 503 ou "degraded"

Significa que o modelo não está disponível:
```bash
# Baixar o modelo
docker exec -it ollama ollama pull llama3.1:8b

# Verificar health da API
curl http://localhost:8000/health
```

### Reiniciar tudo

```bash
docker-compose restart
```

### Rebuild completo

```bash
docker-compose down
docker-compose up -d --build
```

### Limpar tudo (remove modelo baixado)

```bash
docker-compose down -v
```

## 🔄 Comandos Úteis

```bash
# Ver status dos containers
docker-compose ps

# Ver logs em tempo real
docker-compose logs -f

# Parar serviços
docker-compose stop

# Reiniciar serviços
docker-compose restart

# Remover tudo
docker-compose down

# Rebuild da API
docker-compose up -d --build api

# Listar modelos no Ollama
docker exec -it ollama ollama list

# Acessar shell do container
docker exec -it api-llm bash
```

## 📝 Estrutura do Projeto

```
api-llm/
├── app/
│   ├── main.py              # FastAPI app principal
│   ├── models.py            # Modelos Pydantic (request/response)
│   ├── config.py            # Configurações (Pydantic Settings)
│   ├── services/
│   │   └── llm_service.py   # Integração com Ollama
│   └── utils/
│       └── logging_config.py # Logging JSON estruturado
├── docker-compose.yml        # Orquestração Docker
├── Dockerfile               # Container da API
├── pyproject.toml           # Configuração Poetry
├── poetry.lock              # Lock file de dependências
├── .env.example            # Exemplo de variáveis de ambiente
├── example_usage.py         # Script de exemplo de uso
└── README.md               # Este arquivo
```

## 🚀 Próximos Passos

- [ ] Adicionar autenticação (API keys)
- [ ] Implementar rate limiting
- [ ] Adicionar streaming de respostas
- [ ] Métricas com Prometheus
- [ ] Testes unitários e de integração
- [ ] CI/CD pipeline

## 📄 Licença

MIT
