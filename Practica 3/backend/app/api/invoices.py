from fastapi import APIRouter, Depends, UploadFile, File
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.api.schemas.invoice import InvoiceResponse
from app.services.invoice_service import invoice_service

router = APIRouter()

@router.get("/", response_model=list[InvoiceResponse])
def read_invoices(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """
    Obtener el listado de facturas registradas en el sistema.
    """
    return invoice_service.get_invoices(db, skip=skip, limit=limit)

@router.get("/{invoice_id}", response_model=InvoiceResponse)
def read_invoice(invoice_id: int, db: Session = Depends(get_db)):
    """
    Obtener los detalles de una factura específica por su ID.
    """
    return invoice_service.get_invoice(db, invoice_id)

@router.post("/upload", response_model=InvoiceResponse)
async def upload_invoice(file: UploadFile = File(...), db: Session = Depends(get_db)):
    """
    Subir un archivo de factura (Imagen o PDF).
    
    El flujo ejecuta de manera secuencial:
    1. Preprocesamiento de imagen con OpenCV (Visión por Computadora).
    2. Extracción y parseo estructurado de texto mediante OCR.
    3. Almacenamiento en base de datos PostgreSQL.
    """
    contents = await file.read()
    return invoice_service.process_invoice_file(db, file_bytes=contents, filename=file.filename)

@router.post("/{invoice_id}/rpa", response_model=InvoiceResponse)
def run_rpa(invoice_id: int, db: Session = Depends(get_db)):
    """
    Desencadena la automatización RPA (Robotic Process Automation) para registrar
    la factura seleccionada en el sistema ERP.
    """
    return invoice_service.run_rpa_automation(db, invoice_id)
