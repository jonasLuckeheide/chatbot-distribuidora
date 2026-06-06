"""
Servicio de catálogo — CRUD de productos y categorías.
"""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.models.categoria import Categoria
from app.models.producto import Producto


async def get_categorias(db: AsyncSession) -> list[Categoria]:
    """Devuelve todas las categorías activas."""
    ...


async def get_productos(db: AsyncSession, categoria_id: int) -> list[Producto]:
    """Devuelve productos activos de una categoría."""
    ...


async def get_producto(db: AsyncSession, producto_id: int) -> Producto | None:
    """Devuelve un producto por ID."""
    ...


async def search_productos(db: AsyncSession, query: str) -> list[Producto]:
    """Busca productos por nombre."""
    ...
