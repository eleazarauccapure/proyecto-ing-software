"""Pruebas de integración de disponibilidad, solapamiento y cancelación de reservas (HU-09, HU-10)."""

import asyncio
from datetime import UTC, datetime, timedelta

from tests.conftest import crear_usuario_y_headers, open_client

from backend.core.enums import RolUsuario


def test_reserva_mesa_evita_solapamiento_y_respeta_anticipacion_cancelacion(
    app_factory, db_session
) -> None:
    _, headers_admin = crear_usuario_y_headers(
        db_session, nombre="Admin", email="admin_res@p.com", rol=RolUsuario.ADMIN
    )
    _, headers_cli1 = crear_usuario_y_headers(
        db_session, nombre="Cliente 1", email="cli1@p.com", rol=RolUsuario.CLIENTE
    )
    _, headers_cli2 = crear_usuario_y_headers(
        db_session, nombre="Cliente 2", email="cli2@p.com", rol=RolUsuario.CLIENTE
    )
    _, headers_op = crear_usuario_y_headers(
        db_session, nombre="Mesero", email="mesero@p.com", rol=RolUsuario.CAJERO_MESERO
    )

    async def _run() -> None:
        async with open_client(app_factory) as client:
            mesa = await client.post(
                "/api/v1/admin/mesas",
                headers=headers_admin,
                json={"codigo": "M10", "capacidad": 4},
            )
            assert mesa.status_code == 201

            fecha_futura = (datetime.now(UTC) + timedelta(hours=24)).isoformat()

            disp = await client.get(
                "/api/v1/reservas/disponibilidad",
                headers=headers_cli1,
                params={"fecha_hora": fecha_futura, "comensales": 4},
            )
            assert disp.status_code == 200
            assert disp.json()["disponible"] is True

            res1 = await client.post(
                "/api/v1/reservas",
                headers=headers_cli1,
                json={"fecha_hora_inicio": fecha_futura, "comensales": 4},
            )
            assert res1.status_code == 201
            reserva_id = res1.json()["id"]

            # Segundo cliente en la misma franja debe recibir 409 SIN_DISPONIBILIDAD
            res2 = await client.post(
                "/api/v1/reservas",
                headers=headers_cli2,
                json={"fecha_hora_inicio": fecha_futura, "comensales": 2},
            )
            assert res2.status_code == 409
            assert res2.json()["error"]["code"] == "SIN_DISPONIBILIDAD"

            # Cancelación del cliente 1 (> 60 min antes) libera la franja
            canc = await client.patch(
                f"/api/v1/reservas/{reserva_id}/cancelar",
                headers=headers_cli1,
            )
            assert canc.status_code == 200
            assert canc.json()["estado"] == "CANCELADA"

            # Ahora el cliente 2 sí puede reservar y el mesero hace check-in
            res2_ok = await client.post(
                "/api/v1/reservas",
                headers=headers_cli2,
                json={"fecha_hora_inicio": fecha_futura, "comensales": 2},
            )
            assert res2_ok.status_code == 201

            checkin = await client.patch(
                f"/api/v1/operacion/reservas/{res2_ok.json()['id']}/estado",
                headers=headers_op,
                json={"estado": "EN_CURSO"},
            )
            assert checkin.status_code == 200
            assert checkin.json()["estado"] == "EN_CURSO"

            # Reserva con fecha pasada debe rechazarse
            pasada = (datetime.now(UTC) - timedelta(hours=2)).isoformat()
            invalida = await client.post(
                "/api/v1/reservas",
                headers=headers_cli1,
                json={"fecha_hora_inicio": pasada, "comensales": 2},
            )
            assert invalida.status_code == 400

            # Reserva muy próxima (+30 min) no puede ser cancelada por el cliente (< 60 min)
            proxima = (datetime.now(UTC) + timedelta(minutes=30)).isoformat()
            res_prox = await client.post(
                "/api/v1/reservas",
                headers=headers_cli1,
                json={"fecha_hora_inicio": proxima, "comensales": 2},
            )
            assert res_prox.status_code == 201
            canc_tardia = await client.patch(
                f"/api/v1/reservas/{res_prox.json()['id']}/cancelar",
                headers=headers_cli1,
            )
            assert canc_tardia.status_code == 400

    asyncio.run(_run())
