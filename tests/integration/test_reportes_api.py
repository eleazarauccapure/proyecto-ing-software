"""Pruebas de integración del reporte diario de ventas, exclusión de cancelados y CSV (HU-11 / RF-13)."""

import asyncio

from tests.conftest import crear_usuario_y_headers, open_client

from backend.core.enums import RolUsuario


def test_reporte_diario_excluye_cancelados_y_exporta_csv(app_factory, db_session) -> None:
    _, headers_admin = crear_usuario_y_headers(
        db_session, nombre="Admin", email="admin_rep@p.com", rol=RolUsuario.ADMIN
    )
    _, headers_cli = crear_usuario_y_headers(
        db_session, nombre="Cliente", email="cli_rep@p.com", rol=RolUsuario.CLIENTE
    )
    _, headers_op = crear_usuario_y_headers(
        db_session, nombre="Cajero", email="caj_rep@p.com", rol=RolUsuario.CAJERO_MESERO
    )

    async def _run() -> None:
        async with open_client(app_factory) as client:
            cat = await client.post(
                "/api/v1/admin/categorias",
                headers=headers_admin,
                json={"nombre": "Bebidas", "orden": 3},
            )
            ins = await client.post(
                "/api/v1/admin/insumos",
                headers=headers_admin,
                json={
                    "nombre": "Limonada 500ml",
                    "unidad_medida": "unidad",
                    "stock_actual": "20",
                    "stock_minimo": "3",
                },
            )
            prod = await client.post(
                "/api/v1/admin/productos",
                headers=headers_admin,
                json={
                    "categoria_id": cat.json()["id"],
                    "nombre": "Limonada Frozen",
                    "precio_base": "12.00",
                },
            )
            await client.put(
                f"/api/v1/admin/productos/{prod.json()['id']}/receta",
                headers=headers_admin,
                json={
                    "items": [{"insumo_id": ins.json()["id"], "cantidad_requerida": "1"}],
                    "extras": [],
                },
            )

            ped1 = await client.post(
                "/api/v1/pedidos",
                headers=headers_cli,
                json={
                    "modalidad": "RECOJO",
                    "metodo_pago": "SIMULADO",
                    "items": [{"producto_id": prod.json()["id"], "cantidad": 2, "extra_ids": []}],
                },
            )
            ped2 = await client.post(
                "/api/v1/pedidos",
                headers=headers_cli,
                json={
                    "modalidad": "RECOJO",
                    "metodo_pago": "CONTRAENTREGA",
                    "items": [{"producto_id": prod.json()["id"], "cantidad": 1, "extra_ids": []}],
                },
            )
            assert ped1.status_code == 201 and ped2.status_code == 201

            # Cancelar el segundo pedido con motivo obligatorio
            canc = await client.patch(
                f"/api/v1/operacion/pedidos/{ped2.json()['id']}/estado",
                headers=headers_op,
                json={"estado": "CANCELADO", "motivo_cancelacion": "Cliente desistió"},
            )
            assert canc.status_code == 200

            rep = await client.get("/api/v1/admin/reportes/diario", headers=headers_admin)
            assert rep.status_code == 200
            datos = rep.json()
            assert datos["cantidad_pedidos"] == 1
            assert datos["pedidos_cancelados"] == 1
            assert datos["total_ventas"] == "24.00"
            assert datos["ticket_promedio"] == "24.00"
            assert datos["consumo_insumos"][0]["cantidad_consumida"] == "3.000"

            csv_res = await client.get(
                "/api/v1/admin/reportes/diario/exportar", headers=headers_admin
            )
            assert csv_res.status_code == 200
            assert "text/csv" in csv_res.headers["content-type"]
            assert "Limonada Frozen" in csv_res.text

    asyncio.run(_run())
