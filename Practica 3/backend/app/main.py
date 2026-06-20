from fastapi import FastAPI, Form
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
import logging
import threading
import subprocess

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

def install_playwright_firefox():
    logger.info("[RPA] Iniciando descarga de Firefox para Playwright en segundo plano...")
    try:
        subprocess.run(["playwright", "install", "firefox"], check=True)
        logger.info("[RPA] Navegador Firefox de Playwright listo para su uso.")
    except Exception as e:
        logger.error(f"[RPA] Error al instalar Firefox de Playwright: {e}")

@app.on_event("startup")
def startup_event():
    # Lanzar la instalación en segundo plano para no bloquear el puerto 8000 al arrancar
    threading.Thread(target=install_playwright_firefox, daemon=True).start()

# Configurar CORS 
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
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

@app.get("/rpa-test-form", response_class=HTMLResponse)
def rpa_test_form():
    return """
    <html>
        <head><title>Formulario de Prueba ERP - RPA</title></head>
        <body style="font-family: sans-serif; background: #0f172a; color: #f1f5f9; padding: 40px;">
            <div style="max-width: 400px; margin: 0 auto; background: #1e293b; padding: 30px; border-radius: 12px; border: 1px solid #334155;">
                <h2>Simulador de ERP Contable</h2>
                <form id="rpa-form" method="POST" action="/rpa-test-submit">
                    <div style="margin-bottom: 15px;">
                        <label style="display:block; margin-bottom:5px;">NIT del Proveedor:</label>
                        <input id="nit-field" name="nit" type="text" style="width:100%; padding:8px; border-radius:6px; border:1px solid #475569; background:#0f172a; color:#fff;" required />
                    </div>
                    <div style="margin-bottom: 15px;">
                        <label style="display:block; margin-bottom:5px;">Número de Factura:</label>
                        <input id="invoice-number-field" name="invoice_number" type="text" style="width:100%; padding:8px; border-radius:6px; border:1px solid #475569; background:#0f172a; color:#fff;" required />
                    </div>
                    <div style="margin-bottom: 15px;">
                        <label style="display:block; margin-bottom:5px;">Monto Total:</label>
                        <input id="total-field" name="total" type="text" style="width:100%; padding:8px; border-radius:6px; border:1px solid #475569; background:#0f172a; color:#fff;" required />
                    </div>
                    <button id="submit-button" type="submit" style="background:#4f46e5; color:white; padding:10px 20px; border:none; border-radius:6px; cursor:pointer; width:100%;">
                        Ingresar Factura en ERP
                    </button>
                </form>
            </div>
        </body>
    </html>
    """

@app.post("/rpa-test-submit")
def rpa_test_submit(nit: str = Form(...), invoice_number: str = Form(...), total: float = Form(...)):
    return {
        "success": True,
        "message": f"Factura {invoice_number} de NIT {nit} por Q{total} registrada con éxito en el ERP!"
    }
