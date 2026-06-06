"""
Servicio de pedidos — crear, listar, aprobar, cancelar.
"""
from datetime import datetime, timezone

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload

from app.models.pedido import Pedido
from app.models.pedido_item import PedidoItem
from app.models.producto import Producto
from app.models.cliente import Cliente
from app.schemas import PedidoCreate
from app.services.catalog import get_precio_producto
from app.services.finance import actualizar_saldo_deudor


async def create_pedido(
    db: AsyncSession, data: PedidoCreate
) -> Pedido:
    """Crea un nuevo pedido con sus items. Calcula total con precios
    de la lista del cliente."""
    cliente = await db.get(Cliente, data.cliente_id)
    lista_id = cliente.lista_precio_id if cliente else None

    pedido = Pedido(
        cliente_id=data.cliente_id,
        estado="pendiente",
        total=0,
    )
    db.add(pedido)
    await db.flush()

    total = 0.0
    for item_data in data.items:
        if lista_id:
            precio = await get_precio_producto(
                db, lista_id, item_data.producto_id
            )
        else:
            producto = await db.get(Producto, item_data.producto_id)
            precio = float(producto.precio_venta) if producto else 0

        item = PedidoItem(
            pedido_id=pedido.id,
            producto_id=item_data.producto_id,
            cantidad=item_data.cantidad,
            precio_unitario=precio,
        )
        db.add(item)
        total += precio * item_data.cantidad

    pedido.total = total
    await db.flush()

    await actualizar_saldo_deudor(db, data.cliente_id, total)

    return pedido


async def get_pedido(db: AsyncSession, pedido_id: int) -> Pedido | None:
    result = await db.execute(
        select(Pedido)
        .options(
            selectinload(Pedido.items).selectinload(PedidoItem.producto),
            selectinload(Pedido.cliente),
        )
        .where(Pedido.id == pedido_id)
    )
    return result.scalar_one_or_none()


async def get_pedidos_cliente(
    db: AsyncSession, cliente_id: int, limit: int = 10
) -> list[Pedido]:
    result = await db.execute(
        select(Pedido)
        .options(selectinload(Pedido.items))
        .where(Pedido.cliente_id == cliente_id)
        .order_by(Pedido.creado_en.desc())
        .limit(limit)
    )
    return list(result.scalars().all())


async def get_pedidos_pendientes(db: AsyncSession) -> list[Pedido]:
    result = await db.execute(
        select(Pedido)
        .options(selectinload(Pedido.items), selectinload(Pedido.cliente))
        .where(Pedido.estado.in_(["pendiente", "revisando"]))
        .order_by(Pedido.creado_en.asc())
    )
    return list(result.scalars().all())


async def update_estado(
    db: AsyncSession,
    pedido_id: int,
    estado: str,
    motivo: str | None = None,
) -> Pedido | None:
    pedido = await db.get(Pedido, pedido_id)
    if not pedido:
        return None

    pedido.estado = estado
    pedido.actualizado_en = datetime.now(timezone.utc).replace(tzinfo=None)

    if estado == "cancelado" and motivo:
        pedido.motivo_cancelacion = motivo
        await actualizar_saldo_deudor(db, pedido.cliente_id, -float(pedido.total))

    await db.flush()
    return pedido


async def get_pedidos_count_estado(db: AsyncSession) -> dict[str, int]:
    result = await db.execute(
        select(Pedido.estado, func.count(Pedido.id))
        .group_by(Pedido.estado)
    )
    return {row[0]: row[1] for row in result.all()}
