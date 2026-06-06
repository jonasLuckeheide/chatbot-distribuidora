"""
Modelo: PagoCliente
Registro de pagos de clientes (cuenta corriente).
"""
from datetime import datetime
from decimal import Decimal

from sqlalchemy import String, Numeric, DateTime, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class PagoCliente(Base):
    __tablename__ = "pagos_cliente"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    cliente_id: Mapped[int] = mapped_column(
        ForeignKey("clientes.id"), index=True
    )
    monto: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    metodo_pago: Mapped[str] = mapped_column(
        String(30), default="Efectivo"
    )
    fecha: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now()
    )
    observacion: Mapped[str | None] = mapped_column(
        String(300), default=None
    )

    cliente: Mapped["Cliente"] = relationship(
        "Cliente", back_populates="pagos"
    )
