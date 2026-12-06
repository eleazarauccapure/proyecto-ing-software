# Reporte de Resultados de Pruebas

**Proyecto:** Plataforma de Gestión de Pedidos, Reservas e Inventario para Pizzería y Sandwichería  
**Fecha de ejecución:** 2026-12-06 00:28–00:33 (UTC-5)  
**Rama:** `main`  
**Entorno:** Windows, Python `3.11.9` (`.venv`), Node `v20.18.0`, npm `10.8.2`, SQLite temporal aislado por prueba (`tmp_path`), `jsdom@25.0.1`  

---

## 1. Resumen Ejecutivo de Ejecuciones

| Suite / Verificación | Comando Exacto | Ejecutadas | Aprobadas | Fallidas | Omitidas | Duración |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **Backend (`pytest`: Unit, Integración, E2E)** | `.\.venv\Scripts\pytest.exe -v` | 24 | 24 | 0 | 0 | `7.59 s` |
| **Frontend UI (`Vitest` + Testing Library)** | `Set-Location src/frontend; npm test` | 6 | 6 | 0 | 0 | `4.93 s` (`575 ms` tests) |
| **Compilación Frontend (`tsc` + `Vite`)** | `Set-Location src/frontend; npm run build` | — | OK | 0 | — | `1.08 s` |
| **Linter Backend (`Ruff`)** | `.\.venv\Scripts\ruff.exe check src tests` | — | OK | 0 | — | `< 1 s` |

**Total de casos automatizados ejecutados:** **30 / 30 aprobados** (`100 %`, sin aserciones relajadas ni pruebas omitidas).

---

## 2. Observaciones de Entorno y Defectos Encontrados Durante QA

1. **Dependencia `jsdom` y versión de Node (`v20.18.0`):**
   - *Hallazgo inicial:* `jsdom@29+` requería Node `>= 20.19.0` al cargar `@csstools/css-calc` vía `require(esm)` (`ERR_REQUIRE_ESM`).
   - *Resolución:* Se fijó `jsdom@25.0.1` en `src/frontend/package.json`, tras lo cual los 6 tests de `Vitest` pasaron en `4.93 s`.
2. **Aislamiento `socketpair` en sandbox de terminal:**
   - *Hallazgo de entorno:* En Windows dentro del sandbox estándar, `asyncio.run(...)` queda bloqueado al crear su `socketpair` interno (`_make_self_pipe`), por lo que la suite de integración/E2E (`pytest -v`) se ejecutó fuera de esa restricción de socket (`BypassSandbox: true`). La suite unitaria pura (`tests/unit`, `14 passed`) y toda la suite frontend (`Vitest`, `6 passed`) pasaron íntegramente dentro del sandbox.
3. **Cobertura de rutas HTTP vs. WebSocket:**
   - Los 30 casos automatizados validan los flujos REST (`auth`, `catalogo`, `inventario`, `pedidos`, `reservas`, `reportes`) y componentes/rutas React (`MenuPage`, `CarritoPage`, `LoginPage`, `TableroOperacionPage`, `RoleGuard`). La emisión en tiempo real vía `WS /api/v1/ws/eventos` se verificó a nivel de arranque/router y hook cliente, quedando pendiente una prueba de socket vivo con servidor `uvicorn` levantado en entorno de integración continua si se requiere validar latencia `< 2 s` bajo múltiples clientes WebSocket simultáneos.

---

## 3. Evidencia de Cobertura por Historia de Usuario

- `HU-01`: `CP-05`, `CP-06`, `CP-07`, `CP-24`, `CP-28`, `CP-30` (aprobados)
- `HU-02`: `CP-08`, `CP-09`, `CP-24` (aprobados)
- `HU-03`: `CP-08`, `CP-24` (aprobados)
- `HU-04`: `CP-08`, `CP-10`, `CP-24`, `CP-25` (aprobados)
- `HU-05`: `CP-10`, `CP-24`, `CP-26`, `CP-27` (aprobados)
- `HU-06`: `CP-11`, `CP-24` (aprobados)
- `HU-07`: `CP-12`..`CP-18`, `CP-24`, `CP-29` (aprobados)
- `HU-08`: `CP-08`, `CP-09`, `CP-10`, `CP-24` (aprobados)
- `HU-09`: `CP-22` (aprobado)
- `HU-10`: `CP-19`, `CP-20`, `CP-21`, `CP-22` (aprobados)
- `HU-11`: `CP-23`, `CP-24` (aprobados)
