from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
import io
from datetime import datetime

from app.core.database import get_db
from app.models.schema import Invoice, InvoiceStatus
from app.services.report_service import report_service

router = APIRouter()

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
