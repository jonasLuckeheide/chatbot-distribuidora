"""
Modelo: ListaPrecio
Listas de precios: Base (+10%), Descuento, Inflado.
Cada cliente pertenece a una lista.
"""
from decimal import Decimal

from sqlalchemy import String, Numeric, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class ListaPrecio(Base):
    __tablename__ = "listas_precio"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    nombre: Mapped[str] = mapped_column(String(100), unique=True, index=True)
    margen_porcentaje: Mapped[Decimal] = mapped_column(
        Numeric(5, 2), default=0
    )
    activo: Mapped[bool] = mapped_column(Boolean, default=True)

    precios: Mapped[list["PrecioLista"]] = relationship(
        "PrecioLista", back_populates="lista"
    )
    clientes: Mapped[list["Cliente"]] = relationship(
        "Cliente", back_populates="lista_precio"
    )
