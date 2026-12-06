"""Prueba E2E de extremo a extremo cubriendo el flujo multi-rol (HU-01 a HU-11)."""

import asyncio

from tests.conftest import crear_usuario_y_headers, open_client

from backend.core.enums import RolUsuario


def test_flujo_completo_admin_cliente_operacion_y_reporte(app_factory, db_session) -> None:
    _, headers_admin = crear_usuario_y_headers(
        db_session, nombre="Admin", email="admin_e2e@p.com", rol=RolUsuario.ADMIN
    )

    async def _run() -> None:
        async with open_client(app_factory) as client:
            # 1. Admin crea usuario Cajero/Mesero (HU-01 / RF-01)
            cajero_res = await client.post(
                "/api/v1/admin/usuarios",
                headers=headers_admin,
                json={
                    "nombre": "Carlos Cajero",
                    "email": "carlos@p.com",
                    "password": "Password123",
                    "rol": "CAJERO_MESERO",
                },
            )
            assert cajero_res.status_code == 201

            login_cajero = await client.post(
                "/api/v1/auth/login",
                json={"email": "carlos@p.com", "password": "Password123"},
            )
            headers_cajero = {"Authorization": f"Bearer {login_cajero.json()['access_token']}"}

            # 2. Admin configura catálogo, insumo y receta (HU-02, HU-03)
            cat = await client.post(
                "/api/v1/admin/categorias",
                headers=headers_admin,
                json={"nombre": "Sándwiches", "orden": 1},
            )
            ins = await client.post(
                "/api/v1/admin/insumos",
                headers=headers_admin,
                json={
                    "nombre": "Pollo deshilachado",
                    "unidad_medida": "g",
                    "stock_actual": "1000",
                    "stock_minimo": "200",
                },
            )
            prod = await client.post(
                "/api/v1/admin/productos",
                headers=headers_admin,
                json={
                    "categoria_id": cat.json()["id"],
                    "nombre": "Sándwich Club",
                    "precio_base": "22.50",
                },
            )
            await client.put(
                f"/api/v1/admin/productos/{prod.json()['id']}/receta",
                headers=headers_admin,
                json={
                    "items": [{"insumo_id": ins.json()["id"], "cantidad_requerida": "150"}],
                    "extras": [],
                },
            )

            # 3. Cliente se registra y confirma pedido Delivery contraentrega (HU-01, HU-04, HU-05)
            reg_cli = await client.post(
                "/api/v1/auth/registro",
                json={
                    "nombre": "Lucía Gómez",
                    "email": "lucia@p.com",
                    "password": "Password123",
                },
            )
            headers_cli = {"Authorization": f"Bearer {reg_cli.json()['access_token']}"}

            pedido = await client.post(
                "/api/v1/pedidos",
                headers=headers_cli,
                json={
                    "modalidad": "DELIVERY",
                    "direccion_entrega": "Jr. Las Flores 890",
                    "telefono_contacto": "912345678",
                    "metodo_pago": "CONTRAENTREGA",
                    "items": [{"producto_id": prod.json()["id"], "cantidad": 2, "extra_ids": []}],
                },
            )
            assert pedido.status_code == 201
            pedido_id = pedido.json()["id"]
            assert pedido.json()["total"] == "45.00"

            # 4. Cajero avanza estados hasta ENTREGADO y valida cobro (HU-06, HU-07)
            for estado in ("EN_PREPARACION", "LISTO", "EN_CAMINO", "ENTREGADO"):
                upd = await client.patch(
                    f"/api/v1/operacion/pedidos/{pedido_id}/estado",
                    headers=headers_cajero,
                    json={"estado": estado},
                )
                assert upd.status_code == 200
                assert upd.json()["estado"] == estado

            pago = await client.patch(
                f"/api/v1/operacion/pedidos/{pedido_id}/pago",
                headers=headers_cajero,
                json={"metodo": "CONTRAENTREGA"},
            )
            assert pago.status_code == 200
            assert pago.json()["pago"]["estado"] == "PAGADO"

            # 5. Cliente consulta su pedido y Admin verifica reporte diario e inventario (HU-08, HU-11)
            detalle_cli = await client.get(f"/api/v1/pedidos/{pedido_id}", headers=headers_cli)
            assert detalle_cli.status_code == 200
            assert detalle_cli.json()["estado"] == "ENTREGADO"

            reporte = await client.get("/api/v1/admin/reportes/diario", headers=headers_admin)
            assert reporte.status_code == 200
            assert reporte.json()["total_ventas"] == "45.00"
            assert reporte.json()["consumo_insumos"][0]["cantidad_consumida"] == "300.000"

    asyncio.run(_run())
