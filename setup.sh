#!/bin/bash

set -e

echo "=========================================="
echo "Setup API LLM - FastAPI + Ollama"
echo "=========================================="
echo ""

# Cores para output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Verificar se Docker está instalado
if ! command -v docker &> /dev/null; then
    echo -e "${RED}❌ Docker não está instalado!${NC}"
    exit 1
fi

if ! command -v docker compose &> /dev/null; then
    echo -e "${RED}❌ Docker Compose não está instalado!${NC}"
    exit 1
fi

echo -e "${GREEN}✅ Docker e Docker Compose encontrados${NC}"
echo ""

# Criar .env se não existir
if [ ! -f .env ]; then
    echo -e "${YELLOW}📝 Criando arquivo .env...${NC}"
    cp .env.example .env
    echo -e "${GREEN}✅ Arquivo .env criado${NC}"
else
    echo -e "${GREEN}✅ Arquivo .env já existe${NC}"
fi
echo ""

# Iniciar containers
echo -e "${YELLOW}🚀 Iniciando containers...${NC}"
docker compose up -d

echo ""
echo -e "${YELLOW}⏳ Aguardando Ollama iniciar...${NC}"
sleep 5

# Verificar se Ollama está rodando
MAX_ATTEMPTS=12
ATTEMPT=0
while [ $ATTEMPT -lt $MAX_ATTEMPTS ]; do
    if curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
        echo -e "${GREEN}✅ Ollama está rodando!${NC}"
        break
    fi
    ATTEMPT=$((ATTEMPT + 1))
    echo -e "${YELLOW}   Tentativa $ATTEMPT/$MAX_ATTEMPTS...${NC}"
    sleep 5
done

if [ $ATTEMPT -eq $MAX_ATTEMPTS ]; then
    echo -e "${RED}❌ Ollama não respondeu após $MAX_ATTEMPTS tentativas${NC}"
    echo -e "${YELLOW}Verifique os logs: docker compose logs ollama${NC}"
    exit 1
fi

echo ""
echo -e "${YELLOW}📥 Baixando modelo Llama 3.1 8B...${NC}"
echo -e "${YELLOW}   (Isso pode levar alguns minutos - ~4.7GB)${NC}"
echo ""

docker exec -it ollama ollama pull llama3.1:8b

if [ $? -eq 0 ]; then
    echo ""
    echo -e "${GREEN}✅ Modelo baixado com sucesso!${NC}"
else
    echo ""
    echo -e "${RED}❌ Erro ao baixar o modelo${NC}"
    exit 1
fi

echo ""
echo -e "${YELLOW}⏳ Aguardando API iniciar...${NC}"
sleep 5

# Verificar se API está rodando
MAX_ATTEMPTS=6
ATTEMPT=0
while [ $ATTEMPT -lt $MAX_ATTEMPTS ]; do
    if curl -s http://localhost:8000/health > /dev/null 2>&1; then
        echo -e "${GREEN}✅ API está rodando!${NC}"
        break
    fi
    ATTEMPT=$((ATTEMPT + 1))
    echo -e "${YELLOW}   Tentativa $ATTEMPT/$MAX_ATTEMPTS...${NC}"
    sleep 5
done

echo ""
echo "=========================================="
echo -e "${GREEN}✅ Setup concluído com sucesso!${NC}"
echo "=========================================="
echo ""
echo "📡 Endpoints disponíveis:"
echo "   - Health: http://localhost:8000/health"
echo "   - Predict: http://localhost:8000/predict"
echo "   - Docs: http://localhost:8000/docs"
echo ""
echo "🧪 Testar API:"
echo '   curl http://localhost:8000/health'
echo ""
echo "📊 Ver logs:"
echo "   docker compose logs -f api"
echo ""
echo "🛑 Parar serviços:"
echo "   docker compose stop"
echo ""
