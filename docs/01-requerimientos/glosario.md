# Glosario del Dominio

Términos clave compartidos entre negocio, diseño, implementación y pruebas para el sistema de la pizzería y sandwichería.

| Término | Definición |
| :--- | :--- |
| **Catálogo Digital** | Conjunto de productos activos (`Pizzas`, `Sándwiches`, `Bebidas`, `Extras`) disponibles para consulta y pedido desde la aplicación web móvil/escritorio. |
| **Comanda** | Pedido confirmado que ingresa a la cola operativa de cocina para su preparación, ya sea generado por el cliente vía web o por el Cajero/Mesero en local. |
| **Consumo en Local / Mostrador** | Modalidad de pedido presencial tomada por el Cajero/Mesero, asociada a una mesa específica o entrega directa en mostrador. |
| **Contraentrega** | Modalidad de pago en la que el cliente realiza el abono en efectivo o mediante POS externo al momento de recibir o recoger el pedido, validado manualmente por el personal. |
| **Delivery** | Modalidad de pedido con envío a domicilio que requiere dirección válida y teléfono de contacto del cliente. |
| **Descuento por Receta** | Operación transaccional automática mediante la cual el sistema resta del inventario la cantidad exacta de cada insumo definida en la receta del producto y sus extras al confirmarse un pedido. |
| **Extra / Personalización** | Modificación permitida sobre un producto base (adición de ingrediente con o sin costo adicional, o exclusión de un ingrediente removible). |
| **Insumo (Materia Prima)** | Ingrediente o artículo inventariable (ej. harina, queso mozzarella, pepperoni, pan ciabatta, gaseosa) medido en una unidad estándar (`g`, `ml`, `unidad`). |
| **Kardex / Movimiento de Inventario** | Registro cronológico e inmutable de cada entrada, salida por venta o ajuste manual de un insumo, incluyendo saldo resultante y motivo. |
| **Mesa** | Unidad física de atención en el salón del local con un código identificador y capacidad máxima de comensales. |
| **Pago Simulado** | Flujo de pago digital de prueba para el MVP que emula la aprobación o rechazo de un pago en línea sin conectarse a una pasarela bancaria real. |
| **Receta** | Relación cuantitativa entre un producto vendible y los insumos necesarios para preparar una unidad de dicho producto. |
| **Recojo en Local (*Pick-up*)** | Modalidad de pedido realizado por el cliente en línea para ser retirado directamente en el mostrador de la pizzería/sandwichería. |
| **Reserva de Mesa** | Apartado anticipado de una mesa para una fecha, franja horaria y número de comensales determinados. |
| **Stock Mínimo (Umbral de Alerta)** | Cantidad límite definida por el Administrador para un insumo; al igualarse o quedar por debajo, el sistema genera una alerta de reposición. |
| **Tablero en Tiempo Real** | Vista operativa sincronizada automáticamente (vía WebSocket/SSE) donde Cajero/Mesero y cocina visualizan nuevos pedidos y cambian sus estados sin recargar la página. |
