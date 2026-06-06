"""
Modelo: Pedido
Representa un pedido completo de un cliente.
"""
from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    String, Numeric, DateTime, ForeignKey, Boolean, func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class Pedido(Base):
    __tablename__ = "pedidos"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    cliente_id: Mapped[int] = mapped_column(
        ForeignKey("clientes.id"), index=True
    )
    estado: Mapped[str] = mapped_column(
        String(20), default="pendiente"
    )  # pendiente, confirmado, entregado, cancelado
    total: Mapped[Decimal] = mapped_column(
        Numeric(12, 2), default=0
    )
    creado_en: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now()
    )
    motivo_cancelacion: Mapped[str | None] = mapped_column(
        String(300), default=None
    )
    actualizado_en: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now()
    )

    cliente: Mapped["Cliente"] = relationship(
        "Cliente", back_populates="pedidos"
    )
    items: Mapped[list["PedidoItem"]] = relationship(
        "PedidoItem", back_populates="pedido", cascade="all, delete-orphan"
    )
