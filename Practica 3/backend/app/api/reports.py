from fastapi import APIRouter, Depends, Query, HTTPException, status
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
import io
from datetime import datetime

from app.core.database import get_db
from app.models.schema import Invoice, InvoiceStatus
from app.services.report_service import report_service
from app.services.email_service import email_service
from app.api.auth import get_current_user

# El router completo hereda la dependencia de autenticación JWT
router = APIRouter(dependencies=[Depends(get_current_user)])

@router.get("/pdf")
def download_pdf(
    status: InvoiceStatus | None = Query(None, description="Filtrar facturas por estado (ej. Procesado, Pendiente, Error, Rechazado)"),
    db: Session = Depends(get_db)
):
    """
    Genera y descarga en tiempo real el reporte administrativo de facturas en formato PDF.
    """
    query = db.query(Invoice)
    if status:
        query = query.filter(Invoice.status == status)
    invoices = query.all()

    pdf_bytes = report_service.generate_pdf(invoices)
    filename = f"reporte_facturas_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"

    return StreamingResponse(
        io.BytesIO(pdf_bytes),
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )

@router.get("/excel")
def download_excel(
    status: InvoiceStatus | None = Query(None, description="Filtrar facturas por estado (ej. Procesado, Pendiente, Error, Rechazado)"),
    db: Session = Depends(get_db)
):
    """
    Genera y descarga en tiempo real la planilla tabular de facturas en formato Excel.
    """
    query = db.query(Invoice)
    if status:
        query = query.filter(Invoice.status == status)
    invoices = query.all()

    excel_bytes = report_service.generate_excel(invoices)
    filename = f"reporte_facturas_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"

    return StreamingResponse(
        io.BytesIO(excel_bytes),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )

@router.get("/csv")
def download_csv(
    status: InvoiceStatus | None = Query(None, description="Filtrar facturas por estado (ej. Procesado, Pendiente, Error, Rechazado)"),
    db: Session = Depends(get_db)
):
    """
    Genera y descarga en tiempo real el listado plano de facturas en formato CSV (delimitado por comas).
    """
    query = db.query(Invoice)
    if status:
        query = query.filter(Invoice.status == status)
    invoices = query.all()

    csv_bytes = report_service.generate_csv(invoices)
    filename = f"reporte_facturas_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"

    return StreamingResponse(
        io.BytesIO(csv_bytes),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )

@router.post("/email")
def email_report(
    format: str = Query("pdf", description="Formato del reporte ('pdf', 'excel', 'csv')"),
    email: str = Query("emiliocort50@gmail.com", description="Dirección de correo destinatario"),
    status: InvoiceStatus | None = Query(None, description="Filtrar facturas por estado"),
    db: Session = Depends(get_db)
):
    """
    Genera el reporte administrativo en el formato solicitado y lo envía por correo electrónico.
    """
    query = db.query(Invoice)
    if status:
        query = query.filter(Invoice.status == status)
    invoices = query.all()

    format = format.lower()
    if format == "pdf":
        file_bytes = report_service.generate_pdf(invoices)
        filename = f"reporte_facturas_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        mime_type = "application"
        mime_subtype = "pdf"
    elif format == "excel":
        file_bytes = report_service.generate_excel(invoices)
        filename = f"reporte_facturas_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        mime_type = "application"
        mime_subtype = "vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    elif format == "csv":
        file_bytes = report_service.generate_csv(invoices)
        filename = f"reporte_facturas_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        mime_type = "text"
        mime_subtype = "csv"
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Formato de reporte no válido. Elija entre 'pdf', 'excel' o 'csv'."
        )

    # Estructura del cuerpo del correo en HTML
    subject = f"Reporte de Facturas SmartInvoice ({format.upper()})"
    body_html = f"""
    <html>
      <body style="font-family: Arial, sans-serif; color: #333333; line-height: 1.6;">
        <h2 style="color: #1A365D;">SmartInvoice - Reporte Adjunto</h2>
        <p>Estimado usuario,</p>
        <p>Adjunto a este correo electrónico encontrarás el reporte administrativo de facturas generado en formato <strong>{format.upper()}</strong>.</p>
        <p><strong>Detalles del Envío:</strong></p>
        <ul>
          <li><strong>Fecha y Hora de Generación:</strong> {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}</li>
          <li><strong>Cantidad de Facturas Incluidas:</strong> {len(invoices)}</li>
        </ul>
        <hr style="border: 0; border-top: 1px solid #dddddd; margin: 20px 0;">
        <p style="font-size: 11px; color: #888888;">Este es un mensaje automático generado por el backend del proyecto SmartInvoice.</p>
      </body>
    </html>
    """

    sent = email_service.send_report_email(
        to_email=email,
        subject=subject,
        body_html=body_html,
        file_bytes=file_bytes,
        filename=filename,
        mime_type=mime_type,
        mime_subtype=mime_subtype
    )

    if not sent:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="No se pudo enviar el correo electrónico. Verifique que la contraseña de aplicación SMTP (SMTP_PASSWORD) esté configurada."
        )

    return {"message": f"Reporte enviado con éxito a {email}"}
