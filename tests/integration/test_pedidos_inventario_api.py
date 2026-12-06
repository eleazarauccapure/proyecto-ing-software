"""Pruebas de integración de pedidos, cálculo en servidor, descuento atómico, idempotencia y pagos (HU-04..HU-08)."""

import asyncio

from tests.conftest import crear_usuario_y_headers, open_client

from backend.core.enums import RolUsuario


async def _sembrar_producto_con_extra(client, headers_admin):
    cat = await client.post(
        "/api/v1/admin/categorias", headers=headers_admin, json={"nombre": "Pizzas", "orden": 1}
    )
    masa = await client.post(
        "/api/v1/admin/insumos",
        headers=headers_admin,
        json={"nombre": "Masa", "unidad_medida": "g", "stock_actual": "500", "stock_minimo": "300"},
    )
    tocino = await client.post(
        "/api/v1/admin/insumos",
        headers=headers_admin,
        json={"nombre": "Tocino", "unidad_medida": "g", "stock_actual": "200", "stock_minimo": "50"},
    )
    prod = await client.post(
        "/api/v1/admin/productos",
        headers=headers_admin,
        json={"categoria_id": cat.json()["id"], "nombre": "Pizza Especial", "precio_base": "30.00"},
    )
    receta = await client.put(
        f"/api/v1/admin/productos/{prod.json()['id']}/receta",
        headers=headers_admin,
        json={
            "items": [{"insumo_id": masa.json()["id"], "cantidad_requerida": "250"}],
            "extras": [
                {
                    "nombre": "Tocino extra",
                    "tipo": "AGREGAR",
                    "insumo_id": tocino.json()["id"],
                    "precio_adicional": "5.00",
                    "cantidad_insumo": "50",
                }
            ],
        },
    )
    extra_id = receta.json()["extras"][0]["id"]
    return prod.json()["id"], extra_id, masa.json()["id"], tocino.json()["id"]


def test_pedido_delivery_con_extra_descuenta_inventario_y_dispara_alerta(
    app_factory, db_session
) -> None:
    _, headers_admin = crear_usuario_y_headers(
        db_session, nombre="Admin", email="admin@p.com", rol=RolUsuario.ADMIN
    )
    _, headers_cli = crear_usuario_y_headers(
        db_session, nombre="Cliente", email="cli@p.com", rol=RolUsuario.CLIENTE
    )

    async def _run() -> None:
        async with open_client(app_factory) as client:
            prod_id, extra_id, masa_id, _ = await _sembrar_producto_con_extra(client, headers_admin)

            ped = await client.post(
                "/api/v1/pedidos",
                headers={**headers_cli, "Idempotency-Key": "idem-key-001"},
                json={
                    "modalidad": "DELIVERY",
                    "direccion_entrega": "Av. Primavera 1234",
                    "telefono_contacto": "987654321",
                    "metodo_pago": "SIMULADO",
                    "resultado_pago_simulado": "APROBADO",
                    "items": [{"producto_id": prod_id, "cantidad": 1, "extra_ids": [extra_id]}],
                },
            )
            assert ped.status_code == 201
            data = ped.json()
            assert data["total"] == "35.00"
            assert data["pago"]["estado"] == "PAGADO"

            # Reintento con misma Idempotency-Key no duplica ni descuenta doble
            reintento = await client.post(
                "/api/v1/pedidos",
                headers={**headers_cli, "Idempotency-Key": "idem-key-001"},
                json={
                    "modalidad": "DELIVERY",
                    "direccion_entrega": "Av. Primavera 1234",
                    "telefono_contacto": "987654321",
                    "metodo_pago": "SIMULADO",
                    "resultado_pago_simulado": "APROBADO",
                    "items": [{"producto_id": prod_id, "cantidad": 1, "extra_ids": [extra_id]}],
                },
            )
            assert reintento.status_code == 201
            assert reintento.json()["id"] == data["id"]

            # Masa pasó de 500g a 250g (<= 300g mínimo) -> debe estar en alerta
            alertas = await client.get("/api/v1/admin/insumos?solo_alerta=true", headers=headers_admin)
            assert any(i["id"] == masa_id and i["stock_actual"] == "250.000" for i in alertas.json())

            # Un segundo pedido de 2 unidades (500g requeridos > 250g) debe fallar con 409 sin tocar saldo
            fallo = await client.post(
                "/api/v1/pedidos",
                headers=headers_cli,
                json={
                    "modalidad": "RECOJO",
                    "metodo_pago": "CONTRAENTREGA",
                    "items": [{"producto_id": prod_id, "cantidad": 2, "extra_ids": []}],
                },
            )
            assert fallo.status_code == 409
            assert fallo.json()["error"]["code"] == "STOCK_INSUFICIENTE"

            kardex = await client.get(f"/api/v1/admin/insumos/{masa_id}/kardex", headers=headers_admin)
            assert len(kardex.json()) == 1

    asyncio.run(_run())


def test_pedido_local_por_cajero_y_validacion_pago(app_factory, db_session) -> None:
    _, headers_admin = crear_usuario_y_headers(
        db_session, nombre="Admin", email="a2@p.com", rol=RolUsuario.ADMIN
    )
    _, headers_cajero = crear_usuario_y_headers(
        db_session, nombre="Cajero", email="c2@p.com", rol=RolUsuario.CAJERO_MESERO
    )

    async def _run() -> None:
        async with open_client(app_factory) as client:
            prod_id, _, _, _ = await _sembrar_producto_con_extra(client, headers_admin)
            mesa = await client.post(
                "/api/v1/admin/mesas",
                headers=headers_admin,
                json={"codigo": "M01", "capacidad": 4, "ubicacion": "Salón"},
            )
            ped = await client.post(
                "/api/v1/operacion/pedidos",
                headers=headers_cajero,
                json={
                    "mesa_id": mesa.json()["id"],
                    "pago_inmediato": False,
                    "metodo_pago": "EFECTIVO_LOCAL",
                    "items": [{"producto_id": prod_id, "cantidad": 1, "extra_ids": []}],
                },
            )
            assert ped.status_code == 201
            assert ped.json()["modalidad"] == "LOCAL"
            assert ped.json()["pago"]["estado"] == "PENDIENTE"

            cobro = await client.patch(
                f"/api/v1/operacion/pedidos/{ped.json()['id']}/pago",
                headers=headers_cajero,
                json={"metodo": "POS_EXTERNO"},
            )
            assert cobro.status_code == 200
            assert cobro.json()["pago"]["estado"] == "PAGADO"
            assert cobro.json()["pago"]["metodo"] == "POS_EXTERNO"

    asyncio.run(_run())
