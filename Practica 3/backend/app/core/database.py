from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from app.core.config import settings

# Crear motor de base de datos
engine = create_engine(settings.sync_database_url)

# Crear clase para las sesiones locales de base de datos
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Declarativa base para los modelos ORM en SQLAlchemy 2.0
class Base(DeclarativeBase):
    pass


# Dependencia para obtener la sesión de base de datos en las rutas
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
