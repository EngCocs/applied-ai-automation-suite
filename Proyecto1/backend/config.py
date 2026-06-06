import os
from dotenv import load_dotenv

# Cargar variables de entorno desde el archivo .env
load_dotenv()

class Config:
    """Configuración base de la aplicación."""
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-key-doctor-byte-123!')
    DEBUG = os.environ.get('FLASK_DEBUG', '1') == '1'
    PORT = int(os.environ.get('PORT', 5000))
    
    # Configuración de Telegram
    TELEGRAM_BOT_TOKEN = os.environ.get('TELEGRAM_BOT_TOKEN')
    TELEGRAM_CHAT_ID = os.environ.get('TELEGRAM_CHAT_ID')

class DevelopmentConfig(Config):
    """Configuración para desarrollo."""
    DEVELOPMENT = True
    DEBUG = True

class ProductionConfig(Config):
    """Configuración para producción."""
    DEBUG = False
    DEVELOPMENT = False
    # En producción se debería exigir una SECRET_KEY segura
    SECRET_KEY = os.environ.get('SECRET_KEY')

# Diccionario para mapear entornos
config_by_name = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}
