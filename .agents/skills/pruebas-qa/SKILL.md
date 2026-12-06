---
name: pruebas-qa
description: >-
  Guía estructurada para la fase de pruebas, verificación y aseguramiento de la calidad
  (QA). Úsala cuando el usuario necesite elaborar planes de prueba, diseñar casos de
  prueba unitarias, de integración o validación E2E, mantener matrices de trazabilidad
  o ejecutar suites y documentar resultados verificados.
---

# Pruebas y Aseguramiento de la Calidad (QA)

## Objetivo
Validar de forma objetiva y reproducible que la implementación en `src/` satisface los requisitos (`RF-XX`, `RNF-XX`), contratos de diseño y criterios de aceptación de `docs/01-requerimientos/`, dejando suites automatizadas en `tests/` y evidencia verificada en `docs/04-pruebas/`.

## Entradas y Salidas
- **Entradas:** Criterios de aceptación en `docs/01-requerimientos/`, contratos y errores en `docs/02-diseno/` y código fuente en `src/`.
- **Ubicación de salida:**
  - Documentación y reportes: `docs/04-pruebas/`
  - Código de pruebas automatizadas: `tests/`
- **Artefactos esperados:**
  - `docs/04-pruebas/plan-pruebas.md` (estrategia, alcance, niveles, entorno y criterios de salida).
  - `docs/04-pruebas/matriz-trazabilidad.md` (mapa `RF/RNF/HU` ↔ `Casos de Prueba` ↔ `Archivos en tests/`).
  - `docs/04-pruebas/reporte-resultados.md` (evidencia real tras la última ejecución).
  - Suites automatizadas en `tests/unit/`, `tests/integration/` y `tests/e2e/` (según aplique).

## Procedimiento

### 1. Planificación y Niveles de Prueba
Define en `docs/04-pruebas/plan-pruebas.md`:
1. **Pruebas Unitarias (`tests/unit/`):** verifican funciones puras, entidades, reglas de negocio y validaciones en aislamiento; usa dobles de prueba (mocks/stubs/fakes) únicamente para dependencias externas (red, reloj, BD externa).
2. **Pruebas de Integración (`tests/integration/`):** validan la interacción real entre módulos, capa de persistencia/BD de prueba, sistema de archivos o endpoints/controladores.
3. **Pruebas de Validación / Sistema / E2E (`tests/e2e/`):** comprueban flujos completos de usuario contra los criterios de aceptación (`HU-XX`) y requisitos no funcionales aplicables.
4. **Criterios de entrada y salida:** define datos/fixtures requeridos y condiciones para aprobar la liberación (por ejemplo, 100 % de casos críticos aprobados y sin defectos bloqueantes abiertos).

### 2. Diseño de Casos de Prueba y Trazabilidad
Para cada requisito (`RF-XX` / `HU-XX`), diseña casos que cubran:
- **Camino feliz (*Happy Path*):** comportamiento esperado con entradas válidas.
- **Valores límite (*Boundary Values*):** vacíos, ceros, máximos/mínimos, listas vacías o de un elemento, fechas frontera.
- **Casos negativos y de error:** formatos inválidos, permisos denegados, duplicados, timeouts o fallos de dependencias.

Registra la trazabilidad en `docs/04-pruebas/matriz-trazabilidad.md`:

| ID Caso | Requisito / HU | Descripción | Nivel | Archivo en `tests/` | Estado |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `CP-01` | `RF-01` / `HU-01` | Flujo válido esperado | Unitaria | `tests/unit/...` | Pendiente / Aprobado / Fallido |

### 3. Implementación de Pruebas Automatizadas
1. Estructura cada prueba siguiendo **AAA (Arrange - Act - Assert)** o **Given - When - Then**.
2. Garantiza **independencia y determinismo**: ninguna prueba debe depender del orden de ejecución, de fechas actuales sin fijar ni de estado residual de otra prueba.
3. Usa nombres descriptivos orientados al comportamiento (ej. `debe_rechazar_creacion_cuando_email_es_invalido`).
4. Verifica tanto el resultado exitoso como los efectos secundarios esperados o ausencia de cambios en caso de error.
5. **Prohibido debilitar aserciones** u omitir pruebas (`skip`) para ocultar fallos reales.

### 4. Ejecución y Reporte con Evidencia Real
1. Ejecuta la suite completa después de la última edición en `src/` o `tests/`.
2. Registra en `docs/04-pruebas/reporte-resultados.md`:
   - Fecha, hora y rama/entorno de ejecución.
   - Comando exacto ejecutado.
   - Conteo exacto reportado por la herramienta (ejecutadas, aprobadas, fallidas, omitidas) y cobertura si fue medida.
   - Defectos detectados (ID, pasos de reproducción, resultado esperado vs. observado, severidad y estado).
3. Si alguna prueba falla o un entorno impide ejecutarla, documéntalo de forma explícita; nunca reportes una suite como aprobada si hubo fallos, skips injustificados o ejecuciones parciales sin aclararlo.

## Validación y Definición de Terminado (DoD)
Antes de aprobar la fase de QA, comprueba que:
- [ ] Cada `RF-XX`, `RNF-XX` verificable y criterio de aceptación tiene al menos un caso en la matriz de trazabilidad.
- [ ] Existen pruebas unitarias, de integración y validación acordes al alcance del proyecto.
- [ ] Se cubren caminos felices, casos límite y manejo de errores.
- [ ] Toda la suite relevante se ejecutó tras el último cambio y pasó sin aserciones relajadas ni skips ocultos.
- [ ] `docs/04-pruebas/reporte-resultados.md` refleja fielmente la salida observada en la última ejecución.
