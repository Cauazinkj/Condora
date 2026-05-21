"""
Configurações centrais da aplicação.
Usa pydantic-settings para carregar variáveis do .env com validação automática.
"""
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    # Aplicação
    APP_NAME: str = "Condora"
    APP_VERSION: str = "1.0.0"
    ENVIRONMENT: str = "development"
    DEBUG: bool = True

    # Banco de dados
    DATABASE_URL: str

    # Redis
    REDIS_URL: str = "redis://localhost:6379"

    # Segurança JWT
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    SETUP_KEY: str = ""

    # CORS - origens permitidas a chamar a API
    ALLOWED_ORIGINS: list[str] = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ]

    class Config:
        env_file = ".env"
        case_sensitive = True


# lru_cache garante que as settings são lidas apenas uma vez
# (eficiência: não lê o .env a cada request)
@lru_cache()
def get_settings() -> Settings:
    return Settings()
