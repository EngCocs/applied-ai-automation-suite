import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    PROJECT_NAME: str = "SmartInvoice API"
    
    POSTGRES_SERVER: str = "db"
    POSTGRES_USER: str = "postgres"
    POSTGRES_PASSWORD: str = "postgres_secure_pass"
    POSTGRES_DB: str = "smartinvoice_db"
    POSTGRES_PORT: str = "5432"
    
    DATABASE_URL: str | None = None

    # Configuración de JWT
    SECRET_KEY: str = "super_secure_secret_key_change_me_in_production_123456"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    # Configuración de Correo SMTP
    SMTP_HOST: str = "smtp.gmail.com"
    SMTP_PORT: int = 587
    SMTP_USER: str = "emiliocort50@gmail.com"
    SMTP_PASSWORD: str = "" # Contraseña de aplicación
    SMTP_FROM: str = "emiliocort50@gmail.com"

    @property
    def sync_database_url(self) -> str:
        if self.DATABASE_URL:
            # Reemplazar postgres:// con postgresql:// si es necesario
            if self.DATABASE_URL.startswith("postgres://"):
                return self.DATABASE_URL.replace("postgres://", "postgresql://", 1)
            return self.DATABASE_URL
        return f"postgresql://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}@{self.POSTGRES_SERVER}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"

    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()
