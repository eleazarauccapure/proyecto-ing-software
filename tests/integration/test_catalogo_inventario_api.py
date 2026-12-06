"""Pruebas de integración de catálogo, recetas, disponibilidad e inventario (HU-02, HU-03, HU-08)."""

import asyncio

from tests.conftest import crear_usuario_y_headers, open_client

from backend.core.enums import RolUsuario


def test_catalogo_receta_y_producto_agotado_por_stock_insuficiente(
    app_factory, db_session
) -> None:
    _, headers_admin = crear_usuario_y_headers(
        db_session, nombre="Admin", email="admin@pizzeria.com", rol=RolUsuario.ADMIN
    )

    async def _run() -> None:
        async with open_client(app_factory) as client:
            cat = await client.post(
                "/api/v1/admin/categorias",
                headers=headers_admin,
                json={"nombre": "Pizzas", "orden": 1},
            )
            assert cat.status_code == 201
            cat_id = cat.json()["id"]

            insumo = await client.post(
                "/api/v1/admin/insumos",
                headers=headers_admin,
                json={
                    "nombre": "Mozzarella",
                    "unidad_medida": "g",
                    "stock_actual": "100.000",
                    "stock_minimo": "150.000",
                },
            )
            assert insumo.status_code == 201
            assert insumo.json()["en_alerta"] is True
            insumo_id = insumo.json()["id"]

            prod = await client.post(
                "/api/v1/admin/productos",
                headers=headers_admin,
                json={
                    "categoria_id": cat_id,
                    "nombre": "Pizza Margherita",
                    "descripcion": "Clásica con albahaca",
                    "precio_base": "32.00",
                },
            )
            assert prod.status_code == 201
            prod_id = prod.json()["id"]

            # Requiere 120g pero solo hay 100g -> debe aparecer Agotado (disponible=False)
            receta = await client.put(
                f"/api/v1/admin/productos/{prod_id}/receta",
                headers=headers_admin,
                json={
                    "items": [{"insumo_id": insumo_id, "cantidad_requerida": "120.000"}],
                    "extras": [],
                },
            )
            assert receta.status_code == 200
            assert receta.json()["disponible"] is False

            # Reposición de compra -> limpia alerta y habilita producto
            mov = await client.post(
                f"/api/v1/admin/insumos/{insumo_id}/movimientos",
                headers=headers_admin,
                json={
                    "tipo": "ENTRADA_COMPRA",
                    "cantidad": "400.000",
                    "motivo": "Compra semanal proveedor",
                },
            )
            assert mov.status_code == 201
            assert mov.json()["insumo_actualizado"]["en_alerta"] is False

            menu = await client.get("/api/v1/catalogo/menu")
            assert menu.status_code == 200
            assert menu.json()[0]["productos"][0]["disponible"] is True

    asyncio.run(_run())


def test_ajuste_manual_no_permite_stock_negativo_y_desactivacion_oculta_producto(
    app_factory, db_session
) -> None:
    _, headers_admin = crear_usuario_y_headers(
        db_session, nombre="Admin", email="admin2@pizzeria.com", rol=RolUsuario.ADMIN
    )

    async def _run() -> None:
        async with open_client(app_factory) as client:
            insumo = await client.post(
                "/api/v1/admin/insumos",
                headers=headers_admin,
                json={
                    "nombre": "Pan Ciabatta",
                    "unidad_medida": "unidad",
                    "stock_actual": "5",
                    "stock_minimo": "2",
                },
            )
            insumo_id = insumo.json()["id"]

            merma_invalida = await client.post(
                f"/api/v1/admin/insumos/{insumo_id}/movimientos",
                headers=headers_admin,
                json={"tipo": "AJUSTE_MERMA", "cantidad": "10", "motivo": "Vencimiento"},
            )
            assert merma_invalida.status_code == 400
            assert merma_invalida.json()["error"]["code"] == "VALIDACION_ENTRADA"

            cat = await client.post(
                "/api/v1/admin/categorias",
                headers=headers_admin,
                json={"nombre": "Sándwiches", "orden": 2},
            )
            prod = await client.post(
                "/api/v1/admin/productos",
                headers=headers_admin,
                json={
                    "categoria_id": cat.json()["id"],
                    "nombre": "Sándwich Pollo BBQ",
                    "precio_base": "20.00",
                },
            )
            prod_id = prod.json()["id"]
            off = await client.patch(
                f"/api/v1/admin/productos/{prod_id}",
                headers=headers_admin,
                json={"activo": False},
            )
            assert off.status_code == 200
            assert off.json()["activo"] is False

            menu = await client.get("/api/v1/catalogo/menu")
            assert menu.json()[0]["productos"] == []

    asyncio.run(_run())
