"""
Schemas Pydantic 2 para request/response.
Mismo patrón que kito-pos (schemas/).
"""
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, Field


# ─── Categoria ───
class CategoriaCreate(BaseModel):
    nombre: str = Field(..., min_length=2, max_length=100)
    descripcion: str | None = None


class CategoriaOut(CategoriaCreate):
    id: int
    activo: bool

    model_config = {"from_attributes": True}


# ─── Producto ───
class ProductoCreate(BaseModel):
    nombre: str = Field(..., min_length=2, max_length=200)
    descripcion: str | None = None
    precio_venta: Decimal = Field(..., gt=0)
    categoria_id: int
    unidad: str = "uni"
    codigo_barras: str | None = None


class ProductoOut(BaseModel):
    id: int
    nombre: str
    descripcion: str | None = None
    precio_venta: Decimal
    categoria_id: int
    unidad: str
    codigo_barras: str | None = None
    activo: bool
    categoria: "CategoriaOut | None" = None

    model_config = {"from_attributes": True}


class ProductoSearchResult(BaseModel):
    id: int
    nombre: str
    precio_venta: Decimal
    unidad: str

    model_config = {"from_attributes": True}


# ─── ListaPrecio ───
class ListaPrecioCreate(BaseModel):
    nombre: str = Field(..., min_length=2, max_length=100)
    margen_porcentaje: Decimal = Decimal("0")


class ListaPrecioOut(ListaPrecioCreate):
    id: int
    activo: bool

    model_config = {"from_attributes": True}


# ─── PrecioLista ───
class PrecioListaCreate(BaseModel):
    lista_id: int
    producto_id: int
    precio: Decimal = Field(..., gt=0)


class PrecioListaOut(BaseModel):
    id: int
    lista_id: int
    producto_id: int
    precio: Decimal

    model_config = {"from_attributes": True}


class PrecioListaDetalle(BaseModel):
    producto_id: int
    producto_nombre: str
    precio: Decimal
    unidad: str

    model_config = {"from_attributes": True}


# ─── Cliente ───
class ClienteCreate(BaseModel):
    nombre: str = Field(..., min_length=2, max_length=200)
    telefono: str = Field(..., min_length=8, max_length=20)
    negocio: str | None = None
    direccion: str | None = None
    lista_precio_id: int | None = None
    limite_credito: Decimal | None = None


class ClienteOut(BaseModel):
    id: int
    nombre: str
    telefono: str
    negocio: str | None = None
    direccion: str | None = None
    lista_precio_id: int | None = None
    saldo_deudor: Decimal
    limite_credito: Decimal | None = None
    activo: bool
    creado_en: datetime
    lista_precio: "ListaPrecioOut | None" = None

    model_config = {"from_attributes": True}


# ─── PedidoItem ───
class PedidoItemCreate(BaseModel):
    producto_id: int
    cantidad: int = Field(..., ge=1)
    precio_unitario: Decimal


class PedidoItemOut(BaseModel):
    id: int
    pedido_id: int
    producto_id: int
    cantidad: int
    precio_unitario: Decimal
    producto: "ProductoSearchResult | None" = None

    model_config = {"from_attributes": True}


# ─── Pedido ───
class PedidoCreate(BaseModel):
    cliente_id: int
    items: list[PedidoItemCreate]


class PedidoOut(BaseModel):
    id: int
    cliente_id: int
    estado: str
    total: Decimal
    creado_en: datetime
    actualizado_en: datetime
    items: list[PedidoItemOut] = []
    cliente: "ClienteOut | None" = None

    model_config = {"from_attributes": True}


class PedidoResumen(BaseModel):
    id: int
    cliente_nombre: str
    estado: str
    total: Decimal
    items_count: int
    creado_en: datetime


# ─── PagoCliente ───
class PagoClienteCreate(BaseModel):
    cliente_id: int
    monto: Decimal = Field(..., gt=0)
    metodo_pago: str = "Efectivo"
    observacion: str | None = None


class PagoClienteOut(BaseModel):
    id: int
    cliente_id: int
    monto: Decimal
    metodo_pago: str
    fecha: datetime
    observacion: str | None = None

    model_config = {"from_attributes": True}


class CuentaCorrienteOut(BaseModel):
    cliente_id: int
    cliente_nombre: str
    saldo_deudor: Decimal
    limite_credito: Decimal | None = None
    ultimos_pagos: list[PagoClienteOut]


# ─── WhatsApp ───
class WhatsAppMessage(BaseModel):
    from_number: str
    to_number: str
    text: str | None = None
    timestamp: datetime | None = None


class WhatsAppTextResponse(BaseModel):
    to: str
    message: str
