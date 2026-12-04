---
name: 01-analisis
description: >-
  Guía paso a paso para la Fase 1 de Análisis y Levantamiento de Requerimientos.
  Úsalo cuando el usuario necesite definir el alcance, analizar un problema,
  redactar requisitos funcionales/no funcionales, historias de usuario o casos de uso.
---

# Fase 1: Análisis y Levantamiento de Requerimientos

## 1. Objetivo
Comprender en profundidad el problema de negocio o técnico, identificar a los actores involucrados, delimitar el alcance del sistema y producir una especificación clara, verificable y libre de ambigüedades en `docs/01-requerimientos/`.

---

## 2. Entradas y Salidas
- **Entradas:** Descripción de la necesidad del usuario, documentos de contexto, reglas de negocio existentes o restricciones técnicas.
- **Ubicación de salida:** `docs/01-requerimientos/`
- **Artefactos esperados:**
  - `docs/01-requerimientos/especificacion-requerimientos.md` (SRS / visión general, alcance, requisitos funcionales y no funcionales).
  - `docs/01-requerimientos/historias-usuario.md` (si aplica metodología ágil, con criterios de aceptación).
  - `docs/01-requerimientos/glosario.md` (términos clave del dominio, si hay vocabulario especializado).

---

## 3. Procedimiento Paso a Paso

### Paso 1: Comprensión del Contexto y Alcance
1. Identifica el **propósito principal** del sistema o funcionalidad.
2. Define explícitamente qué está **dentro del alcance (In-Scope)** y qué queda **fuera del alcance (Out-of-Scope)**.
3. Identifica **actores / roles** (usuarios finales, administradores, sistemas externos, procesos automáticos).
4. Detecta **supuestos, dependencias y restricciones** (tecnológicas, legales, de tiempo o presupuesto).

### Paso 2: Levantamiento de Ambigüedades
Si la solicitud inicial es incompleta o ambigua:
- Formula preguntas concretas y agrupadas al usuario antes de asumir reglas críticas.
- Prioriza aclarar: reglas de negocio, validaciones, permisos, volúmenes esperados y manejo de excepciones.

### Paso 3: Especificación de Requisitos Funcionales (`RF`)
Redacta cada requisito de forma atómica, verificable y con identificador único (`RF-01`, `RF-02`, ...):
- **Título:** Nombre corto y descriptivo.
- **Descripción:** Comportamiento exacto usando verbos observables ("El sistema debe permitir...").
- **Prioridad:** `Alta (Must)` | `Media (Should)` | `Baja (Could)`.
- **Actor(es):** Quién inicia o interactúa con la funcionalidad.
- **Reglas de negocio / Validaciones:** Condiciones obligatorias y casos de error esperados.

### Paso 4: Especificación de Requisitos No Funcionales (`RNF`)
Documenta atributos de calidad medibles (`RNF-01`, `RNF-02`, ...):
- **Rendimiento:** Tiempos de respuesta máximos, concurrencia esperada.
- **Seguridad:** Autenticación, autorización (RBAC), cifrado, protección de datos.
- **Disponibilidad y Confiabilidad:** Tolerancia a fallos, respaldos, recuperación.
- **Mantenibilidad y Portabilidad:** Estándares, compatibilidad de navegadores/SO, observabilidad/logs.
- **Usabilidad y Accesibilidad:** Idioma, claridad de mensajes de error, estándares WCAG si aplica.

### Paso 5: Historias de Usuario y Criterios de Aceptación
Para cada funcionalidad clave, define criterios de aceptación comprobables en formato **Dado / Cuando / Entonces (Gherkin)**:

```markdown
### HU-01: [Título de la historia]
- **Como** [rol]
- **Quiero** [funcionalidad]
- **Para** [beneficio de negocio]
- **Requisitos relacionados:** `RF-01`

#### Criterios de Aceptación
- **Escenario 1 (Camino feliz):**
  - **Dado** que el usuario cumple [precondición]
  - **Cuando** realiza [acción]
  - **Entonces** el sistema responde con [resultado esperado]
- **Escenario 2 (Error / Validación):**
  - **Dado** que [condición inválida]
  - **Cuando** intenta [acción]
  - **Entonces** el sistema muestra [mensaje de error] y no modifica el estado.
```

---

## 4. Criterios de Calidad y Definición de Terminado (DoD)
Antes de dar por cerrada la Fase 1, verifica que:
- [ ] Todos los requisitos tienen un ID único (`RF-XX`, `RNF-XX`) y prioridad asignada.
- [ ] No existen requisitos vagos (evita frases como "el sistema debe ser rápido" o "fácil de usar" sin métricas).
- [ ] Se contemplan tanto los flujos principales como los flujos alternos y de error.
- [ ] El alcance negativo ("Qué NO hará el sistema") está documentado.
- [ ] Los archivos están guardados y correctamente estructurados en `docs/01-requerimientos/`.
