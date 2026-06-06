"""
Seeder — carga datos iniciales de productos de limpieza,
categorías, listas de precios y clientes de ejemplo.

Ejecutar: python -m app.core.seeder
"""
import asyncio
import os
import sys
from decimal import Decimal

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlalchemy import text, select

from app.core.config import settings
from app.models import Base
from app.models.categoria import Categoria
from app.models.producto import Producto
from app.models.cliente import Cliente
from app.models.lista_precio import ListaPrecio
from app.models.precio_lista import PrecioLista

CATEGORIAS = [
    ("Detergentes", "Líquidos y en polvo para lavar ropa y vajilla"),
    ("Desinfectantes", "Lavandinas, alcoholes, limpiadores antibacterianos"),
    ("Jabones y Esponjas", "Jabón de tocador, esponjas, guantes"),
    ("Papel y Descartables", "Papel higiénico, rollos de cocina, servilletas"),
    ("Limpieza de Pisos", "Cerámicos, aromatizantes, limpiadores de piso"),
    ("Aerosoles y Ambientadores", "Desodorantes de ambiente, insecticidas"),
    ("Limpieza de Baño", "Limpiadores de baño, desengrasantes fuertes"),
    ("Bolsas y Residuos", "Bolsas de consorcio, residuos, rollos"),
]

PRODUCTOS = [
    # Detergentes
    ("Detergente Ala 300ml", "botella 300ml", 1, 989, "uni"),
    ("Detergente Ala 750ml", "botella 750ml", 1, 2100, "uni"),
    ("Detergente Magistral 500ml", "botella 500ml", 1, 850, "uni"),
    ("Detergente Cif 500ml", "botella 500ml", 1, 1200, "uni"),
    ("Jabon en Polvo Ala 800g", "bolsa 800g", 1, 1689, "uni"),
    ("Jabon en Polvo Ala 3kg", "bolsa 3kg", 1, 5800, "uni"),
    ("Jabon Liquido Ala 500ml", "botella 500ml", 1, 5299, "uni"),
    ("Suavizante Vivere 900ml", "botella 900ml", 1, 3200, "uni"),
    # Desinfectantes
    ("Lavandina 1L", "botella 1 litro", 2, 700, "uni"),
    ("Lavandina 5L", "bidón 5 litros", 2, 2600, "uni"),
    ("Lavandina Gel 500ml", "botella 500ml", 2, 1100, "uni"),
    ("Alcohol 500ml", "botella 500ml", 2, 850, "uni"),
    ("Alcohol en Gel 250ml", "botella 250ml", 2, 750, "uni"),
    ("Limpiador Multiuso 500ml", "botella 500ml", 2, 850, "uni"),
    ("Desinfectante de Piso 1L", "botella 1 litro", 2, 1200, "uni"),
    # Jabones y Esponjas
    ("Jabon de Tocador Neutro 125g", "pan 125g", 3, 450, "uni"),
    ("Jabon de Tocador Palmolive 90g", "pan 90g", 3, 680, "uni"),
    ("Esponja de Cocina x3", "pack 3 unidades", 3, 550, "uni"),
    ("Esponja de Acero x5", "pack 5 unidades", 3, 400, "uni"),
    ("Guantes de Latex Talle M", "par", 3, 950, "uni"),
    # Papel y Descartables
    ("Papel Higiénico x4", "pack 4 rollos", 4, 2200, "uni"),
    ("Papel Higiénico x1", "rollo individual", 4, 580, "uni"),
    ("Rollo de Cocina 40m", "rollo 40 metros", 4, 1400, "uni"),
    ("Servilletas de Papel x40", "pack 40 unidades", 4, 650, "uni"),
    ("Toalla de Papel x3", "pack 3 rollos", 4, 2800, "uni"),
    # Limpieza de Pisos
    ("Limpiador de Ceramicos 750ml", "botella 750ml", 5, 1350, "uni"),
    ("Cera para Pisos 500ml", "botella 500ml", 5, 980, "uni"),
    ("Lustramuebles 360ml", "aerosol 360ml", 5, 1150, "uni"),
    ("Saca Brillo para Pisos 750ml", "botella 750ml", 5, 1600, "uni"),
    # Aerosoles y Ambientadores
    ("Desodorante de Ambiente 360ml", "aerosol 360ml", 6, 1500, "uni"),
    ("Desodorante de Ambiente Automático", "repuesto", 6, 2200, "uni"),
    ("Insecticida Raid 360ml", "aerosol 360ml", 6, 1800, "uni"),
    ("Aromatizante en Gel 150g", "pote 150g", 6, 680, "uni"),
    # Limpieza de Baño
    ("Limpiador de Baño 500ml", "botella 500ml", 7, 1300, "uni"),
    ("Desengrasante 500ml", "botella 500ml", 7, 1100, "uni"),
    ("Antihongos para Baño 500ml", "botella 500ml", 7, 1400, "uni"),
    ("Desobstructor de Cañerías 500g", "pote 500g", 7, 1800, "uni"),
    # Bolsas y Residuos
    ("Bolsas de Consorcio 60x90 x10", "pack 10 unidades", 8, 1200, "uni"),
    ("Bolsas de Residuos 45x60 x20", "pack 20 unidades", 8, 850, "uni"),
    ("Bolsas de Residuos 60x80 x10", "pack 10 unidades", 8, 950, "uni"),
]

LISTAS_PRECIO = [
    {"nombre": "Base (+10%)", "margen": Decimal("10.00")},
    {"nombre": "Descuento", "margen": Decimal("5.00")},
    {"nombre": "Inflado", "margen": Decimal("20.00")},
]

CLIENTES = [
    {"nombre": "Super El Chino", "negocio": "Supermercado", "telefono": "5491133445566", "lista": 1, "limite": 50000},
    {"nombre": "Almacen Doña Rosa", "negocio": "Almacén", "telefono": "5491122334455", "lista": 2, "limite": 30000},
    {"nombre": "Limpieza Total SRL", "negocio": "Distribuidora", "telefono": "5491155667788", "lista": 1, "limite": 100000},
    {"nombre": "Juan Perez", "negocio": None, "telefono": "5491145678901", "lista": 3, "limite": None},
]


async def seed_all():
    engine = create_async_engine(settings.DATABASE_URL)
    AsyncSessionLocal = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with AsyncSessionLocal() as db:
        try:
            for tabla in (
                "precios_lista", "pedido_items", "pedidos",
                "pagos_cliente", "clientes", "productos",
                "categorias", "listas_precio",
            ):
                await db.execute(text(f"DELETE FROM {tabla}"))
            await db.commit()

            print("Creando categorias...")
            for nombre, desc in CATEGORIAS:
                db.add(Categoria(nombre=nombre, descripcion=desc))
            await db.flush()

            print("Creando productos...")
            for nombre, desc, cat_id, precio, unidad in PRODUCTOS:
                db.add(
                    Producto(
                        nombre=nombre,
                        descripcion=desc,
                        categoria_id=cat_id,
                        precio_venta=Decimal(str(precio)),
                        unidad=unidad,
                    )
                )
            await db.flush()

            print("Creando listas de precio...")
            listas_ids = []
            for lp in LISTAS_PRECIO:
                lista = ListaPrecio(
                    nombre=lp["nombre"],
                    margen_porcentaje=lp["margen"],
                )
                db.add(lista)
                await db.flush()
                listas_ids.append(lista.id)

            print("Asignando precios por lista...")
            productos = (await db.execute(
                select(Producto).order_by(Producto.id)
            )).scalars().all()

            for prod in productos:
                db.add(PrecioLista(
                    lista_id=listas_ids[0],
                    producto_id=prod.id,
                    precio=prod.precio_venta,
                ))
                descuento = Decimal(str(int(float(prod.precio_venta) * 0.85)))
                db.add(PrecioLista(
                    lista_id=listas_ids[1],
                    producto_id=prod.id,
                    precio=descuento,
                ))
                inflado = Decimal(str(int(float(prod.precio_venta) * 1.15)))
                db.add(PrecioLista(
                    lista_id=listas_ids[2],
                    producto_id=prod.id,
                    precio=inflado,
                ))
            await db.flush()

            print("Creando clientes...")
            for c in CLIENTES:
                db.add(
                    Cliente(
                        nombre=c["nombre"],
                        negocio=c["negocio"],
                        telefono=c["telefono"],
                        lista_precio_id=listas_ids[c["lista"] - 1] if c["lista"] else None,
                        limite_credito=Decimal(str(c["limite"])) if c["limite"] else None,
                    )
                )
            await db.commit()

            print(f"Categorias: {len(CATEGORIAS)}")
            print(f"Productos: {len(PRODUCTOS)}")
            print(f"Listas de precio: {len(LISTAS_PRECIO)}")
            print(f"Clientes: {len(CLIENTES)}")
            print("Seed completo!")

        except Exception as e:
            await db.rollback()
            print(f"Error: {e}")
            raise
        finally:
            await db.close()

    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(seed_all())
