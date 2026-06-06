"""
Servicio de pedidos — crear, listar, actualizar pedidos.
"""
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.pedido import Pedido
from app.schemas import PedidoCreate


async def create_pedido(
    db: AsyncSession, data: PedidoCreate
) -> Pedido:
    """Crea un nuevo pedido con sus items y calcula total."""
    ...


async def get_pedidos_cliente(
    db: AsyncSession, cliente_id: int
) -> list[Pedido]:
    """Lista pedidos de un cliente."""
    ...


async def get_pedido(db: AsyncSession, pedido_id: int) -> Pedido | None:
    """Obtiene detalle de un pedido."""
    ...


async def update_estado(
    db: AsyncSession, pedido_id: int, estado: str
) -> Pedido | None:
    """Actualiza el estado de un pedido."""
    ...


async def get_pedidos_pendientes(db: AsyncSession) -> list[Pedido]:
    """Lista todos los pedidos pendientes (para el vendedor)."""
    ...
