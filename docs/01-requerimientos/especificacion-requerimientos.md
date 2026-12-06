# Especificación de Requerimientos del Sistema (SRS)

**Proyecto:** Plataforma de Gestión de Pedidos, Reservas e Inventario para Pizzería y Sandwichería  
**Versión:** 1.0 (MVP)  
**Fecha:** 2026-12-05  
**Fase:** 1 — Análisis y Levantamiento de Requerimientos  

---

## 1. Propósito y Contexto del Problema

El negocio actual gestiona pedidos, reservas de mesas e inventario de forma manual, lo que provoca:
- Pérdida o duplicación de comandas entre caja/salón y cocina.
- Venta de productos sin disponibilidad real de ingredientes (errores de stock).
- Demoras en la preparación y falta de visibilidad del estado del pedido para clientes y personal.

El sistema tiene como propósito digitalizar y centralizar en tiempo real la toma de pedidos (web móvil, recojo en local, delivery y salón), la reserva de mesas y el control de inventario basado en recetas, garantizando trazabilidad desde el pedido hasta el descuento de insumos y el cierre diario de ventas.

---

## 2. Alcance del Sistema

### 2.1 Dentro del Alcance (`In-Scope` — MVP)
- Autenticación de usuarios y control de acceso basado en roles (`Cliente`, `Cajero/Mesero`, `Administrador`).
- Catálogo digital responsivo (*mobile-first*, referencia visual base en viewport iPhone 16: `393x852 px`) con personalización de ingredientes (agregar/quitar extras o ingredientes base permitidos).
- Carrito de pedidos con soporte para modalidades **Recojo en local**, **Delivery** (para clientes) y **Consumo en local / Mostrador** (registrado por Cajero/Mesero).
- Registro de pagos en modalidad **simulada** (pago en línea simulado) o **contraentrega / en local** (efectivo, tarjeta POS externo validado manualmente).
- Gestión y visualización de estados del pedido en tiempo real entre cocina/caja y cliente.
- Gestión de recetas por producto con descuento automático transaccional de insumos al confirmar un pedido y bloqueo de venta ante stock insuficiente.
- Gestión de insumos, ajustes de inventario y alertas automáticas por umbral de stock mínimo.
- Reserva de mesas por fecha, hora y cantidad de comensales, con control de capacidad y estados de atención.
- Reporte diario de ventas (por fecha, modalidad, medio de pago y productos más vendidos) y resumen de consumo de insumos.

### 2.2 Fuera del Alcance (`Out-of-Scope` — MVP)
- Integración con pasarelas de pago bancarias reales en producción (Stripe, Niubiz, MercadoPago, Culqi, etc.).
- Emisión de comprobantes electrónicos fiscales (SUNAT, AFIP u otros entes tributarios).
- Publicación de aplicaciones nativas compiladas en Google Play Store o Apple App Store (se entrega como aplicación web responsiva).
- Seguimiento GPS en mapa en tiempo real del repartidor.
- Integración automática con plataformas de terceros (Rappi, PedidosYa, Uber Eats) o proveedores externos de compras.
- Gestión de planilla, turnos de personal o contabilidad general.

---

## 3. Actores y Roles

| ID | Actor / Rol | Tipo | Responsabilidades Principales |
| :--- | :--- | :--- | :--- |
| `ACT-01` | **Cliente** | Usuario final | Consulta el menú digital, personaliza productos, arma pedidos (recojo/delivery), realiza reservas de mesa y sigue el estado en tiempo real. |
| `ACT-02` | **Cajero / Mesero** | Personal operativo | Registra pedidos en local/mostrador, valida pagos presenciales o contraentrega, actualiza estados de cocina/entrega y gestiona llegadas de reservas. |
| `ACT-03` | **Administrador** | Gestor del negocio | Administra catálogo, precios, recetas, mesas, insumos, umbrales de stock mínimo, usuarios internos y consulta reportes diarios de ventas. |
| `ACT-04` | **Motor de Inventario y Eventos** | Actor interno del sistema | Ejecuta descuentos atómicos de stock por receta, evalúa umbrales mínimos, emite alertas de reposición y difunde cambios de estado en tiempo real. |

---

## 4. Supuestos, Dependencias y Restricciones

- **Stack tecnológico definido:** Frontend web responsivo en **React + Vite** (diseño *mobile-first* alineado al frame `iPhone 16` de Figma), API REST en **Python (FastAPI)** y base de datos relacional **SQLite** (entorno local/desarrollo) / **PostgreSQL** (producción).
- **Supuestos operativos:** Cada producto vendible tiene una receta asociada con al menos un insumo medible en unidad estándar (gramos, mililitros o unidades), o bien se gestiona como ítem unitario directo (ej. bebidas embotelladas).
- **Supuestos de conectividad:** El local cuenta con conexión estable a internet o red local para sincronizar estados entre caja, cocina y clientes.
- **Restricciones:** No deben almacenarse datos reales de tarjetas bancarias (alcance PCI excluido por uso de pago simulado/contraentrega). Toda interfaz y mensaje de negocio se redacta en español.

---

## 5. Requisitos Funcionales (`RF`)

| ID | Título | Descripción | Prioridad | Actor(es) | Reglas de Negocio / Validaciones |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `RF-01` | Autenticación y control de acceso por roles | El sistema debe permitir el registro de clientes, el inicio/cierre de sesión mediante credenciales y la restricción de rutas/acciones según el rol (`Cliente`, `Cajero/Mesero`, `Administrador`). | `Alta (Must)` | `ACT-01`, `ACT-02`, `ACT-03` | Correo único por usuario; contraseña con longitud mínima de 8 caracteres; cuentas de `Cajero/Mesero` solo las crea el `Administrador`. |
| `RF-02` | Gestión de catálogo y precios | El sistema debe permitir crear, editar, activar/desactivar y categorizar productos (pizzas, sándwiches, bebidas, extras) con precio base, descripción e imagen referencial. | `Alta (Must)` | `ACT-03` | Precio mayor a 0; nombre único dentro de su categoría; los productos desactivados no se muestran en el menú público pero conservan historial en pedidos previos. |
| `RF-03` | Gestión de recetas e ingredientes | El sistema debe permitir asociar a cada producto los insumos base de su receta (cantidad por porción) y definir qué ingredientes adicionales pueden agregarse o excluirse en la personalización. | `Alta (Must)` | `ACT-03` | Cada ingrediente adicional tiene un precio extra (>= 0) y una cantidad de descuento en inventario (> 0). |
| `RF-04` | Consulta de menú y personalización | El sistema debe permitir explorar el catálogo por categoría, buscar productos, visualizar disponibilidad real y personalizar ingredientes permitidos antes de añadir al carrito. | `Alta (Must)` | `ACT-01`, `ACT-02` | Si un ingrediente obligatorio de la receta base no tiene stock suficiente, el producto debe mostrarse como **Agotado** y no permitir agregarlo. |
| `RF-05` | Gestión del carrito de pedidos | El sistema debe permitir agregar, modificar cantidades, ajustar personalizaciones y eliminar ítems del carrito recalculando subtotales, extras y total en tiempo real. | `Alta (Must)` | `ACT-01`, `ACT-02` | Cantidad mínima por ítem = 1; el carrito no puede confirmarse vacío; los precios se recalculan en servidor al confirmar. |
| `RF-06` | Confirmación de pedido web (Recojo / Delivery) | El sistema debe permitir al cliente confirmar un pedido seleccionando modalidad (`Recojo en local` o `Delivery`), dirección (obligatoria en delivery) y método de pago (`Simulado` o `Contraentrega`). | `Alta (Must)` | `ACT-01` | En `Delivery` son obligatorios dirección y teléfono de contacto; se genera un código único de seguimiento (ej. `PED-YYYYMMDD-XXXX`). |
| `RF-07` | Registro de pedidos en local y validación de pago | El sistema debe permitir al Cajero/Mesero registrar pedidos presenciales (mostrador o número de mesa) y marcar pagos recibidos (efectivo, POS externo o contraentrega) como `Pagado`. | `Alta (Must)` | `ACT-02` | Un pedido presencial en mesa requiere identificar la mesa activa; un pedido pagado registra método, monto y usuario que validó el pago. |
| `RF-08` | Gestión y seguimiento de estados en tiempo real | El sistema debe gestionar el ciclo de vida del pedido (`Pendiente` -> `Confirmado` -> `En preparación` -> `Listo` -> `En camino` [solo delivery] -> `Entregado`, o `Cancelado`) y reflejar cada transición en tiempo real en cliente y tablero de cocina/caja. | `Alta (Must)` | `ACT-01`, `ACT-02`, `ACT-04` | Solo se permiten transiciones válidas según máquina de estados; cancelar un pedido ya `Confirmado` o `En preparación` requiere motivo y solo lo ejecuta `Cajero/Mesero` o `Administrador`. |
| `RF-09` | Descuento automático de inventario por receta | Al confirmarse un pedido, el sistema debe verificar disponibilidad y descontar automáticamente del inventario las cantidades exactas de cada insumo según la receta y extras personalizados. | `Alta (Must)` | `ACT-04` | Operación atómica (todo o nada): si algún insumo resulta insuficiente durante la confirmación concurrente, se rechaza el pedido indicando el producto sin stock sin descontar parcialmente. |
| `RF-10` | Gestión de insumos y alertas de stock mínimo | El sistema debe permitir registrar insumos (unidad de medida, stock actual, stock mínimo), registrar entradas/ajustes manuales con motivo y generar alertas visibles cuando el stock sea menor o igual al mínimo configurado. | `Alta (Must)` | `ACT-03`, `ACT-04` | Stock actual no puede ser negativo salvo rechazo de transacción; todo ajuste manual exige motivo (`Compra`, `Merma`, `Corrección`) y registra usuario y fecha. |
| `RF-11` | Reserva de mesas por cliente | El sistema debe permitir al cliente solicitar la reserva de una mesa indicando fecha, hora de inicio, cantidad de personas y notas opcionales, validando disponibilidad según capacidad y horario de atención. | `Media (Should)` | `ACT-01` | No se permiten reservas en fechas/horas pasadas ni para un número de personas mayor a la capacidad máxima de las mesas disponibles; duración estándar configurable (ej. 90 min) para evitar solapamientos. |
| `RF-12` | Gestión de mesas y estado de reservas | El sistema debe permitir administrar el catálogo de mesas (código, capacidad, estado físico) y actualizar el estado de las reservas (`Pendiente`, `Confirmada`, `En curso`, `Completada`, `Cancelada`, `No-show`). | `Media (Should)` | `ACT-02`, `ACT-03` | No se puede asignar dos reservas activas solapadas a la misma mesa; el cliente puede cancelar su reserva con al menos 60 minutos de anticipación. |
| `RF-13` | Reporte diario de ventas y consumo | El sistema debe generar un reporte diario filtrable por fecha y modalidad con total de ventas, cantidad de pedidos, ticket promedio, desglose por método de pago, top productos y resumen de insumos consumidos. | `Media (Should)` | `ACT-03` | Excluye pedidos en estado `Cancelado` de los ingresos netos (mostrándolos en conteo separado de cancelaciones); exportable a CSV/JSON. |
| `RF-14` | Trazabilidad y bitácora operativa | El sistema debe registrar historial de cambios de estado de pedidos/reservas y movimientos de inventario (tipo, cantidad, saldo resultante, referencia de pedido/usuario y marca de tiempo). | `Media (Should)` | `ACT-04`, `ACT-03` | Los registros de bitácora y kardex son de solo inserción (inmutables desde la UI). |

---

## 6. Requisitos No Funcionales (`RNF`)

| ID | Categoría | Requisito Medible |
| :--- | :--- | :--- |
| `RNF-01` | **Rendimiento y Tiempo Real** | El percentil 95 (`p95`) de respuesta de los endpoints de consulta de menú y creación de pedidos debe ser `<= 300 ms` bajo 50 usuarios concurrentes. Los cambios de estado del pedido deben propagarse a clientes y tablero operativo en `<= 2 s` vía WebSocket o Server-Sent Events (SSE). |
| `RNF-02` | **Responsividad (*Mobile-First*)** | La interfaz web debe adaptarse sin desbordamiento horizontal desde `393x852 px` (referencia móvil iPhone 16) hasta pantallas de escritorio `>= 1280 px`, manteniendo controles táctiles con área mínima de `44x44 px`. |
| `RNF-03` | **Seguridad y Control de Acceso** | Las contraseñas deben almacenarse con hashing seguro (`Argon2` o `bcrypt`). Los tokens de sesión (`JWT`) deben expirar en un máximo de `24 h` (o usar refresh token controlado). Cada endpoint protegido debe validar rol y pertenencia de recurso en servidor. |
| `RNF-04` | **Integridad y Concurrencia** | El descuento de inventario (`RF-09`) y la asignación de mesas (`RF-11`, `RF-12`) deben ejecutarse dentro de transacciones ACID con bloqueo pesimista/optimista para garantizar `0` casos de stock negativo o doble reserva en solicitudes simultáneas. |
| `RNF-05` | **Usabilidad y Mensajería** | Todos los formularios deben validar entradas tanto en cliente como en servidor y mostrar mensajes de error accionables en español en `< 1 s`, sin exponer trazas técnicas al usuario final. |
| `RNF-06` | **Confiabilidad y Persistencia** | El esquema de datos debe ser compatible con `SQLite` (desarrollo) y `PostgreSQL` (producción) mediante migraciones versionadas, soportando respaldos diarios automatizados sin pérdida de pedidos confirmados (`RPO <= 24 h` en MVP). |
| `RNF-07` | **Mantenibilidad y Observabilidad** | El backend FastAPI debe exponer logs estructurados (JSON) por solicitud y evento crítico (confirmación, cancelación, ajuste de stock). La lógica de negocio en `src/` debe mantener una cobertura mínima de pruebas unitarias e integración del `80 %`. |
| `RNF-08` | **Portabilidad y Compatibilidad** | La aplicación web debe funcionar correctamente en las últimas 2 versiones estables de Google Chrome, Safari (iOS), Mozilla Firefox y Microsoft Edge. |

---

## 7. Casos de Uso (`CU`)

### CU-01: Autenticación y Acceso por Rol
- **Actor principal:** Cliente (`ACT-01`), Cajero/Mesero (`ACT-02`), Administrador (`ACT-03`)
- **Requisitos relacionados:** `RF-01`, `RNF-03`
- **Precondiciones:** El usuario posee una cuenta registrada y activa en el sistema.
- **Flujo principal:**
  1. El usuario ingresa correo electrónico y contraseña en la vista de inicio de sesión.
  2. El sistema valida las credenciales contra el hash almacenado y verifica que la cuenta esté activa.
  3. El sistema emite un token de sesión con el rol correspondiente y redirige a la vista principal de su rol (menú para Cliente, tablero operativo para Cajero/Mesero, panel de gestión para Administrador).
- **Flujos alternos / Excepciones:**
  - **2a.** Credenciales inválidas -> El sistema responde con mensaje genérico *"Correo o contraseña incorrectos"* (sin revelar qué campo falló) y no inicia sesión.
  - **2b.** Usuario intenta acceder a ruta de otro rol -> El sistema deniega el acceso con estado `403 Forbidden`.
- **Postcondiciones:** Sesión iniciada con permisos acotados al rol del usuario.

### CU-02: Armar y Confirmar Pedido Personalizado (Web / Móvil)
- **Actor principal:** Cliente (`ACT-01`)
- **Requisitos relacionados:** `RF-04`, `RF-05`, `RF-06`, `RF-09`, `RNF-01`, `RNF-04`
- **Precondiciones:** El cliente está autenticado y existen productos activos con insumos disponibles en inventario.
- **Flujo principal:**
  1. El cliente navega por el menú digital y selecciona una pizza o sándwich disponible.
  2. El cliente personaliza ingredientes permitidos (ej. agregar queso extra, quitar cebolla) y añade el ítem al carrito.
  3. El cliente abre el carrito, elige modalidad (`Recojo en local` o `Delivery`), completa dirección si aplica y selecciona método de pago (`Simulado` o `Contraentrega`).
  4. El cliente confirma el pedido.
  5. El sistema inicia transacción, recalcula totales en servidor, valida stock de todos los insumos de la receta + extras, descuenta el inventario y crea el pedido en estado `Confirmado` (o `Pendiente` si requiere validación previa).
  6. El sistema devuelve el código de pedido y abre la vista de seguimiento en tiempo real.
- **Flujos alternos / Excepciones:**
  - **1a.** Un insumo base está agotado -> El sistema muestra el producto como `Agotado` y deshabilita el botón de añadir.
  - **5a.** Stock insuficiente por compra concurrente de otro usuario -> El sistema revierte la transacción sin descontar insumos, informa exactamente qué producto/ingrediente se agotó y mantiene el carrito para que el cliente lo ajuste.
- **Postcondiciones:** Pedido registrado, inventario descontado atómicamente y evento emitido hacia cocina/caja.

### CU-03: Registrar Pedido en Local y Validar Pago
- **Actor principal:** Cajero / Mesero (`ACT-02`)
- **Requisitos relacionados:** `RF-05`, `RF-07`, `RF-09`, `RNF-04`
- **Precondiciones:** El usuario está autenticado con rol `Cajero/Mesero` o `Administrador`.
- **Flujo principal:**
  1. El Cajero/Mesero selecciona "Nuevo pedido en local", elige `Mostrador` o asigna una `Mesa` disponible.
  2. Agrega productos y personalizaciones solicitadas por el cliente.
  3. Registra el estado del pago (`Pagado` con efectivo/POS o `Pendiente de pago` al finalizar consumo).
  4. Confirma el pedido.
  5. El sistema valida y descuenta inventario por receta, asigna código de comanda y envía el pedido a cocina en tiempo real.
- **Flujos alternos / Excepciones:**
  - **3a.** Pedido contraentrega de cliente web marcado como entregado -> El Cajero/Mesero registra la validación de cobro antes o al momento de marcar `Entregado`.
  - **5a.** Stock insuficiente -> El sistema bloquea la confirmación e indica el insumo faltante para ofrecer alternativa al cliente.
- **Postcondiciones:** Comanda registrada y visible en cocina; pago conciliado si fue cobrado al momento.

### CU-04: Actualizar Estado del Pedido en Tiempo Real
- **Actor principal:** Cajero / Mesero (`ACT-02`) y Motor de Eventos (`ACT-04`)
- **Requisitos relacionados:** `RF-08`, `RF-14`, `RNF-01`
- **Precondiciones:** Existe al menos un pedido activo no finalizado.
- **Flujo principal:**
  1. El Cajero/Mesero visualiza el tablero operativo ordenado por prioridad/antigüedad.
  2. Selecciona un pedido y avanza su estado según el flujo permitido (ej. `Confirmado` -> `En preparación` -> `Listo` -> `Entregado`).
  3. El sistema valida la transición, registra fecha/hora y usuario en la bitácora y transmite la actualización en tiempo real al cliente y a los tableros conectados.
- **Flujos alternos / Excepciones:**
  - **2a.** Solicitud de cancelación sobre un pedido `Confirmado` o `En preparación` -> El sistema exige ingresar motivo, cambia el estado a `Cancelado` y registra el evento en bitácora (y define si los insumos vuelven a inventario o quedan como merma según estado de preparación).
  - **3a.** Intento de transición inválida (ej. de `Entregado` a `En preparación`) -> El sistema rechaza la operación (`409 Conflict`).
- **Postcondiciones:** Estado actualizado en base de datos, bitácora registrada y UI sincronizada en `<= 2 s`.

### CU-05: Control de Inventario por Receta y Alertas de Stock Mínimo
- **Actor principal:** Administrador (`ACT-03`) y Motor de Inventario (`ACT-04`)
- **Requisitos relacionados:** `RF-03`, `RF-09`, `RF-10`, `RF-14`
- **Precondiciones:** Existen insumos dados de alta con unidad de medida y umbral de stock mínimo.
- **Flujo principal:**
  1. Tras un descuento automático por venta o un ajuste manual por merma, el Motor de Inventario recalcula el saldo del insumo.
  2. El sistema detecta que `stock_actual <= stock_minimo`.
  3. El sistema activa una alerta de reposición en el panel del Administrador y marca el insumo en estado `Stock bajo`.
  4. El Administrador registra un ingreso de compra con cantidad y nota; el sistema suma el stock, registra el movimiento en kardex y desactiva la alerta si `stock_actual > stock_minimo`.
- **Flujos alternos / Excepciones:**
  - **4a.** Cantidad ingresada `<= 0` o ajuste de salida que dejaría el saldo negativo -> El sistema rechaza el movimiento con error de validación.
- **Postcondiciones:** Saldo de inventario actualizado, movimiento auditado y alertas sincronizadas.

### CU-06: Reserva de Mesas y Control de Disponibilidad
- **Actor principal:** Cliente (`ACT-01`) y Cajero/Mesero (`ACT-02`)
- **Requisitos relacionados:** `RF-11`, `RF-12`, `RNF-04`
- **Precondiciones:** Existen mesas activas registradas con capacidad definida y horarios de atención configurados.
- **Flujo principal:**
  1. El cliente selecciona fecha, hora deseada y número de comensales.
  2. El sistema consulta mesas activas cuya capacidad sea mayor o igual a los comensales y que no presenten solapamiento en la ventana horaria.
  3. El cliente confirma la reserva; el sistema asigna mesa disponible y crea la reserva en estado `Confirmada` (o `Pendiente` según configuración).
  4. Al llegar el cliente al local, el Cajero/Mesero cambia la reserva a `En curso` y al retirarse la marca como `Completada`.
- **Flujos alternos / Excepciones:**
  - **2a.** No hay mesas compatibles en ese horario -> El sistema informa falta de disponibilidad y sugiere franjas horarias cercanas disponibles.
  - **3a.** Solicitud concurrente toma la última mesa -> El sistema rechaza con error de conflicto (`409`) sin duplicar reserva.
- **Postcondiciones:** Mesa bloqueada en su franja horaria sin solapamientos y trazabilidad completa de la reserva.

### CU-07: Consulta de Reporte Diario de Ventas
- **Actor principal:** Administrador (`ACT-03`)
- **Requisitos relacionados:** `RF-13`, `RF-14`
- **Precondiciones:** Usuario autenticado como `Administrador`.
- **Flujo principal:**
  1. El Administrador accede al módulo de reportes y selecciona la fecha (por defecto, el día en curso) y opcionalmente la modalidad (`Todos`, `Local`, `Recojo`, `Delivery`).
  2. El sistema agrega ventas de pedidos no cancelados, calcula cantidad de pedidos, ticket promedio, totales por método de pago, ranking de productos y consumo total de insumos del día.
  3. El Administrador visualiza el resumen en pantalla o lo exporta en formato CSV.
- **Flujos alternos / Excepciones:**
  - **2a.** No existen pedidos en el rango seleccionado -> El sistema muestra métricas en `0` y estado vacío informativo sin errores.
- **Postcondiciones:** Reporte consistente con los pedidos e historial de inventario del período consultado.
