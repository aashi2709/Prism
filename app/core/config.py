from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "PRISM"
    app_version: str = "0.1.0"
    environment: str = "development"

    database_url: str
    neo4j_password: str

    neo4j_uri: str = "bolt://localhost:7687"
    qdrant_url: str = "http://localhost:6333"
    ollama_url: str = "http://localhost:11434/api/generate"
    ollama_model: str = "qwen3:8b"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
