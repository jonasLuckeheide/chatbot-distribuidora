"""
Modelo: Producto
Producto de la distribuidora de limpieza.
"""
from decimal import Decimal

from sqlalchemy import (
    String, Integer, Numeric, Boolean, ForeignKey, Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class Producto(Base):
    __tablename__ = "productos"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    codigo_barras: Mapped[str | None] = mapped_column(
        String(50), unique=True, default=None
    )
    nombre: Mapped[str] = mapped_column(String(200), index=True)
    descripcion: Mapped[str | None] = mapped_column(Text, default=None)
    precio_venta: Mapped[Decimal] = mapped_column(
        Numeric(12, 2), default=0
    )
    categoria_id: Mapped[int] = mapped_column(
        ForeignKey("categorias.id"), index=True
    )
    unidad: Mapped[str] = mapped_column(
        String(10), default="uni"
    )  # uni, kg, L, ml, pack
    activo: Mapped[bool] = mapped_column(Boolean, default=True)

    categoria: Mapped["Categoria"] = relationship(
        "Categoria", back_populates="productos"
    )
