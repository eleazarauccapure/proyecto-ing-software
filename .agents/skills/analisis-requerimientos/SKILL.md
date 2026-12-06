---
name: analisis-requerimientos
description: >-
  Guía estructurada para la fase de análisis y levantamiento de requerimientos.
  Úsala cuando el usuario necesite definir el alcance de un proyecto o funcionalidad,
  redactar historias de usuario, especificar casos de uso, definir requisitos
  funcionales y no funcionales o establecer criterios de aceptación comprobables.
---

# Análisis y Levantamiento de Requerimientos

## Objetivo
Comprender el problema de negocio o técnico, delimitar el alcance del sistema e identificar actores, flujos y restricciones para generar una especificación clara, trazable y verificable en `docs/01-requerimientos/`.

## Entradas y Salidas
- **Entradas:** Necesidad del usuario, reglas de negocio, contexto del dominio o restricciones técnicas.
- **Ubicación de salida:** `docs/01-requerimientos/`
- **Artefactos esperados:**
  - `docs/01-requerimientos/especificacion-requerimientos.md` (alcance, actores, `RF-XX`, `RNF-XX` y casos de uso).
  - `docs/01-requerimientos/historias-usuario.md` (historias de usuario y criterios de aceptación).
  - `docs/01-requerimientos/glosario.md` (términos clave del dominio cuando exista vocabulario especializado).

## Procedimiento

### 1. Contexto, Alcance y Actores
1. Define el **propósito principal** del sistema o módulo.
2. Delimita explícitamente qué entra (**In-Scope**) y qué queda fuera (**Out-of-Scope**).
3. Identifica **actores y roles** (usuarios finales, administradores, sistemas externos, tareas programadas).
4. Registra **supuestos, dependencias y restricciones** (legales, tecnológicas, de plataforma o presupuesto).
5. Si existen ambigüedades críticas en reglas de negocio, permisos o excepciones, formula preguntas concretas al usuario antes de asumir comportamientos.

### 2. Requisitos Funcionales (`RF`) y No Funcionales (`RNF`)
- **`RF-XX` (Funcionales):** Redacta requisitos atómicos y observables (*"El sistema debe permitir..."*) con identificador único, prioridad (`Alta` | `Media` | `Baja`), actor(es) y validaciones.
- **`RNF-XX` (No Funcionales):** Documenta atributos medibles:
  - **Rendimiento:** tiempos de respuesta máximos y concurrencia esperada.
  - **Seguridad:** autenticación, control de acceso (RBAC), cifrado y protección de datos.
  - **Confiabilidad y Disponibilidad:** manejo de fallos, respaldos y recuperación.
  - **Usabilidad y Accesibilidad:** idioma, mensajes de error claros y accesibilidad.
  - **Mantenibilidad y Portabilidad:** compatibilidad, logs y observabilidad.

### 3. Casos de Uso
Para flujos centrales o complejos, documenta cada caso de uso con identificador único (`CU-01`, `CU-02`, ...):

```markdown
### CU-01: [Nombre del Caso de Uso]
- **Actor principal:** [Rol]
- **Requisitos relacionados:** `RF-01`
- **Precondiciones:** [Estado requerido antes de iniciar]
- **Flujo principal:**
  1. [Paso del actor]
  2. [Respuesta del sistema]
- **Flujos alternos / Excepciones:**
  - **2a.** [Condición de error o variante] -> [Acción del sistema y estado resultante]
- **Postcondiciones:** [Estado garantizado al finalizar]
```

### 4. Historias de Usuario y Criterios de Aceptación
Documenta cada historia (`HU-01`, `HU-02`, ...) con criterios de aceptación verificables en formato **Dado / Cuando / Entonces (Gherkin)**:

```markdown
### HU-01: [Título breve]
- **Como** [rol]
- **Quiero** [funcionalidad]
- **Para** [valor o beneficio]
- **Requisitos relacionados:** `RF-01`

#### Criterios de Aceptación
- **Escenario 1 (Camino feliz):**
  - **Dado** que [precondición]
  - **Cuando** [acción]
  - **Entonces** [resultado observable esperado]
- **Escenario 2 (Validación / Error):**
  - **Dado** que [condición inválida]
  - **Cuando** [intento de acción]
  - **Entonces** [mensaje de error] y el estado no cambia.
```

## Validación y Definición de Terminado (DoD)
Antes de dar por cerrada la fase, comprueba que:
- [ ] Todos los requisitos (`RF-XX`, `RNF-XX`), casos de uso (`CU-XX`) e historias (`HU-XX`) tienen ID único y trazabilidad entre sí.
- [ ] No hay métricas vagas (como "rápido" o "intuitivo" sin criterio verificable).
- [ ] Están cubiertos el flujo principal, flujos alternos y casos de error.
- [ ] El alcance negativo (**Out-of-Scope**) está explícito.
- [ ] Los archivos generados residen en `docs/01-requerimientos/` y son coherentes entre sí.
