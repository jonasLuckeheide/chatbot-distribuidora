"""
Servicio de catálogo — CRUD de productos, categorías y listas de precios.
"""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.models.categoria import Categoria
from app.models.producto import Producto
from app.models.lista_precio import ListaPrecio
from app.models.precio_lista import PrecioLista


async def get_categorias(db: AsyncSession) -> list[Categoria]:
    result = await db.execute(
        select(Categoria).where(Categoria.activo == True).order_by(Categoria.nombre)
    )
    return list(result.scalars().all())


async def get_productos(db: AsyncSession, categoria_id: int) -> list[Producto]:
    result = await db.execute(
        select(Producto)
        .where(Producto.categoria_id == categoria_id)
        .where(Producto.activo == True)
        .order_by(Producto.nombre)
    )
    return list(result.scalars().all())


async def get_producto(db: AsyncSession, producto_id: int) -> Producto | None:
    return await db.get(Producto, producto_id)


async def search_productos(db: AsyncSession, query: str) -> list[Producto]:
    result = await db.execute(
        select(Producto)
        .where(Producto.nombre.ilike(f"%{query}%"))
        .where(Producto.activo == True)
        .order_by(Producto.nombre)
        .limit(20)
    )
    return list(result.scalars().all())


async def get_precios_lista(
    db: AsyncSession, lista_id: int
) -> dict[int, float]:
    """Devuelve un dict {producto_id: precio} para una lista de precios."""
    result = await db.execute(
        select(PrecioLista).where(PrecioLista.lista_id == lista_id)
    )
    precios_lista = result.scalars().all()
    return {p.producto_id: float(p.precio) for p in precios_lista}


async def get_precio_producto(
    db: AsyncSession, lista_id: int, producto_id: int
) -> float:
    """Devuelve el precio de un producto en una lista. Si no tiene,
    usa el precio base del producto."""
    result = await db.execute(
        select(PrecioLista.precio)
        .where(PrecioLista.lista_id == lista_id)
        .where(PrecioLista.producto_id == producto_id)
    )
    row = result.one_or_none()
    if row:
        return float(row[0])

    producto = await db.get(Producto, producto_id)
    return float(producto.precio_venta) if producto else 0.0


async def get_listas_precio(db: AsyncSession) -> list[ListaPrecio]:
    result = await db.execute(
        select(ListaPrecio).where(ListaPrecio.activo == True)
    )
    return list(result.scalars().all())


async def set_precio_lista(
    db: AsyncSession, lista_id: int, producto_id: int, precio: float
) -> PrecioLista:
    result = await db.execute(
        select(PrecioLista)
        .where(PrecioLista.lista_id == lista_id)
        .where(PrecioLista.producto_id == producto_id)
    )
    existing = result.scalar_one_or_none()

    if existing:
        existing.precio = precio
        return existing
    else:
        pl = PrecioLista(lista_id=lista_id, producto_id=producto_id, precio=precio)
        db.add(pl)
        return pl
