import os
import logging
import uuid
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from datetime import date

from app.repositories.invoice_repository import invoice_repository
from app.models.schema import Invoice, ProcessLog, Provider, InvoiceStatus
from app.services.ocr_service import ocr_service
from app.services.cv_service import cv_service
from app.services.rpa_service import rpa_service

logger = logging.getLogger(__name__)

# Rutas de almacenamiento en el backend
UPLOAD_DIR = "/app/backend/uploads"
PROCESSED_DIR = os.path.join(UPLOAD_DIR, "processed")

class InvoiceService:
    """
    Servicio de orquestación de negocio para facturas.
    Coordina la interacción entre la base de datos, OpenCV (CV) e Inteligencia Artificial (OCR).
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

    def process_invoice_file(self, db: Session, file_path: str, filename: str) -> Invoice:
        """
        Orquesta el procesamiento completo de una factura:
        1. Crea un registro inicial 'Pendiente' en la base de datos.
        2. Llama a cv_service para preprocesar el documento (PDF o Imagen).
        3. Llama a ocr_service para extraer texto e identificar metadatos mediante Regex.
        4. Realiza validaciones de coherencia (NIT y coherencia matemática de montos).
        5. Actualiza la factura con los datos del OCR y asocia el proveedor si existe.
        6. Registra la bitácora de la transacción en 'process_logs'.
        """
        logger.info(f"[InvoiceService] Procesando factura desde archivo: {file_path}")

        # Asegurar la existencia de directorios de procesamiento
        os.makedirs(PROCESSED_DIR, exist_ok=True)

        # 1. Crear un registro inicial con un folio temporal único para la base de datos
        temp_invoice_number = f"TEMP-{uuid.uuid4().hex[:12].upper()}"
        
        db_invoice = Invoice(
            invoice_number=temp_invoice_number,
            issue_date=date.today(),
            subtotal=0.0,
            taxes=0.0,
            total=0.0,
            file_path=file_path,
            status=InvoiceStatus.Pendiente
        )
        db.add(db_invoice)
        db.commit()
        db.refresh(db_invoice)

        try:
            # 2. Visión por Computadora (CV) - Preprocesamiento del documento
            logger.info("[InvoiceService] Paso 1: Limpieza del documento (CV)...")
            cleaned_img_path = cv_service.preprocess_document(file_path, PROCESSED_DIR)

            # 3. OCR - Extracción y parseo estructurado de datos
            logger.info("[InvoiceService] Paso 2: Extracción OCR y estructurado de datos...")
            raw_text = ocr_service.extract_text(cleaned_img_path)
            parsed_data = ocr_service.parse_invoice_data(raw_text)

            # 4. Validaciones de Coherencia de Negocio
            logger.info("[InvoiceService] Paso 3: Validando coherencia de los datos extraídos...")
            
            error_messages = []
            
            # Validación A: Detección de NIT
            nit_val = parsed_data.get("nit")
            if not nit_val:
                error_messages.append("NIT no detectado en el documento.")

            # Validación B: Folio de factura
            inv_num = parsed_data.get("invoice_number")
            if not inv_num:
                inv_num = f"FAC-AUTOGEN-{db_invoice.id}"
                error_messages.append("Folio de factura no detectado; número autogenerado.")

            # Validación C: Coherencia de montos (Subtotal + IVA == Total)
            sub = parsed_data.get("subtotal", 0.0)
            tax = parsed_data.get("taxes", 0.0)
            tot = parsed_data.get("total", 0.0)
            if abs((sub + tax) - tot) > 0.05:
                error_messages.append(f"Incoherencia matemática en montos: {sub} + {tax} != {tot}")

            # Validar que no se duplique el número de factura con otra registrada previamente
            if inv_num and inv_num != db_invoice.invoice_number:
                duplicate = db.query(Invoice).filter(Invoice.invoice_number == inv_num).first()
                if duplicate:
                    raise Exception(f"Ya existe una factura registrada con el número {inv_num}.")

            # Verificar si existe el Proveedor en la base de datos por NIT para enlazarlo
            provider_id = None
            if nit_val:
                provider = db.query(Provider).filter(Provider.nit == nit_val).first()
                if provider:
                    provider_id = provider.id
                    logger.info(f"[InvoiceService] Proveedor identificado: {provider.name} (ID: {provider_id})")
                else:
                    logger.info(f"[InvoiceService] Proveedor con NIT {nit_val} no registrado en el sistema.")

            # Determinar el estado final basado en las validaciones
            is_math_mismatch = abs((sub + tax) - tot) > 0.05
            has_nit_missing = not nit_val

            # Si no hay montos válidos (total y subtotal son cero), se considera documento sin relación a factura
            if tot == 0.0 and sub == 0.0:
                status_val = InvoiceStatus.Rechazado
                result_msg = "Rechazado automáticamente: El documento no contiene montos válidos o no tiene relación con una factura."
            # Si pasa la validación de montos y el NIT existe, se procesa automáticamente
            elif not is_math_mismatch and not has_nit_missing:
                status_val = InvoiceStatus.Procesado
                result_msg = "Procesamiento exitoso: Validación automática correcta (Subtotal + IVA == Total y NIT detectado)."
            # Si tiene montos pero hay dudas (descuadre matemático o falta el NIT), queda en pendiente de revisión
            else:
                status_val = InvoiceStatus.Pendiente
                warnings = []
                if has_nit_missing:
                    warnings.append("NIT no detectado")
                if is_math_mismatch:
                    warnings.append(f"La suma de montos no cuadra (Subtotal {sub} + IVA {tax} != Total {tot})")
                result_msg = f"Pendiente de revisión: {'; '.join(warnings)}"

            # 5. Guardar los resultados en la base de datos
            db_invoice.invoice_number = inv_num
            db_invoice.issue_date = parsed_data.get("issue_date", date.today())
            db_invoice.provider_id = provider_id
            db_invoice.extracted_provider_name = parsed_data.get("provider_name")
            db_invoice.extracted_nit = nit_val
            db_invoice.subtotal = sub
            db_invoice.taxes = tax
            db_invoice.total = tot
            db_invoice.status = status_val
            
            db.add(db_invoice)
            db.commit()
            db.refresh(db_invoice)

            # 6. Registrar en bitácora de logs
            log = ProcessLog(
                user_id=None,
                invoice_id=db_invoice.id,
                status=status_val,
                result_message=result_msg
            )
            db.add(log)
            db.commit()

            logger.info(f"[InvoiceService] Factura procesada exitosamente con estado: {status_val.value}")
            return db_invoice

        except Exception as e:
            logger.error(f"[InvoiceService] Error crítico durante el procesamiento: {str(e)}")
            
            # Marcar factura en estado de Error
            db_invoice.status = InvoiceStatus.Error
            db.add(db_invoice)
            db.commit()

            # Registrar error crítico en bitácora
            log = ProcessLog(
                user_id=None,
                invoice_id=db_invoice.id,
                status=InvoiceStatus.Error,
                result_message=f"Fallo del sistema: {str(e)}"
            )
            db.add(log)
            db.commit()

            return db_invoice

    def run_rpa_automation(self, db: Session, invoice_id: int) -> Invoice:
        """
        Ejecuta la automatización RPA para subir los datos de la factura al ERP.
        Registra la transacción en los logs del sistema.
        """
        logger.info(f"[InvoiceService] Iniciando automatización RPA para factura ID: {invoice_id}")
        db_invoice = self.get_invoice(db, invoice_id)

        if db_invoice.status != InvoiceStatus.Procesado:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"La factura con ID {invoice_id} no está en estado 'Procesado' (estado actual: {db_invoice.status.value})."
            )

        try:
            # Preparar los datos a subir
            invoice_data = {
                "invoice_number": db_invoice.invoice_number,
                "client_name": db_invoice.extracted_provider_name or "Desconocido",
                "nit": db_invoice.extracted_nit,
                "total": db_invoice.total,
            }

            # Llamar al servicio de RPA
            rpa_result = rpa_service.upload_invoice_to_erp(invoice_id, invoice_data)

            # Registrar log de proceso
            log = ProcessLog(
                user_id=None,
                invoice_id=db_invoice.id,
                status=db_invoice.status,
                result_message=f"RPA Exitoso. Referencia ERP: {rpa_result.get('transaction_reference')}. Mensaje: {rpa_result.get('message')}"
            )
            db.add(log)
            db.commit()

            return db_invoice

        except Exception as e:
            logger.error(f"[InvoiceService] Error en automatización RPA: {str(e)}")
            log = ProcessLog(
                user_id=None,
                invoice_id=db_invoice.id,
                status=InvoiceStatus.Error,
                result_message=f"RPA Fallido: {str(e)}"
            )
            db.add(log)
            db.commit()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error al ejecutar el robot RPA: {str(e)}"
            )

    def update_status(self, db: Session, invoice_id: int, status: InvoiceStatus) -> Invoice:
        """
        Permite actualizar el estado de una factura manualmente (ej. Aprobar o Rechazar).
        Registra la acción en la bitácora de logs.
        """
        logger.info(f"[InvoiceService] Actualizando manualmente el estado de factura ID {invoice_id} a: {status}")
        db_invoice = self.get_invoice(db, invoice_id)

        old_status = db_invoice.status
        db_invoice.status = status
        db.add(db_invoice)
        db.commit()
        db.refresh(db_invoice)

        # Registrar en la bitácora
        log = ProcessLog(
            user_id=None,
            invoice_id=db_invoice.id,
            status=status,
            result_message=f"Estado actualizado manualmente por el administrador de {old_status} a {status}."
        )
        db.add(log)
        db.commit()

        return db_invoice

invoice_service = InvoiceService()
