---
name: 03-implementacion
description: >-
  Guía paso a paso para la Fase 3 de Implementación y Codificación.
  Úsalo cuando se vaya a escribir, refactorizar o integrar código fuente en src/,
  siguiendo el diseño aprobado y buenas prácticas de ingeniería de software.
---

# Fase 3: Implementación y Construcción

## 1. Objetivo
Materializar el diseño documentado en `docs/02-diseno/` mediante código limpio, seguro, modular, mantenible y fiel a los requisitos de `docs/01-requerimientos/`, ubicando toda la lógica productiva dentro de `src/`.

---

## 2. Entradas y Salidas
- **Entradas:** Especificación en `docs/01-requerimientos/` y diseño técnico en `docs/02-diseno/`.
- **Ubicación de salida:** `src/` (y archivos de configuración del proyecto en la raíz si aplica).
- **Artefactos esperados:**
  - Código fuente organizado por módulos/capas según `docs/02-diseno/arquitectura.md`.
  - Archivos de configuración de dependencias y linters/formatters (sin secretos).
  - Documentación técnica inline (docstrings/JSDoc) en interfaces públicas y lógica compleja.

---

## 3. Procedimiento Paso a Paso

### Paso 1: Preparación del Entorno y Estructura Base
1. Revisa el diseño en `docs/02-diseno/` para confirmar módulos, contratos y dependencias.
2. Verifica o inicializa la estructura de paquetes dentro de `src/` de manera coherente con la arquitectura definida.
3. Configura variables de entorno mediante archivos de ejemplo (`.env.example`), asegurando que `.env` permanezca en `.gitignore`.

### Paso 2: Implementación Incremental (De Adentro hacia Afuera)
1. **Núcleo / Dominio:** Implementa primero entidades, tipos, modelos, reglas de negocio puras y errores de dominio (sin depender de infraestructura externa).
2. **Servicios / Casos de Uso:** Implementa la lógica de aplicación orquestando validaciones y puertos/interfaces.
3. **Adaptadores / Infraestructura / Capa de Entrada:** Implementa persistencia, clientes externos, controladores HTTP o interfaz CLI.
4. Implementa en incrementos pequeños y compilables/ejecutables; evita cambios masivos sin verificar.

### Paso 3: Estándares de Código y Buenas Prácticas
- **Principios SOLID y Cohesión:**
  - Funciones cortas, con una única responsabilidad y anidamiento poco profundo (usa retornos tempranos / *guard clauses*).
  - Evita duplicación de lógica (DRY): extrae utilidades o helpers compartidos cuando dos bloques repitan comportamiento.
- **Manejo Explícito de Errores:**
  - Nunca silencies excepciones (`catch` vacíos).
  - Valida todas las entradas en los límites del sistema (formularios, APIs, argumentos CLI, archivos externos).
  - Devuelve mensajes de error claros hacia el usuario sin exponer trazas internas ni secretos.
- **Seguridad:**
  - Usa consultas parametrizadas / ORMs seguros (previene inyección SQL).
  - Escapa/sanitiza salidas cuando aplique (previene XSS/inyección).
  - Nunca incrustes contraseñas, tokens o llaves en el código fuente.
- **Documentación y Comentarios:**
  - Incluye docstrings claros en funciones/clases públicas.
  - Comenta únicamente el *porqué* de decisiones o restricciones no evidentes.

### Paso 4: Autoverificación Antes de Pasar a Pruebas
1. Ejecuta el compilador, verificador de tipos o linter configurado en el proyecto (si existe).
2. Comprueba que no queden archivos temporales, código muerto, impresiones de depuración (`console.log`/`print` residuales) ni `TODO` críticos sin registrar.
3. Si durante la implementación descubres que el diseño debe cambiar, **actualiza también el documento correspondiente en `docs/02-diseno/`** para mantener la trazabilidad.

---

## 4. Criterios de Calidad y Definición de Terminado (DoD)
Antes de considerar terminada una funcionalidad en la Fase 3, verifica que:
- [ ] El código cumple estrictamente con los requisitos (`RF-XX`) y contratos definidos en `docs/02-diseno/`.
- [ ] La estructura dentro de `src/` respeta la separación de responsabilidades acordada.
- [ ] No hay credenciales, rutas absolutas locales ni configuraciones acopladas a una máquina específica.
- [ ] El manejo de errores y validaciones de entrada está implementado para todos los casos de borde conocidos.
- [ ] El código compila/arranca sin errores de sintaxis ni advertencias críticas de linter/tipado.
