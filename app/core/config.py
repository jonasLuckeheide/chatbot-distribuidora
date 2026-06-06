"""
Configuración centralizada con pydantic-settings.
Mismo patrón que kito-pos (core/security.py → Settings).
"""
from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # ─── WhatsApp Cloud API ───
    WHATSAPP_TOKEN: str = ""
    WHATSAPP_PHONE_NUMBER_ID: str = ""
    WHATSAPP_VERIFY_TOKEN: str = ""
    WHATSAPP_API_VERSION: str = "v22.0"

    # ─── Vendedor ───
    VENDEDOR_WHATSAPP: str = ""

    # ─── Seguridad ───
    SECRET_KEY: str = "dev-secret-key-cambiar-en-produccion-generar-con-openssl"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 480  # 8 horas
    DEFAULT_ADMIN_PASSWORD: str = "admin123"

    # ─── Base de datos ───
    DATABASE_URL: str = "sqlite+aiosqlite:///./chatbot.db"

    # ─── Entorno ───
    ENVIRONMENT: str = "development"
    LOG_LEVEL: str = "INFO"
    CORS_ORIGINS: str = "http://localhost:3000"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @model_validator(mode="after")
    def validate_secret(self):
        if self.ENVIRONMENT == "production" and (
            not self.SECRET_KEY or len(self.SECRET_KEY) < 32
        ):
            raise ValueError(
                "SECRET_KEY debe tener al menos 32 caracteres. "
                "Generar con: openssl rand -hex 32"
            )
        return self


settings = Settings()
