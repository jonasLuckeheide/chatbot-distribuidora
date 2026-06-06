import re
from enum import StrEnum
from dataclasses import dataclass, field

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.models.cliente import Cliente
from app.models.pedido import Pedido
from app.schemas import PedidoCreate, PedidoItemCreate
from app.services import parser, catalog, orders, finance
from app.services.whatsapp import whatsapp_client
from app.core.app_logging import get_logger

log = get_logger("conversation")


class State(StrEnum):
    NUEVO = "nuevo"
    MENU = "menu"
    ESPERANDO_PEDIDO = "esperando_pedido"
    CONFIRMAR = "confirmar"


@dataclass
class Session:
    phone: str
    state: State = State.NUEVO
    cliente_id: int | None = None
    pedido_parseado: parser.ParseResult | None = None


class ConversationManager:
    def __init__(self):
        self._sessions: dict[str, Session] = {}

    def get_session(self, phone: str) -> Session:
        if phone not in self._sessions:
            self._sessions[phone] = Session(phone=phone)
        return self._sessions[phone]

    async def handle_message(
        self, db: AsyncSession, phone: str, text: str
    ) -> str | None:
        if not text:
            return None

        session = self.get_session(phone)
        text = text.strip()

        # Comandos del vendedor
        if phone == settings.VENDEDOR_WHATSAPP and text.startswith("/"):
            return await self._handle_vendor_command(db, text)

        # Comando del cliente para ver pedidos/saldo
        if text.lower() in ("mis pedidos", "mis pedidos anteriores", "pedidos"):
            return await self._show_mis_pedidos(db, session)

        if text.lower() in ("mi saldo", "mi cuenta", "cuanto debo", "saldo"):
            return await self._show_mi_saldo(db, session)

        # Flujo normal
        if text.lower() in ("menu", "menú", "inicio", "volver"):
            return await self._show_menu(db, session)

        if session.state == State.NUEVO:
            return await self._registrar_cliente(db, session, text)

        if session.state == State.MENU:
            if text.lower() in ("1", "nuevo pedido", "pedido", "hacer pedido"):
                return await self._iniciar_pedido(session)
            elif text.lower() in ("2", "mis pedidos"):
                return await self._show_mis_pedidos(db, session)
            elif text.lower() in ("3", "mi saldo", "saldo"):
                return await self._show_mi_saldo(db, session)
            elif text.lower() in ("4", "catalogo", "catálogo", "ver catalogo"):
                return (
                    "Abri el catálogo de WhatsApp Business tocando el nombre "
                    "de este chat > Catálogo. Ahi podes ver todos los productos "
                    "con fotos y precios. Cuando tengas tu lista, enviamela y "
                    "te armo el pedido.\n\nEjemplo: '3 Detergente, 2 Lavandina'"
                )
            else:
                return await self._iniciar_pedido(session)

        if session.state == State.ESPERANDO_PEDIDO:
            return await self._procesar_pedido_texto(db, session, text)

        if session.state == State.CONFIRMAR:
            return await self._confirmar_o_rechazar(db, session, text)

        return await self._show_menu(db, session)

    async def _registrar_cliente(
        self, db: AsyncSession, session: Session, text: str
    ) -> str:
        cliente = await db.execute(
            select(Cliente).where(Cliente.telefono == session.phone)
        )
        cliente = cliente.scalar_one_or_none()

        if cliente:
            session.cliente_id = cliente.id
            session.state = State.MENU
            return (
                f"Hola de nuevo {cliente.nombre}! Bienvenido/a.\n\n"
                "Escribi tu pedido con cantidades y productos (ej: '3 Detergente, 2 Lavandina'), "
                "o 'menu' para ver las opciones."
            )

        session.state = State.ESPERANDO_PEDIDO
        session.cliente_id = None
        return (
            "Hola! Soy el bot de pedidos. No encuentro tu numero registrado.\n\n"
            "Mandame tu pedido igual con cantidades y productos "
            "y en breve Joni te contacta para confirmar.\n\n"
            "Ejemplo: '3 Detergente, 2 Lavandina, 1 Jabon en Polvo'"
        )

    async def _show_menu(
        self, db: AsyncSession, session: Session
    ) -> str:
        session.state = State.MENU
        session.pedido_parseado = None

        cliente = ""
        if session.cliente_id:
            c = await db.get(Cliente, session.cliente_id)
            if c:
                cliente = f" Hola {c.nombre}!"

        return (
            f"{cliente}\n"
            "Que queres hacer?\n\n"
            "1. Hacer un pedido nuevo\n"
            "2. Ver mis pedidos\n"
            "3. Consultar mi saldo\n"
            "4. Ver catalogo\n\n"
            "O manda tu lista de productos: '3 Detergente, 2 Lavandina'"
        )

    async def _iniciar_pedido(self, session: Session) -> str:
        session.state = State.ESPERANDO_PEDIDO
        session.pedido_parseado = None
        return (
            "Dale! Enviame tu lista de productos con cantidades.\n\n"
            "Ejemplo: '3 Detergente Ala, 2 Lavandina 1L, 1 Papel Higienico x4'\n\n"
            "Separa cada producto con coma, 'y', o un salto de linea."
        )

    async def _procesar_pedido_texto(
        self, db: AsyncSession, session: Session, text: str
    ) -> str:
        if not session.cliente_id:
            await whatsapp_client.send_text(
                settings.VENDEDOR_WHATSAPP,
                f"CLIENTE NO REGISTRADO ({session.phone}) quiere:\n\n{text}",
            )
            session.state = State.MENU
            return (
                "Gracias! Joni ya recibio tu pedido y te va a contactar "
                "para confirmarlo. Cualquier cosa escribi 'menu'."
            )

        result = await parser.parse_pedido(db, text, session.cliente_id)

        if result.no_encontrados and not result.items and not result.ambiguos:
            nombres = [i.texto_original for i in result.no_encontrados]
            return (
                f"No encontre: {', '.join(nombres)}\n\n"
                "Revisa el catalogo de WhatsApp tocando el nombre del chat > Catalogo.\n"
                "Tambien podes intentar con otro nombre o escribir 'menu' para volver."
            )

        respuesta = ""
        if result.items:
            respuesta += "Encontre estos productos:\n\n"
            for item in result.items:
                subtotal = (item.precio_unitario or 0) * item.cantidad
                respuesta += (
                    f"- {item.cantidad}x {item.producto.nombre} "
                    f"= ${subtotal:,.0f}\n"
                )

        if result.ambiguos:
            respuesta += "\nCon estos no estoy seguro, se cual es?\n"
            for item in result.ambiguos:
                opts = ", ".join(a.nombre for a in item.alternativos)
                respuesta += f"- '{item.texto_original}' → {opts}\n"

        if not result.items and result.ambiguos:
            respuesta += "\nRespondeme con el nombre exacto del que queres."
            return respuesta

        if result.total > 0:
            respuesta += f"\nTotal: ${result.total:,.0f}"

        session.pedido_parseado = result
        session.state = State.CONFIRMAR
        respuesta += "\n\nConfirmas el pedido? (si / no / modificar)"
        return respuesta

    async def _confirmar_o_rechazar(
        self, db: AsyncSession, session: Session, text: str
    ) -> str:
        if not text or not session.pedido_parseado:
            session.state = State.MENU
            return await self._show_menu(db, session)

        text_lower = text.lower().strip()

        if text_lower in ("si", "si", "s", "ok", "dale", "confirmo", "confirmar"):
            return await self._crear_pedido(db, session)

        if text_lower in ("no", "cancelar", "cancelar pedido", "n"):
            session.pedido_parseado = None
            session.state = State.MENU
            return "Pedido cancelado. Escribi 'menu' para ver las opciones."

        if text_lower in ("modificar", "cambiar", "editar"):
            session.state = State.ESPERANDO_PEDIDO
            return "Dale, mandame de nuevo la lista modificada."

        return "Responde 'si' para confirmar, 'no' para cancelar, o 'modificar' para cambiar."

    async def _crear_pedido(
        self, db: AsyncSession, session: Session
    ) -> str:
        result = session.pedido_parseado

        # Verificar limite de credito
        ok, msg = await finance.verificar_limite_credito(
            db, session.cliente_id, result.total
        )

        items_data = [
            PedidoItemCreate(
                producto_id=item.producto.id,
                cantidad=item.cantidad,
                precio_unitario=item.precio_unitario,
            )
            for item in result.items
        ]

        pedido = await orders.create_pedido(
            db,
            PedidoCreate(cliente_id=session.cliente_id, items=items_data),
        )

        session.pedido_parseado = None
        session.state = State.MENU

        respuesta = (
            f"Pedido #{pedido.id} creado!\n"
            f"Total: ${float(pedido.total):,.0f}\n"
            f"Estado: pendiente de revision\n\n"
        )

        if not ok:
            respuesta += (
                f"ATENCION: {msg}\n"
                "Tu pedido queda pendiente hasta que Joni lo revise.\n\n"
            )
        else:
            respuesta += "Joni lo va a revisar y te avisa cuando este confirmado.\n\n"

        respuesta += "Escribi 'menu' para volver al inicio."

        # Notificar al vendedor
        cliente = await db.get(Cliente, session.cliente_id)
        items_count = len(items_data)
        await whatsapp_client.send_text(
            settings.VENDEDOR_WHATSAPP,
            (
                f"NUEVO PEDIDO #{pedido.id}\n"
                f"Cliente: {cliente.nombre} ({cliente.telefono})\n"
                f"Items: {items_count}\n"
                f"Total: ${float(pedido.total):,.0f}\n"
                f"Estado: {'PENDIENTE REVISION (credito excedido)' if not ok else 'pendiente'}\n\n"
                "Usa /pedido %d para ver el detalle" % pedido.id
            ),
        )

        return respuesta

    async def _show_mis_pedidos(
        self, db: AsyncSession, session: Session
    ) -> str:
        if not session.cliente_id:
            return "Primero necesito saber quien sos. Enviame tu nombre y negocio."

        result = await orders.get_pedidos_cliente(db, session.cliente_id, limit=5)

        if not result:
            return "No tenes pedidos registrados. Escribi tu pedido para empezar!"

        respuesta = "Tus ultimos pedidos:\n\n"
        for p in result:
            items_count = len(p.items) if p.items else 0
            respuesta += (
                f"#{p.id} - {p.creado_en.strftime('%d/%m')} - "
                f"{items_count} items - ${float(p.total):,.0f} - "
                f"{p.estado}\n"
            )

        respuesta += "\nEscribi 'menu' para volver."
        return respuesta

    async def _show_mi_saldo(
        self, db: AsyncSession, session: Session
    ) -> str:
        if not session.cliente_id:
            return "Primero necesito saber quien sos. Enviame tu nombre y negocio."

        cuenta = await finance.get_cuenta_corriente(db, session.cliente_id)

        deuda = cuenta["saldo_deudor"]
        limite = cuenta["limite_credito"]

        respuesta = f"Tu cuenta corriente:\n\nSaldo deudor: ${deuda:,.0f}\n"

        if limite:
            disponible = limite - deuda
            respuesta += (
                f"Limite de credito: ${limite:,.0f}\n"
                f"Disponible: ${disponible:,.0f}\n"
            )

        if deuda == 0:
            respuesta += "\nNo tenes deuda pendiente."

        respuesta += "\nEscribi 'menu' para volver."
        return respuesta

    async def _handle_vendor_command(
        self, db: AsyncSession, text: str
    ) -> str:
        text = text.strip()

        if text.startswith("/pedidos"):
            return await self._cmd_pedidos_pendientes(db)

        m = re.match(r"^/pedido\s+(\d+)", text)
        if m:
            return await self._cmd_pedido_detalle(db, int(m.group(1)))

        m = re.match(r"^/aprobar\s+(\d+)", text)
        if m:
            return await self._cmd_aprobar(db, int(m.group(1)))

        m = re.match(r"^/cancelar\s+(\d+)\s*(.*)", text)
        if m:
            motivo = m.group(2).strip() or "Sin motivo"
            return await self._cmd_cancelar(db, int(m.group(1)), motivo)

        m = re.match(r"^/pago\s+(.+?)\s+(\d+(?:\.\d+)?)\s*(.*)", text)
        if m:
            nombre = m.group(1).strip()
            monto = float(m.group(2))
            obs = m.group(3).strip() or None
            return await self._cmd_pago(db, nombre, monto, obs)

        m = re.match(r"^/cliente\s+(.+)", text)
        if m:
            return await self._cmd_cliente(db, m.group(1).strip())

        return (
            "Comandos disponibles:\n"
            "/pedidos - Ver pedidos pendientes\n"
            "/pedido N - Detalle de pedido\n"
            "/aprobar N - Aprobar pedido\n"
            "/cancelar N motivo - Cancelar pedido\n"
            "/pago Cliente 5000 - Registrar pago\n"
            "/cliente Nombre - Ver cuenta corriente"
        )

    async def _cmd_pedidos_pendientes(self, db: AsyncSession) -> str:
        result = await orders.get_pedidos_pendientes(db)
        if not result:
            return "No hay pedidos pendientes."

        respuesta = "Pedidos pendientes:\n\n"
        for p in result:
            cliente = await db.get(Cliente, p.cliente_id)
            nombre = cliente.nombre if cliente else "?"
            items_count = len(p.items) if p.items else 0
            respuesta += (
                f"#{p.id} - {nombre} - {items_count} items - "
                f"${float(p.total):,.0f} - {p.creado_en.strftime('%d/%m %H:%M')}\n"
            )

        respuesta += "\nUsa /pedido N para ver detalle, /aprobar N o /cancelar N."
        return respuesta

    async def _cmd_pedido_detalle(
        self, db: AsyncSession, pedido_id: int
    ) -> str:
        pedido = await orders.get_pedido(db, pedido_id)
        if not pedido:
            return f"Pedido #{pedido_id} no encontrado."

        cliente = pedido.cliente
        respuesta = (
            f"Pedido #{pedido.id} - {pedido.estado}\n"
            f"Cliente: {cliente.nombre} ({cliente.telefono})\n"
            f"Fecha: {pedido.creado_en.strftime('%d/%m/%Y %H:%M')}\n\n"
            "Items:\n"
        )

        for item in pedido.items:
            prod = item.producto
            nombre = prod.nombre if prod else f"Producto #{item.producto_id}"
            subtotal = item.cantidad * float(item.precio_unitario)
            respuesta += (
                f"  {item.cantidad}x {nombre} - "
                f"${float(item.precio_unitario):,.0f} c/u = ${subtotal:,.0f}\n"
            )

        respuesta += f"\nTotal: ${float(pedido.total):,.0f}"

        if pedido.estado in ("pendiente", "revisando"):
            respuesta += "\n\nAcciones: /aprobar %d | /cancelar %d motivo" % (pedido.id, pedido.id)

        return respuesta

    async def _cmd_aprobar(
        self, db: AsyncSession, pedido_id: int
    ) -> str:
        pedido = await orders.update_estado(db, pedido_id, "confirmado")
        if not pedido:
            return f"Pedido #{pedido_id} no encontrado."

        cliente = await db.get(Cliente, pedido.cliente_id)

        if cliente:
            await whatsapp_client.send_text(
                cliente.telefono,
                f"Tu pedido #{pedido.id} fue APROBADO y ya esta en camino!\n"
                f"Total: ${float(pedido.total):,.0f}\n\n"
                "Gracias por tu compra!",
            )

        return f"Pedido #{pedido_id} aprobado. Cliente notificado."

    async def _cmd_cancelar(
        self, db: AsyncSession, pedido_id: int, motivo: str
    ) -> str:
        pedido = await orders.update_estado(
            db, pedido_id, "cancelado", motivo
        )
        if not pedido:
            return f"Pedido #{pedido_id} no encontrado."

        cliente = await db.get(Cliente, pedido.cliente_id)

        if cliente:
            await whatsapp_client.send_text(
                cliente.telefono,
                f"Tu pedido #{pedido.id} fue cancelado.\n"
                f"Motivo: {motivo}\n\n"
                "Escribi 'menu' para hacer otro pedido.",
            )

        return f"Pedido #{pedido_id} cancelado: {motivo}"

    async def _cmd_pago(
        self,
        db: AsyncSession,
        nombre: str,
        monto: float,
        observacion: str | None,
    ) -> str:
        from sqlalchemy import select
        result = await db.execute(
            select(Cliente)
            .where(Cliente.nombre.ilike(f"%{nombre}%"))
            .where(Cliente.activo == True)
        )
        clientes = result.scalars().all()

        if not clientes:
            return f"No encontre clientes con '{nombre}'."
        if len(clientes) > 1:
            nombres = ", ".join(c.nombre for c in clientes)
            return f"Varios clientes coinciden: {nombres}. Se mas especifico."

        cliente = clientes[0]
        pago = await finance.registrar_pago(
            db, cliente.id, monto, "Efectivo", observacion
        )

        cuenta = await finance.get_cuenta_corriente(db, cliente.id)
        return (
            f"Pago registrado: ${monto:,.0f} de {cliente.nombre}\n"
            f"Nuevo saldo: ${cuenta['saldo_deudor']:,.0f}"
        )

    async def _cmd_cliente(
        self, db: AsyncSession, nombre: str
    ) -> str:
        from sqlalchemy import select
        result = await db.execute(
            select(Cliente)
            .where(Cliente.nombre.ilike(f"%{nombre}%"))
            .where(Cliente.activo == True)
        )
        clientes = result.scalars().all()

        if not clientes:
            return f"No encontre clientes con '{nombre}'."
        if len(clientes) > 1:
            nombres = ", ".join(c.nombre for c in clientes)
            return f"Varios clientes coinciden: {nombres}. Se mas especifico."

        cliente = clientes[0]
        cuenta = await finance.get_cuenta_corriente(db, cliente.id)

        lista = ""
        if cliente.lista_precio_id:
            from app.models.lista_precio import ListaPrecio
            lp = await db.get(ListaPrecio, cliente.lista_precio_id)
            if lp:
                lista = f" ({lp.nombre})"

        respuesta = (
            f"{cliente.nombre} - {cliente.negocio or 'Sin negocio'}\n"
            f"Telefono: {cliente.telefono}\n"
            f"Lista de precios: {cliente.lista_precio_id or 'Base'}{lista}\n"
            f"Saldo deudor: ${cuenta['saldo_deudor']:,.0f}\n"
        )

        if cuenta["limite_credito"]:
            respuesta += f"Limite: ${cuenta['limite_credito']:,.0f}\n"
            disponible = cuenta["limite_credito"] - cuenta["saldo_deudor"]
            respuesta += f"Disponible: ${disponible:,.0f}\n"

        if cuenta["ultimos_pagos"]:
            respuesta += "\nUltimos pagos:\n"
            for p in cuenta["ultimos_pagos"][:5]:
                respuesta += (
                    f"  {p['fecha'].strftime('%d/%m')} - "
                    f"${p['monto']:,.0f} - {p['metodo_pago']}\n"
                )

        pedidos_cliente = await orders.get_pedidos_cliente(db, cliente.id, limit=5)
        if pedidos_cliente:
            respuesta += "\nUltimos pedidos:\n"
            for p in pedidos_cliente:
                respuesta += (
                    f"  #{p.id} - {p.creado_en.strftime('%d/%m')} - "
                    f"${float(p.total):,.0f} - {p.estado}\n"
                )

        return respuesta


conversation_manager = ConversationManager()
