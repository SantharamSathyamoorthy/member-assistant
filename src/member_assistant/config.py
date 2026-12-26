from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    openai_api_key: SecretStr
    use_ollama: bool = False
    insurer_api_url: str = "http://127.0.0.1:8000"


settings = Settings()
