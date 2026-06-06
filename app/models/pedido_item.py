"""
Modelo: PedidoItem
Línea individual dentro de un pedido.
"""
from decimal import Decimal

from sqlalchemy import Integer, Numeric, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class PedidoItem(Base):
    __tablename__ = "pedido_items"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    pedido_id: Mapped[int] = mapped_column(
        ForeignKey("pedidos.id"), index=True
    )
    producto_id: Mapped[int] = mapped_column(
        ForeignKey("productos.id")
    )
    cantidad: Mapped[int] = mapped_column(Integer, default=1)
    precio_unitario: Mapped[Decimal] = mapped_column(Numeric(12, 2))

    pedido: Mapped["Pedido"] = relationship(
        "Pedido", back_populates="items"
    )
    producto: Mapped["Producto"] = relationship("Producto")
