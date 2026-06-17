import logging
from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from app.repositories.invoice_repository import invoice_repository
from app.models.invoice import Invoice
from app.services.ocr_service import ocr_service
from app.services.cv_service import cv_service
from app.services.rpa_service import rpa_service

logger = logging.getLogger(__name__)

class InvoiceService:
    """
    Servicio de orquestación de negocio para facturas.
    Coordina la interacción entre el repositorio de base de datos y los módulos de OCR, CV y RPA.
    """

    def get_invoice(self, db: Session, invoice_id: int) -> Invoice:
        invoice = invoice_repository.get(db, invoice_id)
        if not invoice:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Factura con ID {invoice_id} no encontrada."
            )
        return invoice

    def get_invoices(self, db: Session, skip: int = 0, limit: int = 100):
        return invoice_repository.get_multi(db, skip=skip, limit=limit)

    def process_invoice_file(self, db: Session, file_bytes: bytes, filename: str) -> Invoice:
        """
        Orquesta el procesamiento completo de una nueva factura:
        1. Preprocesamiento de imagen con Visión por Computadora (CV).
        2. Extracción de texto a través de OCR.
        3. Extracción estructurada de metadatos del texto.
        4. Almacenamiento en base de datos.
        """
        logger.info(f"Iniciando flujo de procesamiento para el archivo: {filename}")

        # 1. Visión por Computadora (CV) - Preprocesamiento
        preprocessed_bytes = cv_service.preprocess_image(file_bytes)

        # 2. OCR - Extracción de texto
        raw_text = ocr_service.extract_text(preprocessed_bytes, filename)

        # 3. OCR - Parsear a JSON estructurado
        parsed_data = ocr_service.parse_invoice_data(raw_text)

        # Verificar si la factura ya existe
        existing_invoice = invoice_repository.get_by_invoice_number(
            db, invoice_number=parsed_data["invoice_number"]
        )
        if existing_invoice:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Ya existe una factura registrada con el número {parsed_data['invoice_number']}."
            )

        # 4. Data Access - Guardar en base de datos
        db_data = {
            "client_name": parsed_data["client_name"],
            "invoice_number": parsed_data["invoice_number"],
            "subtotal": parsed_data["subtotal"],
            "tax": parsed_data["tax"],
            "total": parsed_data["total"],
            "ocr_text": parsed_data["ocr_text"],
            "status": "ocr_processed",
            "rpa_status": "pending"
        }
        
        invoice = invoice_repository.create(db, obj_in=db_data)
        logger.info(f"Factura guardada con éxito en base de datos. ID asignado: {invoice.id}")
        return invoice

    def run_rpa_automation(self, db: Session, invoice_id: int) -> Invoice:
        """
        Orquesta la subida automatizada (RPA) de una factura ya existente al sistema contable.
        """
        invoice = self.get_invoice(db, invoice_id)

        # Evitar procesar si ya se completó la automatización RPA
        if invoice.rpa_status == "completed":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"La automatización RPA ya se ejecutó con éxito para esta factura."
            )

        # Actualizar estado a procesando
        invoice = invoice_repository.update(db, db_obj=invoice, obj_in={"rpa_status": "processing"})

        try:
            # Ejecutar servicio de RPA
            invoice_data = {
                "client_name": invoice.client_name,
                "invoice_number": invoice.invoice_number,
                "total": invoice.total
            }
            rpa_result = rpa_service.upload_invoice_to_erp(invoice.id, invoice_data)

            # Actualizar base de datos con los resultados del RPA
            update_data = {
                "rpa_status": rpa_result["rpa_status"],
                "status": "rpa_completed" if rpa_result["success"] else "failed"
            }
            invoice = invoice_repository.update(db, db_obj=invoice, obj_in=update_data)
            logger.info(f"Automatización RPA finalizada para la factura ID {invoice.id}")
            
        except Exception as e:
            logger.error(f"Error durante la automatización RPA: {str(e)}")
            invoice = invoice_repository.update(
                db, db_obj=invoice, obj_in={"rpa_status": "failed", "status": "failed"}
            )
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error al ejecutar automatización RPA: {str(e)}"
            )

        return invoice

invoice_service = InvoiceService()
