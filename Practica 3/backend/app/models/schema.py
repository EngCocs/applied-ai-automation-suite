from typing import Optional, List
from datetime import datetime, date
import enum
from sqlalchemy import String, Integer, Boolean, Float, ForeignKey, Text, DateTime, Date, Enum, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

class InvoiceStatus(str, enum.Enum):
    Pendiente = "Pendiente"
    Procesado = "Procesado"
    Error = "Error"
    Rechazado = "Rechazado"

class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    username: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
    email: Mapped[str] = mapped_column(String(100), unique=True, index=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, server_default="true", nullable=False)

    # Relaciones
    process_logs: Mapped[List["ProcessLog"]] = relationship(back_populates="user")

class Provider(Base):
    __tablename__ = "providers"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    nit: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
    contact_email: Mapped[str] = mapped_column(String(100), nullable=False)

    # Relaciones
    invoices: Mapped[List["Invoice"]] = relationship(back_populates="provider")

class Invoice(Base):
    __tablename__ = "invoices"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    invoice_number: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
    issue_date: Mapped[date] = mapped_column(Date, nullable=False)
    provider_id: Mapped[Optional[int]] = mapped_column(ForeignKey("providers.id", ondelete="SET NULL"), nullable=True)
    extracted_provider_name: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    extracted_nit: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    subtotal: Mapped[float] = mapped_column(Float, nullable=False)
    taxes: Mapped[float] = mapped_column(Float, nullable=False)
    total: Mapped[float] = mapped_column(Float, nullable=False)
    file_path: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    status: Mapped[InvoiceStatus] = mapped_column(
        Enum(InvoiceStatus, name="invoice_status_enum"),
        default=InvoiceStatus.Pendiente,
        server_default="Pendiente",
        nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    # Relaciones
    provider: Mapped[Optional[Provider]] = relationship(back_populates="invoices")
    process_logs: Mapped[List["ProcessLog"]] = relationship(back_populates="invoice")

class ProcessLog(Base):
    __tablename__ = "process_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    timestamp: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )
    user_id: Mapped[Optional[int]] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    invoice_id: Mapped[int] = mapped_column(ForeignKey("invoices.id", ondelete="CASCADE"), nullable=False)
    status: Mapped[InvoiceStatus] = mapped_column(
        Enum(InvoiceStatus, name="invoice_status_enum"),
        nullable=False
    )
    result_message: Mapped[str] = mapped_column(Text, nullable=False)

    # Relaciones
    user: Mapped[Optional[User]] = relationship(back_populates="process_logs")
    invoice: Mapped[Invoice] = relationship(back_populates="process_logs")
