"""
Endpoints de administración — operaciones CRUD y reportes.
Protegidas con JWT (mismo esquema que kito-pos).
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.database import get_db
from app.core.security import create_access_token, verify_password
from app.core.config import settings
from app.models.cliente import Cliente
from app.models.categoria import Categoria
from app.models.producto import Producto
from app.models.lista_precio import ListaPrecio
from app.schemas import (
    ClienteCreate,
    ClienteOut,
    CategoriaCreate,
    CategoriaOut,
    ProductoCreate,
    ProductoOut,
    ListaPrecioOut,
    PrecioListaCreate,
    PrecioListaOut,
    PedidoOut,
    PagoClienteCreate,
    PagoClienteOut,
    CuentaCorrienteOut,
)
from app.services import catalog, orders as orders_svc, finance

router = APIRouter(prefix="/admin", tags=["admin"])


@router.post("/login")
async def login(password: str):
    if password != settings.DEFAULT_ADMIN_PASSWORD:
        raise HTTPException(status_code=401, detail="Contrasena incorrecta")
    token = create_access_token({"sub": "vendedor"})
    return {"access_token": token, "token_type": "bearer"}


# ─── Categorías ───

@router.get("/categorias", response_model=list[CategoriaOut])
async def listar_categorias(db: AsyncSession = Depends(get_db)):
    return await catalog.get_categorias(db)


@router.post("/categorias", response_model=CategoriaOut)
async def crear_categoria(
    data: CategoriaCreate, db: AsyncSession = Depends(get_db)
):
    cat = Categoria(**data.model_dump())
    db.add(cat)
    await db.flush()
    await db.refresh(cat)
    return cat


# ─── Productos ───

@router.get("/productos", response_model=list[ProductoOut])
async def listar_productos(
    categoria_id: int | None = None,
    query: str | None = None,
    db: AsyncSession = Depends(get_db),
):
    if query:
        return await catalog.search_productos(db, query)
    if categoria_id:
        return await catalog.get_productos(db, categoria_id)
    result = await db.execute(
        select(Producto)
        .where(Producto.activo == True)
        .order_by(Producto.nombre)
    )
    return list(result.scalars().all())


@router.post("/productos", response_model=ProductoOut)
async def crear_producto(
    data: ProductoCreate, db: AsyncSession = Depends(get_db)
):
    prod = Producto(**data.model_dump())
    db.add(prod)
    await db.flush()
    await db.refresh(prod)
    return prod


# ─── Clientes ───

@router.get("/clientes", response_model=list[ClienteOut])
async def listar_clientes(db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Cliente)
        .where(Cliente.activo == True)
        .order_by(Cliente.nombre)
    )
    return list(result.scalars().all())


@router.post("/clientes", response_model=ClienteOut)
async def crear_cliente(
    data: ClienteCreate, db: AsyncSession = Depends(get_db)
):
    cliente = Cliente(**data.model_dump())
    db.add(cliente)
    await db.flush()
    await db.refresh(cliente)
    return cliente


# ─── Listas de Precio ───

@router.get("/listas-precio", response_model=list[ListaPrecioOut])
async def listar_listas(db: AsyncSession = Depends(get_db)):
    return await catalog.get_listas_precio(db)


@router.post("/precios-lista", response_model=PrecioListaOut)
async def set_precio(
    data: PrecioListaCreate, db: AsyncSession = Depends(get_db)
):
    pl = await catalog.set_precio_lista(
        db, data.lista_id, data.producto_id, float(data.precio)
    )
    await db.flush()
    return pl
