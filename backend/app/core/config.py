from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    PROJECT_NAME: str = "Clinical Decision Support System"
    API_V1_STR: str = "/api/v1"
    SECRET_KEY: str
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    
    DATABASE_URL: str
    
    LLM_PROVIDER: str = "local"
    OPENAI_API_KEY: Optional[str] = None
    LOCAL_LLM_API_BASE: Optional[str] = None
    LOCAL_LLM_MODEL: Optional[str] = None
    
    EMBEDDING_MODEL: str = "all-MiniLM-L6-v2"
    FAISS_INDEX_PATH: str = "data/faiss_index.bin"
    DOCS_PATH: str = "data/disease_docs.json"

    class Config:
        env_file = ".env"

settings = Settings()
