"""
Importa todos los modelos para que Base.metadata.create_all() los detecte.
Mismo patrón que kito-pos.
"""
from app.models.base import Base
from app.models.categoria import Categoria
from app.models.producto import Producto
from app.models.cliente import Cliente
from app.models.lista_precio import ListaPrecio
from app.models.precio_lista import PrecioLista
from app.models.pedido import Pedido
from app.models.pedido_item import PedidoItem
from app.models.pago_cliente import PagoCliente

__all__ = [
    "Base",
    "Categoria",
    "Producto",
    "Cliente",
    "ListaPrecio",
    "PrecioLista",
    "Pedido",
    "PedidoItem",
    "PagoCliente",
]
