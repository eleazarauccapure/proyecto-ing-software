# ADR-002: Persistencia Dual SQLite/PostgreSQL y Control de Concurrencia en Stock y Mesas

- **Fecha:** 2026-12-05
- **Estado:** Aceptado
- **Requisitos relacionados:** `RF-09`, `RF-11`, `RNF-04`, `RNF-06`

## Contexto
El proyecto debe funcionar con configuración mínima en desarrollo local y pruebas automatizadas (`SQLite`), y escalar de forma segura a producción (`PostgreSQL`), garantizando al mismo tiempo `0` casos de stock negativo o doble reserva de mesa ante peticiones concurrentes (`RNF-04`).

## Decisión
1. Usar **SQLAlchemy 2.x + Alembic** con tipos portables (`Numeric`, `DateTime(timezone=True)`, `Uuid` / `CHAR(36)`) compatibles con SQLite y PostgreSQL.
2. Encapsular el descuento de insumos y la asignación de mesas en un patrón explícito dentro de `repositories/` que:
   - En **PostgreSQL**, bloquee filas en orden determinístico (`ORDER BY id FOR UPDATE`) dentro de la transacción.
   - En **SQLite**, utilice transacciones inmediatas (`BEGIN IMMEDIATE`) junto con actualizaciones condicionales atómicas (`WHERE stock_actual >= :requerido`) y columna `version`.
3. Evitar SQL específico de un único motor en lógica de aplicación y mantener toda la lógica de inventario en `modules/inventario/service.py`.

## Alternativas Consideradas
- **Solo SQLite en producción:**
  - *Pros:* Cero servicios externos.
  - *Contras:* Contención de escritura bajo mayor concurrencia y ausencia de respaldos/operación estándar de servidor.
- **Solo PostgreSQL incluso para tests unitarios/locales:**
  - *Pros:* Paridad total de bloqueo `FOR UPDATE`.
  - *Contras:* Fricción para ejecutar desarrollo local y suites de integración rápidas en entornos sin servicio PostgreSQL activo.

## Consecuencias
- **Positivas:** Ejecución rápida de pruebas en CI/local con SQLite en disco/archivo temporal y soporte nativo para PostgreSQL en despliegue real.
- **Trade-offs aceptados:** Las migraciones y queries deben evitar sintaxis propietaria (como `JSONB` exclusivo o `RETURNING` no portable sin abstracción SQLAlchemy), y las pruebas de concurrencia deben validarse explícitamente contra el adaptador transaccional.
