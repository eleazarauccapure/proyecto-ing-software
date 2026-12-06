"""Pruebas de integración de autenticación y control de acceso RBAC (HU-01 / RF-01)."""

import asyncio

from tests.conftest import crear_usuario_y_headers, open_client

from backend.core.enums import RolUsuario


def test_registro_login_y_perfil_cliente_exitoso(app_factory) -> None:
    async def _run() -> None:
        async with open_client(app_factory) as client:
            reg = await client.post(
                "/api/v1/auth/registro",
                json={
                    "nombre": "Ana Pérez",
                    "email": "Ana.Perez@Ejemplo.com",
                    "password": "Password123",
                    "telefono": "999888777",
                },
            )
            assert reg.status_code == 201
            body = reg.json()
            assert body["usuario"]["rol"] == "CLIENTE"
            assert body["usuario"]["email"] == "ana.perez@ejemplo.com"

            login = await client.post(
                "/api/v1/auth/login",
                json={"email": "ana.perez@ejemplo.com", "password": "Password123"},
            )
            assert login.status_code == 200
            token = login.json()["access_token"]

            me = await client.get(
                "/api/v1/auth/me",
                headers={"Authorization": f"Bearer {token}"},
            )
            assert me.status_code == 200
            assert me.json()["nombre"] == "Ana Pérez"

    asyncio.run(_run())


def test_login_debe_rechazar_credenciales_invalidas_sin_revelar_campo(
    app_factory, db_session
) -> None:
    crear_usuario_y_headers(
        db_session,
        nombre="Luis",
        email="luis@ejemplo.com",
        rol=RolUsuario.CLIENTE,
        password="Correcta123",
    )

    async def _run() -> None:
        async with open_client(app_factory) as client:
            res = await client.post(
                "/api/v1/auth/login",
                json={"email": "luis@ejemplo.com", "password": "Incorrecta"},
            )
            assert res.status_code == 401
            err = res.json()["error"]
            assert err["code"] == "NO_AUTENTICADO"
            assert "Correo o contraseña incorrectos" in err["message"]

    asyncio.run(_run())


def test_cliente_no_puede_acceder_a_rutas_admin_ni_operacion(
    app_factory, db_session
) -> None:
    _, headers_cli = crear_usuario_y_headers(
        db_session,
        nombre="Cliente",
        email="cli@ejemplo.com",
        rol=RolUsuario.CLIENTE,
    )

    async def _run() -> None:
        async with open_client(app_factory) as client:
            res_inv = await client.get("/api/v1/admin/insumos", headers=headers_cli)
            assert res_inv.status_code == 403
            assert res_inv.json()["error"]["code"] == "PERMISOS_INSUFICIENTES"

            res_op = await client.get("/api/v1/operacion/pedidos", headers=headers_cli)
            assert res_op.status_code == 403

    asyncio.run(_run())
