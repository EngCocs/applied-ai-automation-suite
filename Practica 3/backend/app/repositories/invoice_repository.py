from sqlalchemy.orm import Session
from app.models.invoice import Invoice
from app.repositories.base import BaseRepository

class InvoiceRepository(BaseRepository[Invoice]):
    """
    Repositorio específico para manejar las facturas en base de datos.
    """
    def get_by_invoice_number(self, db: Session, *, invoice_number: str) -> Invoice | None:
        return db.query(self.model).filter(self.model.invoice_number == invoice_number).first()

# Instancia única del repositorio para ser utilizada en los servicios
invoice_repository = InvoiceRepository(Invoice)
