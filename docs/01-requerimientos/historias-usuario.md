# Historias de Usuario y Criterios de Aceptación (MVP)

**Proyecto:** Plataforma de Gestión de Pedidos, Reservas e Inventario para Pizzería y Sandwichería  
**Trazabilidad:** Enlazado con [especificacion-requerimientos.md](file:///c:/proyecto-ing-software/docs/01-requerimientos/especificacion-requerimientos.md)

---

## HU-01: Registro e Inicio de Sesión por Rol
- **Como** usuario del sistema (Cliente, Cajero/Mesero o Administrador)
- **Quiero** registrarme como cliente o iniciar sesión con mi correo y contraseña
- **Para** acceder únicamente a las funciones permitidas para mi rol de forma segura.
- **Requisitos relacionados:** `RF-01`, `RNF-03`, `CU-01`
- **Prioridad:** Alta

### Criterios de Aceptación
- **Escenario 1 (Registro e inicio exitoso como Cliente):**
  - **Dado** que un visitante ingresa un nombre válido, un correo no registrado y una contraseña de al menos 8 caracteres
  - **Cuando** envía el formulario de registro
  - **Entonces** el sistema crea la cuenta con rol `Cliente`, almacena la contraseña cifrada/hasheada y permite iniciar sesión redirigiendo al menú digital.
- **Escenario 2 (Credenciales incorrectas):**
  - **Dado** que un usuario ingresa un correo registrado y una contraseña incorrecta
  - **Cuando** intenta iniciar sesión
  - **Entonces** el sistema muestra el mensaje *"Correo o contraseña incorrectos"* y no emite token de sesión.
- **Escenario 3 (Acceso no autorizado por rol):**
  - **Dado** que un usuario autenticado con rol `Cliente`
  - **Cuando** intenta acceder a la ruta administrativa de inventario o reportes
  - **Entonces** el sistema deniega la operación (`403`) y muestra un aviso de permisos insuficientes.

---

## HU-02: Gestión de Catálogo de Productos y Precios
- **Como** Administrador
- **Quiero** crear, editar y activar o desactivar pizzas, sándwiches, bebidas y extras con su precio
- **Para** mantener actualizado el menú digital sin depender de cambios en el código.
- **Requisitos relacionados:** `RF-02`, `CU-05`
- **Prioridad:** Alta

### Criterios de Aceptación
- **Escenario 1 (Creación de producto válida):**
  - **Dado** que el Administrador está en el panel de catálogo
  - **Cuando** registra un producto con nombre único en la categoría `Pizzas`, descripción y precio mayor a `0`
  - **Entonces** el producto queda guardado como activo y visible de inmediato en el menú digital.
- **Escenario 2 (Precio inválido):**
  - **Dado** que el Administrador completa el formulario de producto
  - **Cuando** ingresa un precio menor o igual a `0`
  - **Entonces** el sistema rechaza el guardado e indica que el precio debe ser mayor a cero.
- **Escenario 3 (Desactivación de producto sin perder historial):**
  - **Dado** que existe un producto con pedidos históricos asociados
  - **Cuando** el Administrador lo marca como inactivo
  - **Entonces** deja de mostrarse en el menú para nuevos pedidos, pero los pedidos y reportes anteriores conservan su nombre y precio histórico.

---

## HU-03: Configuración de Recetas e Ingredientes Personalizables
- **Como** Administrador
- **Quiero** definir qué insumos y cantidades componen la receta de cada producto y qué extras se pueden personalizar
- **Para** que el inventario se descuente automáticamente con precisión por cada venta.
- **Requisitos relacionados:** `RF-03`, `RF-09`
- **Prioridad:** Alta

### Criterios de Aceptación
- **Escenario 1 (Asociación de receta válida):**
  - **Dado** que existen los insumos `Masa artesanal (g)` y `Queso mozzarella (g)` en inventario
  - **Cuando** el Administrador asigna `250 g` de masa y `120 g` de queso a la receta de `Pizza Margherita`
  - **Entonces** el sistema guarda la receta y la vincula al cálculo de disponibilidad del producto.
- **Escenario 2 (Cantidad de insumo inválida):**
  - **Dado** que el Administrador edita una receta
  - **Cuando** intenta guardar un ingrediente con cantidad `<= 0`
  - **Entonces** el sistema muestra un error de validación y no guarda la receta.

---

## HU-04: Consulta de Menú Móvil y Personalización de Ingredientes
- **Como** Cliente
- **Quiero** explorar el menú por categorías desde mi celular o navegador y personalizar ingredientes permitidos
- **Para** pedir exactamente lo que deseo y ver el precio actualizado antes de confirmar.
- **Requisitos relacionados:** `RF-04`, `RNF-02`, `CU-02`
- **Prioridad:** Alta

### Criterios de Aceptación
- **Escenario 1 (Personalización con precio extra):**
  - **Dado** que el cliente visualiza `Sándwich Pollo BBQ` en el catálogo (viewport móvil `393x852 px`)
  - **Cuando** agrega el extra `Tocino` (`+ S/ 4.00`) y excluye `Cebolla`
  - **Entonces** el sistema actualiza el precio unitario mostrado sumando el costo del extra y registra ambas preferencias al añadir al carrito.
- **Escenario 2 (Producto agotado por falta de insumo base):**
  - **Dado** que un insumo obligatorio de la receta de `Pizza Pepperoni` tiene stock menor al requerido por una unidad
  - **Cuando** el cliente consulta el catálogo
  - **Entonces** el producto aparece marcado como `Agotado` y no permite ser añadido al carrito.

---

## HU-05: Carrito de Pedidos y Confirmación (Recojo en Local / Delivery)
- **Como** Cliente
- **Quiero** revisar mi carrito, elegir si recojo en local o solicito delivery, seleccionar pago simulado o contraentrega y confirmar mi pedido
- **Para** completar mi compra sin llamadas telefónicas ni errores de cálculo.
- **Requisitos relacionados:** `RF-05`, `RF-06`, `RF-09`, `CU-02`
- **Prioridad:** Alta

### Criterios de Aceptación
- **Escenario 1 (Confirmación exitosa en modalidad Delivery con pago simulado):**
  - **Dado** que el cliente tiene al menos 1 producto disponible en el carrito y hay stock suficiente
  - **Cuando** selecciona modalidad `Delivery`, ingresa dirección y teléfono válidos, elige `Pago simulado` y confirma
  - **Entonces** el sistema crea el pedido con código único, descuenta los insumos de la receta, vacía el carrito y muestra la pantalla de seguimiento en tiempo real.
- **Escenario 2 (Falta de dirección en Delivery):**
  - **Dado** que el cliente selecciona modalidad `Delivery`
  - **Cuando** intenta confirmar el pedido con el campo dirección vacío
  - **Entonces** el sistema bloquea el envío, resalta el campo obligatorio y no genera el pedido ni descuenta stock.
- **Escenario 3 (Fallo por stock insuficiente concurrente):**
  - **Dado** que queda stock para 1 sola unidad de `Pizza Hawaiana` y dos clientes intentan confirmarla simultáneamente
  - **Cuando** el segundo cliente confirma después de procesarse la primera transacción
  - **Entonces** el sistema rechaza el segundo pedido indicando el ítem agotado, mantiene intacto el saldo de inventario y conserva los demás ítems en el carrito.

---

## HU-06: Registro de Pedidos en Local y Validación de Pago
- **Como** Cajero/Mesero
- **Quiero** registrar pedidos tomados en mostrador o mesa y marcar la validación del pago
- **Para** centralizar las ventas presenciales con las digitales en el mismo flujo de cocina e inventario.
- **Requisitos relacionados:** `RF-07`, `RF-09`, `CU-03`
- **Prioridad:** Alta

### Criterios de Aceptación
- **Escenario 1 (Pedido presencial en mesa):**
  - **Dado** que el Cajero/Mesero selecciona una mesa habilitada y agrega 2 productos con stock disponible
  - **Cuando** registra el pedido marcando pago `Pendiente` (o `Pagado` en efectivo/POS)
  - **Entonces** el pedido se crea en estado `Confirmado`, descuenta el inventario por receta y aparece inmediatamente en la cola de cocina.
- **Escenario 2 (Validación de cobro contraentrega):**
  - **Dado** que existe un pedido `Delivery` con pago `Contraentrega` en estado `En camino`
  - **Cuando** el Cajero/Mesero registra la recepción del pago y marca el pedido como `Entregado`
  - **Entonces** el pago queda marcado como `Pagado` con la marca de tiempo y el operador responsable.

---

## HU-07: Seguimiento y Actualización de Estados del Pedido en Tiempo Real
- **Como** Cliente y Cajero/Mesero
- **Quiero** actualizar el estado del pedido desde cocina/caja y verlo reflejado al instante en la pantalla del cliente
- **Para** eliminar incertidumbre sobre tiempos de espera y coordinar la entrega sin retrasos.
- **Requisitos relacionados:** `RF-08`, `RF-14`, `RNF-01`, `CU-04`
- **Prioridad:** Alta

### Criterios de Aceptación
- **Escenario 1 (Actualización en tiempo real):**
  - **Dado** que un cliente tiene abierta la vista de seguimiento de su pedido en estado `Confirmado`
  - **Cuando** el Cajero/Mesero cambia el estado del pedido a `En preparación` y luego a `Listo`
  - **Entonces** la vista del cliente se actualiza automáticamente en `<= 2 segundos` sin necesidad de recargar la página y registra cada cambio en la bitácora.
- **Escenario 2 (Transición de estado inválida):**
  - **Dado** que un pedido ya se encuentra en estado `Entregado`
  - **Cuando** se intenta regresarlo al estado `En preparación`
  - **Entonces** el sistema rechaza la transición e informa que un pedido finalizado no puede retroceder.
- **Escenario 3 (Cancelación con motivo obligatorio):**
  - **Dado** que un pedido se encuentra en estado `Confirmado`
  - **Cuando** el Cajero/Mesero solicita cancelarlo sin ingresar motivo
  - **Entonces** el sistema solicita ingresar una razón de cancelación antes de procesar el cambio.

---

## HU-08: Descuento Automático de Inventario y Alertas de Stock Mínimo
- **Como** Administrador
- **Quiero** que el stock de insumos se descuente automáticamente con cada pedido confirmado y recibir alertas al alcanzar el mínimo configurado
- **Para** evitar quiebres de stock inesperados y reabastecer a tiempo.
- **Requisitos relacionados:** `RF-09`, `RF-10`, `RF-14`, `RNF-04`, `CU-05`
- **Prioridad:** Alta

### Criterios de Aceptación
- **Escenario 1 (Activación de alerta al cruzar umbral mínimo):**
  - **Dado** que el insumo `Jamón inglés` tiene stock actual `600 g` y stock mínimo `500 g`
  - **Cuando** se confirma un pedido cuya receta consume `150 g` de jamón
  - **Entonces** el saldo queda en `450 g`, se registra la salida en el kardex y se muestra una alerta de `Stock bajo` en el panel del Administrador.
- **Escenario 2 (Reposición de stock y limpieza de alerta):**
  - **Dado** que el insumo `Jamón inglés` presenta una alerta activa de `Stock bajo` (`450 g` <= `500 g`)
  - **Cuando** el Administrador registra un ingreso de `1000 g` con motivo `Compra`
  - **Entonces** el saldo se actualiza a `1450 g`, se guarda el movimiento en bitácora y la alerta desaparece.

---

## HU-09: Reserva de Mesas por el Cliente
- **Como** Cliente
- **Quiero** consultar disponibilidad y reservar una mesa indicando fecha, hora y cantidad de comensales
- **Para** asegurar mi lugar en el local antes de acudir.
- **Requisitos relacionados:** `RF-11`, `RNF-04`, `CU-06`
- **Prioridad:** Media

### Criterios de Aceptación
- **Escenario 1 (Reserva confirmada con disponibilidad):**
  - **Dado** que el cliente solicita una mesa para `4` personas el día siguiente a las `20:00` y existe una mesa de capacidad `4` libre en esa franja
  - **Cuando** confirma la reserva
  - **Entonces** el sistema asigna la mesa, crea la reserva en estado `Confirmada` y bloquea esa franja para evitar solapamientos.
- **Escenario 2 (Horario sin mesas disponibles):**
  - **Dado** que todas las mesas con capacidad suficiente están ocupadas en la franja solicitada
  - **Cuando** el cliente consulta disponibilidad
  - **Entonces** el sistema informa que no hay disponibilidad para esa hora y no permite registrar la reserva.
- **Escenario 3 (Fecha u hora en el pasado):**
  - **Dado** que el cliente selecciona una fecha u hora anterior al momento actual
  - **Cuando** intenta enviar la reserva
  - **Entonces** el sistema rechaza la solicitud indicando que la fecha/hora debe ser futura.

---

## HU-10: Gestión de Reservas y Estado de Mesas en Local
- **Como** Cajero/Mesero
- **Quiero** visualizar las reservas del día y actualizar su estado (`En curso`, `Completada`, `No-show`, `Cancelada`)
- **Para** liberar o asignar mesas oportunamente según la llegada real de los comensales.
- **Requisitos relacionados:** `RF-12`, `CU-06`
- **Prioridad:** Media

### Criterios de Aceptación
- **Escenario 1 (Check-in y liberación de mesa):**
  - **Dado** que existe una reserva `Confirmada` para la `Mesa 03`
  - **Cuando** el cliente llega y el Cajero/Mesero cambia la reserva a `En curso`, y posteriormente al finalizar a `Completada`
  - **Entonces** el sistema registra ambos cambios con hora exacta y deja la mesa libre para reservas posteriores o atención presencial.
- **Escenario 2 (Cancelación por parte del cliente dentro del plazo permitido):**
  - **Dado** que un cliente tiene una reserva confirmada con más de `60 minutos` de anticipación
  - **Cuando** solicita cancelarla desde su historial
  - **Entonces** el estado pasa a `Cancelada` y la franja horaria de la mesa vuelve a estar disponible.

---

## HU-11: Reporte Diario de Ventas y Consumo de Insumos
- **Como** Administrador
- **Quiero** consultar el reporte diario de ventas filtrado por fecha y modalidad, junto con el consumo de insumos
- **Para** cuadrar caja al cierre del día y tomar decisiones de compra y menú.
- **Requisitos relacionados:** `RF-13`, `RF-14`, `CU-07`
- **Prioridad:** Media

### Criterios de Aceptación
- **Escenario 1 (Cálculo correcto excluyendo cancelados):**
  - **Dado** que en una fecha existen `10` pedidos pagados/entregados por `S/ 650.00` y `2` pedidos `Cancelados` por `S/ 90.00`
  - **Cuando** el Administrador consulta el reporte de esa fecha
  - **Entonces** el sistema muestra ventas netas de `S/ 650.00`, `10` pedidos válidos, ticket promedio de `S/ 65.00` y reporta por separado los `2` pedidos cancelados.
- **Escenario 2 (Exportación del reporte):**
  - **Dado** que el Administrador visualiza el reporte diario con registros
  - **Cuando** presiona `Exportar CSV`
  - **Entonces** el sistema descarga un archivo CSV válido con el detalle de ventas y totales del día filtrado.
