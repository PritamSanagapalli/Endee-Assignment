from typing import Optional
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    # API Keys
    OPENAI_API_KEY: Optional[str] = None
    ANTHROPIC_API_KEY: Optional[str] = None
    GOOGLE_API_KEY: Optional[str] = None
    
    # Providers (openai, anthropic, google, ollama, local)
    AI_PROVIDER: str = "ollama" 
    EMBEDDING_PROVIDER: str = "local"

    # Endee Settings
    ENDEE_URL: str = "http://localhost:8080/api/v1"
    ENDEE_INDEX_NAME: str = "research_papers"
    
    # Model Names
    EMBEDDING_MODEL: str = "all-MiniLM-L6-v2"
    LLM_MODEL: str = "llama3.2"
    
    # Ollama Settings
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
