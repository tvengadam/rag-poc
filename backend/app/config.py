from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    google_api_key: SecretStr
    chat_model: str = "gemini-3.5-flash-lite"
    embedding_model: str = "gemini-embedding-2"

    chunk_size: int = 1000
    chunk_overlap: int = 200
    top_k: int = 4
    max_upload_mb: int = 10

    chroma_dir: str = "chroma_db"
    frontend_url: str = "http://localhost:3000"
    port: int = 8000


settings = Settings()
