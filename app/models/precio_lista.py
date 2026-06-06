"""
Modelo: PrecioLista
Precio de un producto dentro de una lista de precios específica.
"""
from decimal import Decimal

from sqlalchemy import Numeric, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class PrecioLista(Base):
    __tablename__ = "precios_lista"
    __table_args__ = (
        UniqueConstraint("lista_id", "producto_id", name="uq_precio_lista_producto"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    lista_id: Mapped[int] = mapped_column(
        ForeignKey("listas_precio.id"), index=True
    )
    producto_id: Mapped[int] = mapped_column(
        ForeignKey("productos.id"), index=True
    )
    precio: Mapped[Decimal] = mapped_column(
        Numeric(12, 2), nullable=False
    )

    lista: Mapped["ListaPrecio"] = relationship(
        "ListaPrecio", back_populates="precios"
    )
    producto: Mapped["Producto"] = relationship("Producto")
