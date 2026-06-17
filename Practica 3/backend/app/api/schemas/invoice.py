from pydantic import BaseModel, Field
from datetime import datetime

class InvoiceBase(BaseModel):
    client_name: str = Field(..., description="Nombre del cliente o emisor de la factura")
    invoice_number: str = Field(..., description="Número único identificador de la factura")
    subtotal: float = Field(0.0, description="Monto subtotal")
    tax: float = Field(0.0, description="Monto de impuestos")
    total: float = Field(0.0, description="Monto total de la factura")

class InvoiceCreate(InvoiceBase):
    pass

class InvoiceUpdate(BaseModel):
    client_name: str | None = None
    invoice_number: str | None = None
    subtotal: float | None = None
    tax: float | None = None
    total: float | None = None
    status: str | None = None
    ocr_text: str | None = None
    rpa_status: str | None = None

class InvoiceResponse(InvoiceBase):
    id: int
    status: str
    ocr_text: str | None = None
    rpa_status: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
        json_schema_extra = {
            "example": {
                "id": 1,
                "client_name": "Inversiones Globales S.A.",
                "invoice_number": "FAC-2026-0412",
                "subtotal": 2500.0,
                "tax": 300.0,
                "total": 2800.0,
                "status": "ocr_processed",
                "ocr_text": "TEXTO OCR EXTRAIDO...",
                "rpa_status": "pending",
                "created_at": "2026-06-17T01:00:00",
                "updated_at": "2026-06-17T01:00:00"
            }
        }
DefinitionName = "Invoice"
