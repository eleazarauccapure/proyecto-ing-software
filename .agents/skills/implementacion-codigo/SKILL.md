---
name: implementacion-codigo
description: >-
  Guía estructurada para la fase de implementación y construcción de código fuente.
  Úsala cuando el usuario vaya a desarrollar, refactorizar o integrar módulos en src/,
  aplicando buenas prácticas, estructura modular, código limpio, manejo de errores
  y estándares de seguridad alineados con el diseño técnico.
---

# Implementación de Código Limpio y Modular

## Objetivo
Materializar las especificaciones de `docs/01-requerimientos/` y la arquitectura de `docs/02-diseno/` dentro de `src/` mediante código limpio, modular, legible, seguro y fácilmente testeable.

## Entradas y Salidas
- **Entradas:** Requisitos en `docs/01-requerimientos/` y planos técnicos en `docs/02-diseno/`.
- **Ubicación de salida:** `src/` (y configuración base en la raíz si aplica).
- **Artefactos esperados:**
  - Código fuente organizado por módulos/capas según `docs/02-diseno/arquitectura.md`.
  - Configuración de dependencias, variables de ejemplo (`.env.example`) y linters/formatters sin secretos.
  - Documentación breve en interfaces públicas y comentarios que expliquen decisiones no obvias.

## Procedimiento

### 1. Preparación y Alineación Arquitectónica
1. Revisa `docs/02-diseno/` para confirmar estructura de carpetas, contratos, modelo de datos y componentes UI.
2. Verifica o crea la estructura modular en `src/` respetando la dirección de dependencias definida (por ejemplo: dominio independiente de infraestructura).
3. Mantén archivos de configuración sensibles (`.env`) excluidos en `.gitignore` y documenta variables requeridas en `.env.example`.

### 2. Construcción Incremental
Implementa en incrementos pequeños y verificables, preferiblemente de adentro hacia afuera:
1. **Núcleo / Dominio:** entidades, tipos, reglas de negocio puras y excepciones/errores de dominio.
2. **Aplicación / Casos de Uso:** orquestación de validaciones, flujos de negocio e interfaces/puertos.
3. **Infraestructura / Adaptadores / UI:** repositorios, clientes HTTP, controladores, vistas/componentes alineados con `docs/02-diseno/diseno-interfaz.md`.

### 3. Buenas Prácticas y Código Limpio
- **Cohesión y Modularidad:**
  - Funciones pequeñas, con responsabilidad única y baja complejidad ciclomática.
  - Usa retornos tempranos (*guard clauses*) para mantener el anidamiento superficial.
  - Respeta principios SOLID: depende de abstracciones en los límites entre capas y evita clases o módulos "dios".
- **Cero Duplicación (DRY):**
  - Si dos bloques repiten lógica o validaciones equivalentes, extrae un helper reutilizable o parametriza el comportamiento.
  - Reutiliza utilidades y patrones ya existentes en el repositorio antes de crear nuevos.
- **Legibilidad y Convenciones:**
  - Usa nombres descriptivos y consistentes para variables, funciones, clases y archivos (sin abreviaturas crípticas ni mezcla arbitraria de idiomas).
  - Documenta clases/funciones públicas con docstrings o JSDoc concisos; comenta el *porqué*, no lo que el código ya expresa.
- **Manejo Explícito de Errores y Validaciones:**
  - Valida todas las entradas externas en la frontera del sistema (formularios, APIs, CLI, archivos).
  - Nunca silencies excepciones con bloques `catch` vacíos; propaga, transforma o registra con contexto útil.
  - Devuelve mensajes de error claros sin exponer stack traces internos ni información sensible.
- **Seguridad por Defecto:**
  - Usa consultas parametrizadas o bindings seguros (previene inyección SQL).
  - Sanitiza o escapa salidas y entradas no confiables (previene XSS / inyección de comandos).
  - Nunca escribas credenciales, tokens, contraseñas o rutas locales absolutas en el código.

### 4. Autoverificación y Sincronización
1. Ejecuta el compilador, verificador de tipos, linter o formatter configurado en el proyecto y corrige advertencias críticas.
2. Elimina código muerto, imports sin usar y logs de depuración residuales (`console.log`, `print`).
3. Si durante la implementación surge un ajuste necesario al contrato o arquitectura, **actualiza `docs/02-diseno/`** para mantener la trazabilidad.

## Validación y Definición de Terminado (DoD)
Antes de pasar a pruebas formales, comprueba que:
- [ ] La implementación cumple los `RF-XX`, contratos y flujos de `docs/02-diseno/`.
- [ ] Los módulos dentro de `src/` mantienen bajo acoplamiento, alta cohesión y ausencia de lógica duplicada.
- [ ] Las validaciones de frontera y casos de error están cubiertas de forma explícita.
- [ ] No existen secretos, rutas absolutas locales ni impresiones de depuración en el diff.
- [ ] El proyecto compila/arranca y pasa linter y verificador de tipos (si están configurados).
