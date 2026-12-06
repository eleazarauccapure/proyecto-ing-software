# Guía de Diseño de Interfaz (UI) y Alineación con Figma

**Proyecto:** Plataforma de Gestión de Pedidos, Reservas e Inventario para Pizzería y Sandwichería  
**Enfoque:** *Mobile-First* responsivo (`React + Vite`)  
**Requisitos cubiertos:** `RF-01`..`RF-14`, `RNF-02`, `RNF-05`, `RNF-08`, `HU-01`..`HU-11`  

---

## 1. Inspección Verificada del Archivo Figma

Se consultó el archivo de Figma del proyecto (`fileKey: eE3Z6ZiaK8wOv3zVHfcnVp`, nombre `proyecto-ing-software`, página `Page 1` / nodo `0:1`) mediante `figma-developer-mcp`:

| Elemento Verificado en Figma | ID Nodo | Propiedades Observadas |
| :--- | :--- | :--- |
| **Frame base móvil** | `1:2` | Nombre: `iPhone 16 - 1`, tipo `FRAME`, dimensiones `393 x 852 px`, fondo `#FFFFFF`, layout `none`. |
| **Texto inicial de prueba** | `1:3` | Nombre/Texto: `"Hola Mundo"`, tamaño `69 x 15 px`, fuente `Inter`, peso `400`, tamaño `12 px`, interlineado `1.21em`, color `#000000`. |
| **Librería de componentes** | — | `components: {}`, `componentSets: {}` (aún sin componentes reutilizables publicados en Figma). |

### Estado Real vs. Pendientes de Diseñar en Figma
De acuerdo con la regla de trazabilidad visual, no se inventan componentes ni paletas no presentes en el archivo actual. El nodo `0:1` funciona únicamente como lienzo base (`393 x 852 px`, fondo blanco `#FFFFFF`, tipografía base `Inter`, texto oscuro `#000000`).

Quedan **pendientes de diseñar en Figma** antes o durante el refinamiento visual:
- Paleta cromática de marca (color primario, acentos de acción, estados semánticos `éxito`, `advertencia/stock bajo`, `error`).
- Pantallas detalladas para Cliente, Tablero de Cocina/Caja y Panel Administrativo.
- Estados visuales completos (`loading`, `empty`, `error`, `disabled` / `Agotado`) y activos gráficos/iconografía.

---

## 2. Sistema de Breakpoints y Layout Base (*Mobile-First*)

La guía de pantallas toma como viewport base exacto el frame `iPhone 16` verificado en Figma (`393 x 852 px`):

| Breakpoint | Rango de Ancho | Dispositivo Objetivo | Disposición de Layout |
| :--- | :--- | :--- | :--- |
| **Base (`xs`)** | `320 px – 767 px` *(ref. `393 x 852`)* | Smartphone (`iPhone 16`) | Columna única, barra de navegación inferior fija (*bottom nav*) para Cliente y cabecera compacta superior. |
| **Tablet (`md`)** | `768 px – 1023 px` | Tablet de salón / caja | Grid de 2 columnas para catálogo; tablero de cocina en 2–3 columnas desplazables. |
| **Desktop (`lg`)** | `>= 1024 px` *(ref. `>= 1280`)* | PC de caja, cocina y admin | Barra lateral fija para Operador/Admin, tablero Kanban de pedidos en tiempo real y tablas con filtros completos. |

### Tokens Base Derivados + Tokens Funcionales Requeridos
- **Verificados en Figma:**
  - `--viewport-mobile-width`: `393px`
  - `--viewport-mobile-height`: `852px`
  - `--color-surface-base`: `#FFFFFF`
  - `--color-text-primary`: `#000000`
  - `--font-family-base`: `'Inter', system-ui, sans-serif`
- **Tokens estructurales a definir en código/Figma (sin hardcodear colores definitivos de marca hasta aprobación):** variables CSS semánticas (`--color-accent`, `--color-danger`, `--color-warning`, `--color-success`, `--space-1`..`--space-6`, `--radius-md`), con tamaño mínimo de cuerpo `14px`–`16px` en controles móviles (reservando `12px` observado en Figma únicamente para etiquetas secundarias/captions).

---

## 3. Inventario de Pantallas y Mapeo con Historias de Usuario

### 3.1 Vistas del Cliente (`ACT-01` — Prioridad `393 x 852 px`)

| Ruta / Pantalla | Historia(s) | Contenido Principal (Mobile-First) | Estado en Figma |
| :--- | :--- | :--- | :--- |
| `/login` y `/registro` | `HU-01` | Formulario correo/contraseña, botón primario ancho completo, mensajes de error inline. | Pendiente en Figma |
| `/` (Menú Digital) | `HU-04` | Buscador superior, chips horizontales de categorías (`Pizzas`, `Sándwiches`, `Bebidas`), tarjetas de producto con badge `Agotado` cuando falta stock y acceso flotante al carrito. | Marco base `1:2` (`393x852`), contenido pendiente |
| Modal / Sheet `Personalizar Producto` | `HU-04` | *Bottom sheet* móvil con ingredientes base, checkboxes de extras (`+ S/ X.XX`) o exclusiones y cálculo dinámico del subtotal antes de agregar. | Pendiente en Figma |
| `/carrito` (Checkout) | `HU-05` | Resumen de ítems editables, selector `Recojo en local` / `Delivery` (campos condicionales dirección + teléfono), selector `Pago simulado` / `Contraentrega` y botón confirmar. | Pendiente en Figma |
| `/pedidos/:id` (Seguimiento) | `HU-07` | Código de pedido, línea de tiempo en vivo (`Confirmado` -> `En preparación` -> `Listo` -> `En camino` -> `Entregado`) actualizada vía WebSocket. | Pendiente en Figma |
| `/reservas` | `HU-09`, `HU-10` | Selector fecha/hora/comensales, verificación de disponibilidad, lista de reservas propias con botón cancelar (`>= 60 min` antes). | Pendiente en Figma |

### 3.2 Vistas Operativas Cajero / Mesero (`ACT-02` — Tablet / Desktop y Móvil)

| Ruta / Pantalla | Historia(s) | Contenido Principal | Estado en Figma |
| :--- | :--- | :--- | :--- |
| `/operacion/tablero` | `HU-07` | Cola en tiempo real agrupada por estado (`Confirmado`, `En preparación`, `Listo`, `En camino`), botón único de avance de estado, modal obligatorio de motivo al cancelar y badge de pago pendiente/pagado. | Pendiente en Figma |
| `/operacion/nuevo-pedido` | `HU-06` | Toma rápida de comanda en mostrador o mesa, selector de mesa, registro de pago inmediato o pendiente. | Pendiente en Figma |
| `/operacion/reservas` | `HU-10` | Agenda del día con acciones rápidas (`Check-in / En curso`, `Completada`, `No-show`). | Pendiente en Figma |

### 3.3 Vistas de Administrador (`ACT-03` — Desktop prioritario + responsivo)

| Ruta / Pantalla | Historia(s) | Contenido Principal | Estado en Figma |
| :--- | :--- | :--- | :--- |
| `/admin/catalogo` | `HU-02`, `HU-03` | Tabla/lista de productos, switch activo/inactivo y editor de receta (insumos + cantidades) y extras. | Pendiente en Figma |
| `/admin/inventario` | `HU-08` | Listado de insumos con indicador visual de alerta (`stock_actual <= stock_minimo`), formulario de ingreso/ajuste con motivo y consulta de kardex. | Pendiente en Figma |
| `/admin/reportes` | `HU-11` | Filtro de fecha y modalidad, tarjetas KPI (ventas netas, pedidos válidos, cancelados, ticket promedio), tabla top productos/consumo y botón `Exportar CSV`. | Pendiente en Figma |

---

## 4. Desglose de Componentes Reutilizables y Estados UI

Cada componente en `src/frontend/src/shared/components/` y `features/` debe implementar de manera explícita los 5 estados estándar:

1. **`default`:** Render normal con datos válidos.
2. **`loading`:** *Skeletons* en listas de menú/reportes y spinner con texto accesible + bloqueo de doble clic en botones de confirmación (`POST /pedidos`, `POST /reservas`).
3. **`empty`:** Mensaje claro y acción sugerida (ej. *"Tu carrito está vacío — Explora el menú"* o *"Sin pedidos para la fecha seleccionada"*).
4. **`error`:** Alerta visible en español derivada de `error.message` del backend, con acción de reintento o corrección en campo específico (sin recargar la página ni perder datos del formulario/carrito).
5. **`disabled`:** Botones o tarjetas inactivas con indicación explícita de causa (ej. producto `Agotado`, transición no permitida, reserva fuera de plazo de cancelación).

### Componentes Compartidos Clave
- `ProductCard`: imagen/placeholder, nombre, precio base, badge de disponibilidad, botón `+ Agregar`.
- `IngredientCustomizerSheet`: modal/drawer adaptable (bottom sheet en `393px`, modal centrado en `>= 768px`).
- `OrderStatusStepper`: indicador progresivo accesible con estado activo y timestamps.
- `StockAlertBanner`: aviso persistente para `ADMIN` cuando existan insumos `<= stock_minimo`.
- `FormField`: label asociado por `htmlFor`, input con área táctil `>= 44px`, mensaje de error vinculado con `aria-describedby`.

---

## 5. Accesibilidad (`RNF-02`, `RNF-05`)

- **Objetivos táctiles:** Todos los botones, chips de categoría, checkboxes de extras y controles de cantidad (`-` / `+`) deben tener mínimo `44 x 44 px` en dispositivos móviles.
- **Contraste y semántica:** Relación de contraste mínima `4.5:1` para texto normal (WCAG 2.1 AA). Uso de elementos semánticos (`<header>`, `<main>`, `<nav>`, `<button>`, `<dialog>`).
- **Navegación por teclado y lectores:** Foco visible (`:focus-visible`), orden lógico de tabulación y atributos `aria-live="polite"` en notificaciones de cambio de estado del pedido en tiempo real.
- **Prevención de desbordamiento:** Prohibido `overflow-x` horizontal en `393 x 852 px`; tablas administrativas envueltas en contenedores responsivos o transformadas en tarjetas en móvil.
