from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    APP_NAME: str = "DataSearch"
    APP_VERSION: str = "1.0.0"
    SECRET_KEY: str = "changez_cette_cle_en_production"

    # LLM - Google Gemini
    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-1.5-flash"

    # Base interne PostgreSQL
    INTERNAL_DB_HOST: str = "localhost"
    INTERNAL_DB_PORT: int = 5432
    INTERNAL_DB_USER: str = "datasearch"
    INTERNAL_DB_PASSWORD: str = "datasearch"
    INTERNAL_DB_NAME: str = "datasearch"

    # Securite
    ENCRYPTION_KEY: str = "changez_cette_cle_de_chiffrement_32_caracteres"

    # URLs
    BACKEND_URL: str = "http://localhost:8000"
    FRONTEND_URL: str = "http://localhost:8501"

    class Config:
        env_file = ".env"


settings = Settings()