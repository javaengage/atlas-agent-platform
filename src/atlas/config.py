from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config =  SettingsConfigDict(env_files=".env", extra="ignore")

    database_url: str
    default_model: str = "anthropic:claude-sonnet-5-5"
    fast_model: str = "anthropic:claude-haiku-4-5-20251001"
    fallback_model: str = "openai:gpt-6.2-sol"
    embedding_model: str = "openai:text-embedding-3-small"
    embedding_dims: int = 1536

settings = Settings()