import re
from dataclasses import dataclass, field

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models.producto import Producto
from app.models.precio_lista import PrecioLista
from app.models.cliente import Cliente


@dataclass
class ParsedItem:
    cantidad: int
    texto_original: str
    producto: Producto | None = None
    precio_unitario: float | None = None
    alternativos: list[Producto] = field(default_factory=list)
    no_encontrado: bool = False


@dataclass
class ParseResult:
    items: list[ParsedItem]
    ambiguos: list[ParsedItem]
    no_encontrados: list[ParsedItem]
    total: float = 0.0


CANTIDAD_NOMBRE = re.compile(
    r"(\d{1,4})\s*(?:x |de |de\s+)?(.+)",
    re.IGNORECASE,
)
NOMBRE_CANTIDAD = re.compile(
    r"(.+?)\s+(\d{1,4})\s*$",
    re.IGNORECASE,
)


def split_mensaje(texto: str) -> list[ParsedItem]:
    chunks = re.split(r"\s*[,;]\s+|\s+y\s+|\n", texto.strip())
    parsed = []

    for chunk in chunks:
        chunk = chunk.strip()
        if not chunk or len(chunk) < 2:
            continue

        cantidad = 1
        nombre = chunk

        m = CANTIDAD_NOMBRE.match(chunk)
        if m:
            cantidad = int(m.group(1))
            nombre = m.group(2).strip()
        else:
            m = NOMBRE_CANTIDAD.search(chunk)
            if m:
                nombre = m.group(1).strip()
                cantidad = int(m.group(2))

        parsed.append(ParsedItem(cantidad=cantidad, texto_original=nombre))

    return parsed


async def buscar_productos(
    db: AsyncSession, texto: str
) -> list[Producto]:
    query = texto.lower().strip()
    result = await db.execute(
        select(Producto)
        .where(Producto.nombre.ilike(f"%{query}%"))
        .where(Producto.activo == True)
    )
    return list(result.scalars().all())


async def get_precio_lista(
    db: AsyncSession, lista_id: int, producto_id: int
) -> float | None:
    result = await db.execute(
        select(PrecioLista.precio)
        .where(PrecioLista.lista_id == lista_id)
        .where(PrecioLista.producto_id == producto_id)
    )
    row = result.one_or_none()
    return float(row[0]) if row else None


async def parse_pedido(
    db: AsyncSession,
    texto: str,
    cliente_id: int,
) -> ParseResult:
    parsed = split_mensaje(texto)

    cliente = await db.get(Cliente, cliente_id)
    lista_id = cliente.lista_precio_id if cliente else None

    encontrados: list[ParsedItem] = []
    ambiguos: list[ParsedItem] = []
    no_encontrados: list[ParsedItem] = []

    for item in parsed:
        matches = await buscar_productos(db, item.texto_original)

        if len(matches) == 0:
            item.no_encontrado = True
            no_encontrados.append(item)
        elif len(matches) == 1:
            item.producto = matches[0]
            if lista_id:
                precio = await get_precio_lista(db, lista_id, item.producto.id)
                item.precio_unitario = precio if precio else float(item.producto.precio_venta)
            else:
                item.precio_unitario = float(item.producto.precio_venta)
            encontrados.append(item)
        else:
            item.alternativos = matches
            ambiguos.append(item)

    total = sum(
        (item.precio_unitario or 0) * item.cantidad
        for item in encontrados
    )

    return ParseResult(
        items=encontrados,
        ambiguos=ambiguos,
        no_encontrados=no_encontrados,
        total=total,
    )
