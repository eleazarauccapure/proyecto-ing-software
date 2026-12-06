---
name: diseno-software
description: >-
  Guía estructurada para la fase de diseño y arquitectura de software. Úsala cuando
  el usuario necesite definir la arquitectura del sistema, crear diagramas técnicos,
  modelar datos, especificar contratos de API, registrar ADRs o analizar e integrar
  diseños de interfaz desde Figma.
---

# Diseño de Software, Arquitectura e Interfaz

## Objetivo
Transformar los requisitos de `docs/01-requerimientos/` en una arquitectura modular, trazable y verificable, cubriendo componentes, diagramas, modelo de datos, contratos de interfaz e integración visual desde Figma antes de implementar en `src/`.

## Entradas y Salidas
- **Entradas:** `docs/01-requerimientos/` (`RF-XX`, `RNF-XX`, `CU-XX`, `HU-XX`) y, cuando aplique, enlaces de Figma de la interfaz.
- **Ubicación de salida:** `docs/02-diseno/`
- **Artefactos esperados:**
  - `docs/02-diseno/arquitectura.md` (estilo arquitectónico, módulos, dependencias, estructura de `src/` y diagramas).
  - `docs/02-diseno/modelo-datos.md` (entidades, relaciones, restricciones, índices y diagrama ER).
  - `docs/02-diseno/contratos-api.md` (endpoints/interfaces, DTOs, validaciones y catálogo de errores).
  - `docs/02-diseno/diseno-interfaz.md` (cuando exista UI/Figma: pantallas, componentes, tokens visuales, estados y flujo de navegación).
  - `docs/02-diseno/adr-XXX-<titulo>.md` (Registros de Decisiones Arquitectónicas relevantes).

## Procedimiento

### 1. Trazabilidad y Drivers Arquitectónicos
1. Revisa los documentos en `docs/01-requerimientos/`.
2. Identifica los `RNF` críticos (rendimiento, seguridad, escalabilidad, mantenibilidad, integraciones).
3. Mapea cada `RF` y `RNF` a los módulos o componentes responsables de cumplirlo.

### 2. Arquitectura, Módulos y Diagramas
1. Elige un estilo arquitectónico proporcionado al problema (monolito modular, capas, hexagonal/puertos y adaptadores, cliente-servidor, etc.), evitando sobreingeniería.
2. Define los límites entre módulos y sus reglas de dependencia (sin dependencias circulares).
3. Proyecta la estructura objetivo de carpetas en `src/` y `tests/`.
4. Documenta diagramas claros en **Mermaid**:
   - `flowchart` para vista de componentes y flujo de dependencias.
   - `sequenceDiagram` para flujos críticos, autenticación o integraciones externas.
   - `classDiagram` cuando el dominio requiera modelar jerarquías o puertos/adaptadores.

### 3. Modelado de Datos
1. Especifica entidades, atributos, tipos, llaves primarias/foráneas y restricciones (`NOT NULL`, `UNIQUE`, `CHECK`).
2. Incluye un diagrama `erDiagram` en Mermaid coherente con las tablas/colecciones definidas.
3. Documenta índices para consultas frecuentes, política de borrado (lógico vs. físico) y estrategia de migraciones.

### 4. Contratos e Interfaces
1. Define entradas, salidas, tipos de datos y formatos (JSON, eventos, firmas de servicios).
2. Especifica reglas de validación en frontera y un catálogo uniforme de errores (código, mensaje público, causa).
3. Documenta autenticación, autorización por rol y límites (paginación, timeouts, idempotencia).

### 5. Diseño de Interfaz con Figma
Cuando el proyecto incluya prototipos o pantallas en Figma:
1. Extrae la estructura real del archivo/nodo usando `figma-developer-mcp` (`get_figma_data` con `fileKey` y `nodeId` del enlace; y `download_figma_images` si se requieren recursos gráficos o íconos).
2. Documenta en `docs/02-diseno/diseno-interfaz.md`:
   - **Inventario de pantallas y flujos:** mapeo directo entre frames de Figma, `HU-XX` y rutas/vistas de la aplicación.
   - **Tokens visuales:** paleta de colores, tipografía, espaciados, bordes y breakpoints observados en Figma.
   - **Desglose de componentes:** reutilización de componentes UI, props/datos esperados y estados (`default`, `loading`, `empty`, `error`, `disabled`).
   - **Accesibilidad y responsive:** contraste, etiquetas semánticas, navegación por teclado y adaptación móvil/escritorio.
3. No inventes elementos ni estilos no verificados en el nodo de Figma; si faltan pantallas o estados de error, regístralos como pendientes a definir.

### 6. Registro de Decisiones Arquitectónicas (ADR)
Documenta cada decisión técnica clave (stack, base de datos, patrón de estado, autenticación) en `docs/02-diseno/adr-XXX-<titulo>.md` incluyendo: **Contexto**, **Decisión**, **Alternativas consideradas** y **Consecuencias / trade-offs**.

## Validación y Definición de Terminado (DoD)
Antes de pasar a implementación, comprueba que:
- [ ] Todos los `RF-XX` y `RNF-XX` están cubiertos por al menos un componente/módulo.
- [ ] No existen dependencias circulares entre módulos ni contratos ambiguos.
- [ ] Los diagramas Mermaid (`flowchart`, `sequenceDiagram`, `erDiagram`) son sintácticamente válidos y coinciden con el texto.
- [ ] Si hay diseños en Figma, los frames, textos y tokens documentados coinciden con los datos reales extraídos del MCP.
- [ ] Las decisiones técnicas relevantes tienen su ADR o justificación en `docs/02-diseno/`.
