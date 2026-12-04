---
name: 02-diseno
description: >-
  Guía paso a paso para la Fase 2 de Diseño y Arquitectura de Software.
  Úsalo para definir la arquitectura del sistema, módulos, diagramas, modelos
  de datos, contratos de API y registros de decisiones arquitectónicas (ADR).
---

# Fase 2: Diseño y Arquitectura del Sistema

## 1. Objetivo
Transformar los requisitos documentados en `docs/01-requerimientos/` en una arquitectura técnica sólida, modular, escalable y trazable, dejando planos claros antes de escribir código en `src/`.

---

## 2. Entradas y Salidas
- **Entradas:** Artefactos de `docs/01-requerimientos/` (`RF-XX`, `RNF-XX`, historias de usuario y restricciones).
- **Ubicación de salida:** `docs/02-diseno/`
- **Artefactos esperados:**
  - `docs/02-diseno/arquitectura.md` (visión arquitectónica, componentes, responsabilidades y diagramas Mermaid).
  - `docs/02-diseno/modelo-datos.md` (entidades, relaciones, restricciones e índices).
  - `docs/02-diseno/contratos-api.md` (si aplica: endpoints, DTOs, esquemas de entrada/salida y códigos de error).
  - `docs/02-diseno/adr-XXX-<titulo>.md` (Registros de Decisiones Arquitectónicas para elecciones técnicas relevantes).

---

## 3. Procedimiento Paso a Paso

### Paso 1: Revisión y Trazabilidad de Requisitos
1. Lee todos los documentos en `docs/01-requerimientos/`.
2. Identifica los **drivers arquitectónicos** (especialmente los `RNF` de rendimiento, seguridad, escalabilidad e integraciones).
3. Mapea cada `RF` y `RNF` hacia los módulos o componentes que lo satisfarán.

### Paso 2: Definición de Arquitectura y Módulos
1. Elige el estilo arquitectónico adecuado al tamaño y complejidad del proyecto (por ejemplo: monolito modular, arquitectura en capas, hexagonal/puertos y adaptadores, microservicios, CLI, etc.) evitando sobreingeniería innecesaria.
2. Define los **componentes/módulos**, sus responsabilidades únicas y sus **límites de dependencia** (qué módulo puede llamar a cuál).
3. Documenta la estructura de carpetas prevista dentro de `src/` y `tests/`.
4. Incluye diagramas en **Mermaid** (`flowchart`, `sequenceDiagram`, `classDiagram` o `erDiagram`) para visualizar:
   - Vista de componentes y flujo de dependencias.
   - Diagramas de secuencia de los flujos críticos o complejos.

### Paso 3: Diseño del Modelo de Datos
1. Define entidades, atributos, tipos de datos, llaves primarias/foráneas y restricciones de integridad (`UNIQUE`, `NOT NULL`, `CHECK`).
2. Incluye un diagrama Entidad-Relación (`erDiagram` en Mermaid).
3. Documenta estrategia de persistencia, migraciones y consideración de índices para consultas frecuentes.

### Paso 4: Diseño de Contratos e Interfaces
Para APIs, servicios o módulos públicos:
1. Define firma exacta, parámetros de entrada, tipos de retorno y formatos de serialización (JSON, etc.).
2. Especifica **validaciones de entrada** y un **catálogo uniforme de errores** (códigos HTTP o excepciones de dominio, estructura del payload de error).
3. Documenta estrategias de autenticación, autorización y manejo de límites (paginación, rate limiting, timeouts).

### Paso 5: Registro de Decisiones Arquitectónicas (ADRs)
Para decisiones significativas (elección de lenguaje, framework, base de datos, patrón de autenticación, etc.), usa la plantilla ADR:

```markdown
# ADR-001: [Título de la Decisión]

- **Fecha:** AAAA-MM-DD
- **Estado:** Propuesto | Aceptado | Deprecado | Reemplazado
- **Requisitos relacionados:** `RNF-XX`, `RF-XX`

## Contexto
Descripción del problema técnico y restricciones consideradas.

## Decisión
Qué opción se eligió y por qué.

## Alternativas Consideradas
- **Opción A:** Pros y contras.
- **Opción B:** Pros y contras.

## Consecuencias
Impacto positivo, trade-offs aceptados y riesgos a mitigar.
```

---

## 4. Criterios de Calidad y Definición de Terminado (DoD)
Antes de pasar a la Fase 3 (Implementación), verifica que:
- [ ] Cada requisito funcional (`RF`) y no funcional (`RNF`) tiene respaldo en el diseño.
- [ ] Los acoplamientos entre módulos están justificados y no hay dependencias circulares.
- [ ] Los contratos de entrada/salida y los casos de error están completamente definidos.
- [ ] Los diagramas Mermaid son válidos, legibles y coherentes con el texto.
- [ ] Las decisiones técnicas importantes cuentan con justificación (ADR o sección dedicada) en `docs/02-diseno/`.
