import os
from dotenv import load_dotenv
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    FILE_ALLOWED_EXTENSIONS: list[str] = ["pdf", "docx", "txt"]
    FILE_MAX_SIZE: int = 1000
    CHUNK_SIZE: int = 100
    
    MONGO_URL: str
    MONGODB_DATABASE: str
    EMBEDDING_MODEL: str
    VECTORDB:str = "QDRANT"
    VECTORDB_PATH:str = "http://localhost:6333"
    GROQ_API_KEY:str

def get_settings():
    return Settings()