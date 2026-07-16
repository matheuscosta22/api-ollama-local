# 🚀 Guia Rápido - API LLM

## Setup em 3 passos

### 1️⃣ Execute o script de setup
```bash
./setup.sh
```

### 2️⃣ Teste a API
```bash
curl http://localhost:8000/health
```

### 3️⃣ Faça sua primeira requisição
```bash
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{
    "messages": [
      {"role": "user", "content": "Olá! Me explique o que é FastAPI em uma frase."}
    ]
  }'
```

## ✅ Tudo funcionando?

Você deve ver:
- ✅ Ollama rodando na porta 11434
- ✅ API rodando na porta 8000
- ✅ Modelo llama3.1:8b baixado
- ✅ Health check retornando "healthy"

## 📚 Próximos passos

- Acesse a documentação interativa: http://localhost:8000/docs
- Veja exemplos de uso: `python example_usage.py`
- Leia o README completo: `README.md`

## ⚠️ Problemas?

### Container "unhealthy"?
**Normal na primeira execução!** Apenas execute:
```bash
docker exec -it ollama ollama pull llama3.1:8b
```

### Ver logs
```bash
docker-compose logs -f
```

### Reiniciar
```bash
docker-compose restart
```

## 🛑 Parar serviços
```bash
docker-compose stop
```

## 🗑️ Remover tudo
```bash
docker-compose down -v
```
