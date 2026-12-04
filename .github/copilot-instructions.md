# Instrucciones del Proyecto para Asistentes de IA

Este documento define las directrices generales, la estructura del repositorio y el flujo de trabajo de ingeniería de software que debes seguir al asistir en este proyecto.

## 1. Idioma y Estilo de Comunicación

- **Idioma principal:** Toda la documentación, análisis, especificaciones de diseño, planes de prueba y respuestas al usuario deben redactarse en **español** claro, preciso y profesional.
- **Código fuente:** Mantén consistencia en el idioma elegido para identificadores (preferiblemente inglés o español consistente según el módulo, sin mezclar innecesariamente). Los comentarios deben explicar el *porqué* de decisiones no obvias, no repetir lo que hace el código.
- **Trazabilidad:** Todo artefacto debe mantener trazabilidad con las fases anteriores (por ejemplo, enlazar requisitos `RF-XX` / `RNF-XX` con decisiones de diseño, módulos en `src/` y casos de prueba en `tests/` y `docs/04-pruebas/`).

## 2. Estructura del Repositorio

```text
.
├── .agent/
│   └── skills/              # Skills por fase del ciclo de vida del software
│       ├── 01-analisis.md
│       ├── 02-diseno.md
│       ├── 03-implementacion.md
│       └── 04-pruebas.md
├── .github/
│   └── copilot-instructions.md
├── docs/
│   ├── 01-requerimientos/   # Especificación de requisitos, historias de usuario, alcance
│   ├── 02-diseno/           # Arquitectura, diagramas (Mermaid), modelos de datos, ADRs
│   └── 04-pruebas/          # Estrategia, planes, matrices de trazabilidad y reportes
├── src/                     # Código fuente de la aplicación
├── tests/                   # Pruebas automatizadas (unitarias, integración, E2E)
└── .gitignore
```

## 3. Flujo de Trabajo por Fases (Skills)

Antes de ejecutar tareas de una fase específica, consulta y aplica el skill correspondiente en `.agent/skills/`:

1. **Fase 1 — Análisis y Requerimientos (`.agent/skills/01-analisis.md`):**
   - Comprender el problema, actores, casos de uso y restricciones.
   - Documentar requisitos funcionales (`RF`), no funcionales (`RNF`) y criterios de aceptación en `docs/01-requerimientos/`.
2. **Fase 2 — Diseño y Arquitectura (`.agent/skills/02-diseno.md`):**
   - Definir arquitectura, componentes, contratos de API/interfaces, modelo de datos y decisiones técnicas (ADRs) en `docs/02-diseno/`.
   - Validar que el diseño cubra todos los requisitos definidos.
3. **Fase 3 — Implementación (`.agent/skills/03-implementacion.md`):**
   - Escribir código modular, legible y seguro dentro de `src/` respetando el diseño aprobado.
   - Aplicar principios SOLID, manejo explícito de errores y evitar duplicación de lógica.
4. **Fase 4 — Pruebas y Calidad (`.agent/skills/04-pruebas.md`):**
   - Diseñar el plan y matriz de pruebas en `docs/04-pruebas/`.
   - Implementar y ejecutar pruebas automatizadas en `tests/`, verificando casos límite y cobertura de criterios de aceptación.

## 4. Principios Generales de Ingeniería y Calidad

- **No asumir sin validar:** Si faltan requisitos críticos o existen ambigüedades arquitectónicas, plantea preguntas concretas antes de implementar.
- **Cambios incrementales y verificables:** Realiza cambios acotados, cohesivos y verificables mediante pruebas o validaciones locales.
- **Seguridad por defecto:** Nunca almacenes credenciales, tokens, claves API ni secretos en el repositorio. Valida todas las entradas externas.
- **Evidencia real:** Solo reporta pruebas, compilaciones o verificaciones como exitosas después de haberlas ejecutado y comprobado sus resultados.
