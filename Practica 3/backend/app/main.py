from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import logging

from app.core.config import settings
from app.core.database import engine, Base
from app.api import invoices, providers, reports, auth

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Crear tablas en la base de datos de manera automática (al arrancar la app)
try:
    logger.info("Inicializando esquemas de base de datos...")
    Base.metadata.create_all(bind=engine)
    logger.info("Esquemas de base de datos creados/verificados con éxito.")
except Exception as e:
    logger.error(f"Error al inicializar esquemas de base de datos: {e}")

app = FastAPI(
    title=settings.PROJECT_NAME,
    description="Backend de SmartInvoice para procesamiento modular de facturas (OCR, Computer Vision, RPA)",
    version="1.0.0"
)

# Configurar CORS 
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Registrar rutas de API
app.include_router(auth.router, prefix="/api/auth", tags=["Auth"])
app.include_router(invoices.router, prefix="/api/invoices", tags=["Invoices"])
app.include_router(providers.router, prefix="/api/providers", tags=["Providers"])
app.include_router(reports.router, prefix="/api/reports", tags=["Reports"])

@app.get("/")
def read_root():
    return {
        "message": "Bienvenido a la API de SmartInvoice",
        "docs": "/docs",
        "status": "healthy"
    }
