"""
Exemplo de uso da API localmente (sem Docker)

Para rodar:
1. Certifique-se de que o Ollama está rodando localmente
2. Configure as variáveis no .env
3. Execute: poetry run python example_usage.py
"""

import asyncio
import httpx


async def test_health():
    """Testa o endpoint /health"""
    async with httpx.AsyncClient() as client:
        response = await client.get("http://localhost:8000/health")
        print("Health Check:")
        print(response.json())
        print()


async def test_predict_simple():
    """Testa o endpoint /predict com uma mensagem simples"""
    async with httpx.AsyncClient(timeout=30.0) as client:
        payload = {
            "messages": [
                {"role": "user", "content": "Olá! Me explique o que é FastAPI em uma frase."}
            ],
            "temperature": 0.7,
            "max_tokens": 100
        }
        
        print("Enviando mensagem simples...")
        response = await client.post("http://localhost:8000/predict", json=payload)
        result = response.json()
        
        print(f"Resposta: {result['message']}")
        print(f"Tokens usados: {result.get('tokens_used', 'N/A')}")
        print()


async def test_predict_with_history():
    """Testa o endpoint /predict com histórico de conversa"""
    async with httpx.AsyncClient(timeout=30.0) as client:
        payload = {
            "messages": [
                {"role": "user", "content": "Qual é a capital do Brasil?"},
                {"role": "assistant", "content": "A capital do Brasil é Brasília."},
                {"role": "user", "content": "E quando foi fundada?"}
            ],
            "temperature": 0.7,
            "max_tokens": 150
        }
        
        print("Enviando conversa com histórico...")
        response = await client.post("http://localhost:8000/predict", json=payload)
        result = response.json()
        
        print(f"Resposta: {result['message']}")
        print(f"Tokens usados: {result.get('tokens_used', 'N/A')}")
        print()


async def main():
    print("=" * 60)
    print("Testando API LLM")
    print("=" * 60)
    print()
    
    try:
        await test_health()
        await test_predict_simple()
        await test_predict_with_history()
        
        print("✅ Todos os testes concluídos com sucesso!")
        
    except httpx.ConnectError:
        print("❌ Erro: Não foi possível conectar à API.")
        print("Certifique-se de que a API está rodando em http://localhost:8000")
    except Exception as e:
        print(f"❌ Erro: {e}")


if __name__ == "__main__":
    asyncio.run(main())
