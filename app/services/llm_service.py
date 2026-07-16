import httpx
from typing import List, Dict, Any
from app.models import ChatMessage
from app.utils.logging_config import get_logger
from app.config import settings

logger = get_logger(__name__)


class OllamaService:
    def __init__(self, host: str = None, model: str = None):
        self.host = host or settings.ollama_host
        self.model = model or settings.ollama_model
        self.timeout = 120.0
        
    async def check_health(self) -> Dict[str, Any]:
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                response = await client.get(f"{self.host}/api/tags")
                response.raise_for_status()
                data = response.json()
                
                models = data.get("models", [])
                model_names = [m.get("name") for m in models]
                
                if self.model in model_names:
                    return {
                        "status": "connected",
                        "model_available": True,
                        "models": model_names
                    }
                else:
                    return {
                        "status": "connected",
                        "model_available": False,
                        "models": model_names,
                        "error": f"Model {self.model} not found"
                    }
        except Exception as e:
            logger.error(f"Ollama health check failed: {str(e)}")
            return {
                "status": "disconnected",
                "error": str(e)
            }
    
    async def chat(
        self,
        messages: List[ChatMessage],
        temperature: float = 0.7,
        max_tokens: int = 500
    ) -> Dict[str, Any]:
        try:
            formatted_messages = [
                {"role": msg.role, "content": msg.content}
                for msg in messages
            ]
            
            payload = {
                "model": self.model,
                "messages": formatted_messages,
                "stream": False,
                "options": {
                    "temperature": temperature,
                    "num_predict": max_tokens
                }
            }
            
            logger.info(f"Sending chat request to Ollama", extra={
                "model": self.model,
                "num_messages": len(messages),
                "temperature": temperature,
                "max_tokens": max_tokens
            })
            
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    f"{self.host}/api/chat",
                    json=payload
                )
                response.raise_for_status()
                data = response.json()
                
                assistant_message = data.get("message", {}).get("content", "")
                eval_count = data.get("eval_count", 0)
                
                logger.info(f"Received response from Ollama", extra={
                    "tokens_generated": eval_count,
                    "response_length": len(assistant_message)
                })
                
                return {
                    "message": assistant_message,
                    "tokens_used": eval_count,
                    "model": self.model
                }
                
        except httpx.TimeoutException as e:
            logger.error(f"Ollama request timeout: {str(e)}")
            raise Exception("Request to LLM timed out")
        except httpx.HTTPStatusError as e:
            logger.error(f"Ollama HTTP error: {str(e)}")
            raise Exception(f"LLM service error: {e.response.status_code}")
        except Exception as e:
            logger.error(f"Unexpected error in chat: {str(e)}")
            raise Exception(f"Failed to get response from LLM: {str(e)}")
