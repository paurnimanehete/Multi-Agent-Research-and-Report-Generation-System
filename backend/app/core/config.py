from typing import List, Optional
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    PROJECT_NAME: str = "Multi-Agent Research System"
    API_V1_STR: str = "/api/v1"
    
    # API Keys
    TAVILY_API_KEY: str
    GEMINI_API_KEY: Optional[str] = None
    GOOGLE_API_KEY: Optional[str] = None
    GROQ_API_KEY: Optional[str] = None
    GROK_API_KEY: Optional[str] = None
    
    # LLM Configuration
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OLLAMA_MODEL: str = "llama3"
    PRIMARY_PROVIDER: str = "gemini"
    MODEL_NAME: str = "gemini-2.5-flash"
    GROQ_MODEL: str = "llama-3.3-70b-versatile"
    GROK_MODEL: str = "grok-2-1212"
    
    # Database Configuration
    CHROMA_DB_PATH: str = "./chroma_db"
    REDIS_URL: str = "redis://localhost:6379/0"
    
    # App Settings
    LOG_LEVEL: str = "INFO"
    
    model_config = SettingsConfigDict(env_file=".env", case_sensitive=True)

    def validate_keys(self):
        warnings = []
        if not self.TAVILY_API_KEY or "placeholder" in self.TAVILY_API_KEY.lower():
            warnings.append("TAVILY_API_KEY is missing or using placeholder!")
        
        gemini_key = self.GEMINI_API_KEY or self.GOOGLE_API_KEY
        groq_key = self.GROQ_API_KEY
        grok_key = self.GROK_API_KEY
        
        has_gemini = gemini_key and "placeholder" not in gemini_key.lower()
        has_groq = groq_key and "placeholder" not in groq_key.lower()
        has_grok = grok_key and "placeholder" not in grok_key.lower()
        
        if not (has_gemini or has_groq or has_grok):
            warnings.append("No active LLM provider API keys configured! Please add GEMINI_API_KEY, GROQ_API_KEY, or GROK_API_KEY in your .env file.")
        
        return warnings

settings = Settings()
# Force uvicorn reload to pick up new .env variables
