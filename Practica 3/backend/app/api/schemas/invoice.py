from pydantic import BaseModel, Field
from datetime import datetime, date
from typing import Optional
from app.models.schema import InvoiceStatus

class InvoiceBase(BaseModel):
    invoice_number: str = Field(..., description="Número único identificador de la factura")
    issue_date: date = Field(..., description="Fecha de emisión de la factura")
    subtotal: float = Field(0.0, description="Monto subtotal")
    taxes: float = Field(0.0, description="Monto de impuestos (IVA)")
    total: float = Field(0.0, description="Monto total de la factura")

class InvoiceCreate(InvoiceBase):
    pass

class InvoiceUpdate(BaseModel):
    invoice_number: Optional[str] = None
    issue_date: Optional[date] = None
    subtotal: Optional[float] = None
    taxes: Optional[float] = None
    total: Optional[float] = None
    status: Optional[InvoiceStatus] = None
    file_path: Optional[str] = None
    extracted_provider_name: Optional[str] = None
    extracted_nit: Optional[str] = None

class InvoiceResponse(InvoiceBase):
    id: int
    provider_id: Optional[int] = None
    extracted_provider_name: Optional[str] = None
    extracted_nit: Optional[str] = None
    file_path: Optional[str] = None
    status: InvoiceStatus
    created_at: datetime

    class Config:
        from_attributes = True
        json_schema_extra = {
            "example": {
                "id": 1,
                "invoice_number": "FAC-2026-001",
                "issue_date": "2026-06-17",
                "provider_id": 1,
                "extracted_provider_name": "Distribuidora La Bendición",
                "extracted_nit": "9012345-6",
                "subtotal": 1000.0,
                "taxes": 120.0,
                "total": 1120.0,
                "status": "Procesado",
                "file_path": "/app/backend/uploads/filename.png",
                "created_at": "2026-06-17T01:00:00"
            }
        }
class InvoiceStatusUpdate(BaseModel):
    status: InvoiceStatus

DefinitionName = "Invoice"
