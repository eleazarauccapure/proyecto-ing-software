---
name: 04-pruebas
description: >-
  Guía paso a paso para la Fase 4 de Pruebas, Verificación y Aseguramiento de Calidad.
  Úsalo para diseñar planes de prueba, matrices de trazabilidad en docs/04-pruebas/,
  escribir pruebas automatizadas en tests/ y reportar resultados reales de ejecución.
---

# Fase 4: Pruebas y Aseguramiento de la Calidad (QA)

## 1. Objetivo
Verificar objetivamente que la implementación en `src/` cumple todos los requisitos funcionales (`RF`), no funcionales (`RNF`) y criterios de aceptación definidos en `docs/01-requerimientos/`, detectando defectos de forma temprana y dejando evidencia reproducible en `docs/04-pruebas/` y `tests/`.

---

## 2. Entradas y Salidas
- **Entradas:**
  - Criterios de aceptación y requisitos en `docs/01-requerimientos/`.
  - Contratos y casos de error en `docs/02-diseno/`.
  - Código fuente implementado en `src/`.
- **Ubicación de salida:**
  - Documentación y reportes: `docs/04-pruebas/`
  - Código de pruebas automatizadas: `tests/`
- **Artefactos esperados:**
  - `docs/04-pruebas/plan-pruebas.md` (estrategia, alcance, niveles de prueba y criterios de salida).
  - `docs/04-pruebas/matriz-trazabilidad.md` (relación `RF/RNF` ↔ `Casos de Prueba` ↔ `Archivos en tests/`).
  - `docs/04-pruebas/reporte-resultados.md` (evidencia real de ejecución tras correr las pruebas).
  - Suites de prueba organizadas en `tests/` (unitarias, integración, E2E según aplique).

---

## 3. Procedimiento Paso a Paso

### Paso 1: Estrategia y Plan de Pruebas
Define en `docs/04-pruebas/plan-pruebas.md`:
1. **Niveles de prueba a cubrir:**
   - **Pruebas unitarias (`tests/unit/`):** Lógica de negocio, validaciones y funciones puras en aislamiento (usando dobles de prueba/mocks solo para dependencias externas).
   - **Pruebas de integración (`tests/integration/`):** Interacción real entre módulos, base de datos, sistema de archivos o endpoints.
   - **Pruebas de sistema / E2E (`tests/e2e/`):** Flujos completos desde la perspectiva del usuario final.
2. **Datos de prueba y precondiciones:** Entorno, fixtures o semillas necesarias.
3. **Criterios de entrada y salida:** Condiciones mínimas para aprobar la fase (por ejemplo, 100 % de casos críticos aprobados y sin defectos bloqueantes abiertos).

### Paso 2: Diseño de Casos de Prueba y Matriz de Trazabilidad
Diseña casos cubriendo:
- **Camino feliz (Happy Path):** Comportamiento esperado con entradas válidas.
- **Casos límite (Boundary Values):** Ceros, vacíos, longitudes máximas, fechas límite, listas vacías o unitarias.
- **Casos negativos y de error:** Entradas malformadas, permisos insuficientes, fallos de red/dependencias, duplicados.

Usa la siguiente estructura para la matriz de trazabilidad:

| ID Caso | Requisito / HU | Descripción | Tipo | Archivo en `tests/` | Estado |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `CP-01` | `RF-01` / `HU-01` | Creación exitosa con datos válidos | Unitaria | `tests/unit/...` | Pendiente / Aprobado / Fallido |

### Paso 3: Implementación de Pruebas en `tests/`
1. Sigue el patrón **AAA (Arrange - Act - Assert)** o **Given - When - Then** en cada test.
2. Haz que cada prueba sea **independiente y determinista**: no debe depender del orden de ejecución ni de estado compartido de otra prueba.
3. Usa nombres descriptivos que indiquen qué se prueba y qué resultado se espera (ej. `debe_rechazar_registro_cuando_correo_es_invalido`).
4. No debilites aserciones ni omitas pruebas (`skip`) para ocultar fallos.

### Paso 4: Ejecución y Reporte de Evidencia Real
1. Ejecuta la suite completa de pruebas mediante el comando del proyecto.
2. Registra en `docs/04-pruebas/reporte-resultados.md`:
   - Fecha y hora de ejecución.
   - Comando exacto ejecutado.
   - Total de pruebas ejecutadas, aprobadas, fallidas y omitidas (tal como los imprimió la herramienta).
   - Cobertura obtenida (si se midió).
   - Defectos encontrados con pasos para reproducirlos, severidad y estado.
3. **Regla estricta de honestidad:** Reporta únicamente resultados observados tras la última modificación del código; si una prueba falla o no se pudo ejecutar, documéntalo explícitamente y corrige el defecto en `src/` antes de volver a ejecutar.

---

## 4. Criterios de Calidad y Definición de Terminado (DoD)
Antes de dar por finalizada la Fase 4, verifica que:
- [ ] Todos los requisitos (`RF-XX`) y criterios de aceptación tienen al menos un caso de prueba asociado en la matriz de trazabilidad.
- [ ] Las pruebas cubren caminos felices, valores límite y manejo de errores.
- [ ] Todas las pruebas automatizadas en `tests/` se ejecutaron tras la última edición y pasaron sin aserciones relajadas ni skips injustificados.
- [ ] El reporte en `docs/04-pruebas/reporte-resultados.md` refleja con exactitud la salida de la última ejecución.
