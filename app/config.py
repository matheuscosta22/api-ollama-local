from pydantic_settings import BaseSettings
from typing import Literal


class Settings(BaseSettings):
    ollama_host: str = "http://ollama:11434"
    ollama_model: str = "llama3.1:8b"
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


settings = Settings()
