# Plan de Pruebas y Aseguramiento de Calidad (QA)

**Proyecto:** Plataforma de Gestión de Pedidos, Reservas e Inventario para Pizzería y Sandwichería  
**Versión:** 1.0 (MVP)  
**Fecha:** 2026-12-06  
**Entradas:** [especificacion-requerimientos.md](file:///c:/proyecto-ing-software/docs/01-requerimientos/especificacion-requerimientos.md), [historias-usuario.md](file:///c:/proyecto-ing-software/docs/01-requerimientos/historias-usuario.md), [arquitectura.md](file:///c:/proyecto-ing-software/docs/02-diseno/arquitectura.md), [contratos-api.md](file:///c:/proyecto-ing-software/docs/02-diseno/contratos-api.md)

---

## 1. Objetivo y Alcance

Validar de forma automatizada, independiente y reproducible que la implementación en `src/backend/` y `src/frontend/` cumple los requisitos funcionales (`RF-01`..`RF-14`), no funcionales verificables (`RNF-01`..`RNF-07`), contratos HTTP/WebSocket y criterios de aceptación de las historias `HU-01`..`HU-11`.

### Fuera de Alcance en esta Ejecución
- Pruebas contra pasarelas bancarias externas reales o facturación SUNAT/AFIP (`Out-of-Scope` del MVP).
- Pruebas de carga distribuida contra PostgreSQL en producción (se valida concurrencia y atomicidad transaccional sobre SQLite en entorno aislado).

---

## 2. Estrategia y Niveles de Prueba

| Nivel | Ubicación en `tests/` | Herramientas | Qué Verifica |
| :--- | :--- | :--- | :--- |
| **Unitarias Backend** | `tests/unit/` | `pytest` | Máquinas de estado de pedidos y reservas (`domain.py`), reglas de cancelación, hashing Argon2, emisión/validación JWT y settings de producción. |
| **Integración Backend** | `tests/integration/` | `pytest` + `httpx` (`ASGITransport`) + SQLite temporal | Endpoints FastAPI `/api/v1/*`, autorización RBAC (`401`/`403`), catálogo y disponibilidad por stock, descuento atómico por receta, alertas de stock mínimo, idempotencia, reservas sin solapamientos y reportes diarios CSV/JSON. |
| **Validación Flujo Completo (E2E API)** | `tests/e2e/` | `pytest` + `httpx` (`ASGITransport`) + WebSocket ASGI | Flujo completo multi-rol (`Admin` crea catálogo/receta/mesa -> `Cliente` pide y reserva -> `Cajero/Mesero` atiende/cobra -> `Admin` consulta reporte diario). |
| **Componentes UI Frontend** | `tests/frontend/` | `vitest` + `@testing-library/react` + `jsdom` | Renderizado, estados (`loading`, `empty`, `error`, `disabled`/`Agotado`), personalización de producto, validación condicional de `Delivery` en carrito y rutas protegidas por rol. |

---

## 3. Datos de Prueba, Aislamiento y Precondiciones

- **Aislamiento de base de datos:** Cada prueba de integración y E2E crea su propio archivo SQLite temporal mediante `tmp_path` de `pytest` aplicando `Base.metadata.create_all` y sobreescribiendo la dependencia `get_db` de FastAPI, garantizando **cero estado compartido** entre pruebas.
- **Determinismo temporal:** Las fechas de reservas futuras/pasadas se calculan dinámicamente respecto a `datetime.now(UTC)` con márgenes claros (`+24 h`, `+30 min`, `-1 h`).
- **Aislamiento de frontend:** Las pruebas de React limpian `localStorage` y el estado de `fetch` mockeado en `afterEach` sin depender de backend activo.

---

## 4. Criterios de Entrada y Salida

### Criterios de Entrada
- Código en `src/backend/` sin errores de sintaxis ni linter (`ruff check src` en 0 errores).
- Migración inicial Alembic `0001_esquema_inicial` verificada.
- Frontend `src/frontend/` compilando sin errores (`tsc -b && vite build`).

### Criterios de Salida (Aprobación QA)
- **100 %** de las pruebas unitarias, de integración, E2E y frontend ejecutadas tras la última edición deben aprobar (`0` fallidas, `0` skips injustificados).
- Cada historia `HU-01`..`HU-11` debe tener cobertura explícita en [matriz-trazabilidad.md](file:///c:/proyecto-ing-software/docs/04-pruebas/matriz-trazabilidad.md).
- Cualquier defecto detectado durante la ejecución debe corregirse en `src/` o documentarse explícitamente en [reporte-resultados.md](file:///c:/proyecto-ing-software/docs/04-pruebas/reporte-resultados.md).
