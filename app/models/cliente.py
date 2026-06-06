"""
Modelo: Cliente
Cliente de la distribuidora que hace pedidos por WhatsApp.
"""
from datetime import datetime

from sqlalchemy import String, DateTime, Boolean, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class Cliente(Base):
    __tablename__ = "clientes"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    nombre: Mapped[str] = mapped_column(String(200))
    negocio: Mapped[str | None] = mapped_column(String(200), default=None)
    telefono: Mapped[str] = mapped_column(String(20), unique=True, index=True)
    direccion: Mapped[str | None] = mapped_column(String(300), default=None)
    activo: Mapped[bool] = mapped_column(Boolean, default=True)
    creado_en: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now()
    )

    pedidos: Mapped[list["Pedido"]] = relationship(
        "Pedido", back_populates="cliente"
    )
