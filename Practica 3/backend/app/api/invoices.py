import os
import uuid
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.api.schemas.invoice import InvoiceResponse, InvoiceStatusUpdate
from app.services.invoice_service import invoice_service

from app.api.auth import get_current_user

router = APIRouter(dependencies=[Depends(get_current_user)])

UPLOAD_DIR = "/app/backend/uploads"

@router.get("/", response_model=list[InvoiceResponse])
def read_invoices(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    
    return invoice_service.get_invoices(db, skip=skip, limit=limit)

@router.get("/{invoice_id}", response_model=InvoiceResponse)
def read_invoice(invoice_id: int, db: Session = Depends(get_db)):
    
    return invoice_service.get_invoice(db, invoice_id)

@router.post("/upload", response_model=InvoiceResponse)
async def upload_invoice(file: UploadFile = File(...), db: Session = Depends(get_db)):
    """
    Subir un archivo de factura (Imagen o PDF).
    
    El flujo ejecuta de manera secuencial:
    1. Guarda el archivo físicamente en la carpeta `backend/uploads/`.
    2. Convierte el documento a imagen si es PDF y aplica filtros OpenCV (Visión por Computadora).
    3. Extrae el texto usando EasyOCR y detecta campos usando Regex.
    4. Valida coherencia de NIT, montos, y registra los logs.
    """
    # Validar extensión del archivo
    _, ext = os.path.splitext(file.filename.lower())
    if ext not in [".pdf", ".png", ".jpg", ".jpeg"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Formato de archivo no soportado. Debe ser PDF o una Imagen (PNG, JPG, JPEG)."
        )

    # Asegurar la existencia del directorio de uploads
    os.makedirs(UPLOAD_DIR, exist_ok=True)

    # Crear nombre de archivo único para evitar colisiones
    unique_filename = f"{uuid.uuid4().hex}{ext}"
    file_path = os.path.join(UPLOAD_DIR, unique_filename)

    # Guardar archivo en disco
    try:
        contents = await file.read()
        with open(file_path, "wb") as f:
            f.write(contents)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error al escribir el archivo en disco: {str(e)}"
        )

    # Invocar al servicio para procesar
    return invoice_service.process_invoice_file(db, file_path=file_path, filename=file.filename)

@router.post("/{invoice_id}/run-rpa", response_model=InvoiceResponse)
def run_rpa(invoice_id: int, db: Session = Depends(get_db)):
    """
    Desencadena la automatización RPA  para registrar
    la factura seleccionada en el sistema ERP.
    """
    return invoice_service.run_rpa_automation(db, invoice_id)

@router.patch("/{invoice_id}/status", response_model=InvoiceResponse)
def update_invoice_status(invoice_id: int, status_in: InvoiceStatusUpdate, db: Session = Depends(get_db)):
    """
    Permite al administrador aprobar (Procesado) o rechazar (Rechazado) una factura.
    """
    return invoice_service.update_status(db, invoice_id, status_in.status)
