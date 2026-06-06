"""
Servicio de cuenta corriente — pagos, deuda, límite de crédito.
"""
from decimal import Decimal

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.models.cliente import Cliente
from app.models.pago_cliente import PagoCliente
from app.models.pedido import Pedido


async def registrar_pago(
    db: AsyncSession,
    cliente_id: int,
    monto: float,
    metodo_pago: str = "Efectivo",
    observacion: str | None = None,
) -> PagoCliente:
    pago = PagoCliente(
        cliente_id=cliente_id,
        monto=Decimal(str(monto)),
        metodo_pago=metodo_pago,
        observacion=observacion,
    )
    db.add(pago)
    await db.flush()

    cliente = await db.get(Cliente, cliente_id)
    if cliente:
        cliente.saldo_deudor = Decimal(
            str(max(0, float(cliente.saldo_deudor) - monto))
        )
        await db.flush()

    return pago


async def actualizar_saldo_deudor(
    db: AsyncSession, cliente_id: int, delta: float
) -> None:
    if delta == 0:
        return
    cliente = await db.get(Cliente, cliente_id)
    if cliente:
        nuevo = max(0, float(cliente.saldo_deudor) + delta)
        cliente.saldo_deudor = Decimal(str(nuevo))
        await db.flush()


async def get_cuenta_corriente(
    db: AsyncSession, cliente_id: int
) -> dict:
    cliente = await db.get(Cliente, cliente_id)
    if not cliente:
        return {}

    pagos_result = await db.execute(
        select(PagoCliente)
        .where(PagoCliente.cliente_id == cliente_id)
        .order_by(PagoCliente.fecha.desc())
        .limit(10)
    )
    pagos = list(pagos_result.scalars().all())

    pedidos_pendientes = await db.execute(
        select(func.coalesce(func.sum(Pedido.total), 0))
        .where(Pedido.cliente_id == cliente_id)
        .where(Pedido.estado == "pendiente")
    )
    pendiente_total = float(pedidos_pendientes.scalar() or 0)

    return {
        "cliente_id": cliente.id,
        "cliente_nombre": cliente.nombre,
        "saldo_deudor": float(cliente.saldo_deudor),
        "limite_credito": float(cliente.limite_credito) if cliente.limite_credito else None,
        "pendiente_actual": pendiente_total,
        "ultimos_pagos": [
            {
                "id": p.id,
                "monto": float(p.monto),
                "metodo_pago": p.metodo_pago,
                "fecha": p.fecha,
                "observacion": p.observacion,
            }
            for p in pagos
        ],
    }


async def verificar_limite_credito(
    db: AsyncSession, cliente_id: int, monto_pedido: float
) -> tuple[bool, str]:
    cliente = await db.get(Cliente, cliente_id)
    if not cliente:
        return False, "Cliente no encontrado"

    if cliente.limite_credito is None:
        return True, ""

    saldo_actual = float(cliente.saldo_deudor)
    limite = float(cliente.limite_credito)

    if saldo_actual + monto_pedido > limite:
        return False, (
            f"Tu límite de crédito es ${limite:,.0f}. "
            f"Tu deuda actual es ${saldo_actual:,.0f}. "
            f"Este pedido de ${monto_pedido:,.0f} excede tu límite."
        )

    return True, ""
