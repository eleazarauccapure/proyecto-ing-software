# Contratos de API REST y Tiempo Real

**Proyecto:** Plataforma de Gestión de Pedidos, Reservas e Inventario para Pizzería y Sandwichería  
**Prefijo base:** `/api/v1`  
**Formato:** `application/json; charset=utf-8`  
**Autenticación:** `Authorization: Bearer <access_token_jwt>`  
**Requisitos cubiertos:** `RF-01`..`RF-14`, `RNF-01`, `RNF-03`, `RNF-05`  

---

## 1. Convenciones Generales y Catálogo de Errores

### 1.1 Reglas Transversales
- **Paginación:** Parámetros opcionales `?page=1&page_size=20` (máximo `page_size=100`). Respuesta envuelta en `{ "items": [...], "total": int, "page": int, "page_size": int }`.
- **Idempotencia:** `POST /api/v1/pedidos` acepta cabecera opcional `Idempotency-Key: <uuid>` (recomendada desde el frontend) para evitar duplicar pedidos ante reintentos de red.
- **Timeouts y límites:** Tiempo máximo por request HTTP `10 s`; validación estricta con Pydantic v2 en todos los payloads.
- **Roles RBAC:** `PUBLICO`, `CLIENTE`, `CAJERO_MESERO`, `ADMIN`.

### 1.2 Estructura Uniforme de Error

```json
{
  "error": {
    "code": "STOCK_INSUFICIENTE",
    "message": "No hay stock suficiente para completar Pizza Pepperoni.",
    "details": [
      { "field": "items[0]", "reason": "Insumo 'Pepperoni' insuficiente" }
    ],
    "trace_id": "req-7f3a9c12"
  }
}
```

### 1.3 Catálogo de Códigos de Error
| HTTP | `error.code` | Cuándo ocurre |
| :--- | :--- | :--- |
| `400` | `VALIDACION_ENTRADA` | Regla de negocio o formato inválido (ej. delivery sin dirección, fecha en pasado). |
| `401` | `NO_AUTENTICADO` | Token ausente, expirado o credenciales inválidas. |
| `403` | `PERMISOS_INSUFICIENTES` | El rol autenticado no tiene permiso sobre el recurso/acción. |
| `404` | `RECURSO_NO_ENCONTRADO` | ID o código de pedido, producto, mesa o reserva inexistente. |
| `409` | `STOCK_INSUFICIENTE` | Alguno de los insumos de la receta no alcanza al confirmar el pedido. |
| `409` | `TRANSICION_ESTADO_INVALIDA` | Intento de transición no permitida por la máquina de estados. |
| `409` | `SIN_DISPONIBILIDAD` | No hay mesa compatible libre para la franja solicitada. |
| `409` | `RECURSO_DUPLICADO` | Correo ya registrado, código de mesa duplicado o conflicto de unicidad. |
| `422` | `ERROR_ESQUEMA` | Tipos o campos requeridos malformados en JSON (validación Pydantic). |
| `500` | `ERROR_INTERNO` | Fallo inesperado; se registra detalle en logs JSON sin exponer traza al cliente. |

---

## 2. Endpoints por Módulo

### 2.1 Autenticación (`/auth`) — `RF-01`
| Método y Ruta | Roles | Entrada (Resumen) | Salida (`200`/`201`) |
| :--- | :--- | :--- | :--- |
| `POST /auth/registro` | Público | `{ nombre, email, password, telefono? }` | `201`: `{ usuario: {...}, access_token, token_type }` |
| `POST /auth/login` | Público | `{ email, password }` | `200`: `{ usuario: { id, nombre, email, rol }, access_token }` |
| `GET /auth/me` | Autenticado | — | `200`: `{ id, nombre, email, rol, telefono }` |
| `POST /admin/usuarios` | `ADMIN` | `{ nombre, email, password, rol: "CAJERO_MESERO"\|"ADMIN" }` | `201`: `{ id, nombre, email, rol, activo }` |

---

### 2.2 Catálogo y Recetas (`/catalogo`, `/admin/productos`) — `RF-02`, `RF-03`, `RF-04`
| Método y Ruta | Roles | Entrada / Query | Salida |
| :--- | :--- | :--- | :--- |
| `GET /catalogo/menu` | Público | `?categoria_id=&buscar=` | `200`: categorías activas + productos con `disponible: bool` (calculado según stock real) y `extras[]`. |
| `GET /catalogo/productos/{id}` | Público | — | `200`: detalle del producto, ingredientes base visibles, extras permitidos y disponibilidad. |
| `POST /admin/categorias` | `ADMIN` | `{ nombre, orden }` | `201`: categoría creada. |
| `POST /admin/productos` | `ADMIN` | `{ categoria_id, nombre, descripcion, precio_base, imagen_url? }` | `201`: producto creado. |
| `PATCH /admin/productos/{id}` | `ADMIN` | `{ nombre?, descripcion?, precio_base?, activo? }` | `200`: producto actualizado. |
| `PUT /admin/productos/{id}/receta` | `ADMIN` | `{ items: [{ insumo_id, cantidad_requerida }], extras: [{ nombre, tipo, insumo_id, precio_adicional, cantidad_insumo }] }` | `200`: receta y extras actualizados. |

---

### 2.3 Inventario y Alertas (`/admin/insumos`) — `RF-09`, `RF-10`, `RF-14`
| Método y Ruta | Roles | Entrada / Query | Salida |
| :--- | :--- | :--- | :--- |
| `GET /admin/insumos` | `ADMIN`, `CAJERO_MESERO` (solo lectura) | `?solo_alerta=true\|false` | `200`: lista de insumos con `stock_actual`, `stock_minimo`, `en_alerta: bool`. |
| `POST /admin/insumos` | `ADMIN` | `{ nombre, unidad_medida, stock_actual, stock_minimo }` | `201`: insumo creado. |
| `POST /admin/insumos/{id}/movimientos` | `ADMIN` | `{ tipo: "ENTRADA_COMPRA"\|"AJUSTE_MERMA"\|"AJUSTE_CORRECCION", cantidad, motivo }` | `201`: `{ movimiento, insumo_actualizado }`. |
| `GET /admin/insumos/{id}/kardex` | `ADMIN` | `?desde=&hasta=&page=` | `200`: historial paginado de `movimientos_inventario`. |

---

### 2.4 Pedidos, Operación y Pagos (`/pedidos`, `/operacion/pedidos`) — `RF-05`..`RF-08`
| Método y Ruta | Roles | Entrada / Query | Salida |
| :--- | :--- | :--- | :--- |
| `POST /pedidos` | `CLIENTE` | Ver DTO `CrearPedidoRequest` abajo | `201`: pedido confirmado + código seguimiento + estado de pago. |
| `GET /pedidos/mios` | `CLIENTE` | `?estado=&page=` | `200`: historial de pedidos propios. |
| `GET /pedidos/{id}` | `CLIENTE` (dueño), `CAJERO_MESERO`, `ADMIN` | — | `200`: detalle completo, ítems, extras, pago y timeline de eventos. |
| `POST /operacion/pedidos` | `CAJERO_MESERO`, `ADMIN` | Igual a cliente + `modalidad: "LOCAL"`, `mesa_id?`, `pago_inmediato: bool`, `metodo_pago` | `201`: comanda creada y enviada a cocina. |
| `GET /operacion/pedidos` | `CAJERO_MESERO`, `ADMIN` | `?estado=&modalidad=&fecha=` | `200`: lista de pedidos ordenados por prioridad/antigüedad. |
| `PATCH /operacion/pedidos/{id}/estado` | `CAJERO_MESERO`, `ADMIN` | `{ estado, motivo_cancelacion? }` | `200`: pedido con nuevo estado (emite evento WebSocket). |
| `PATCH /operacion/pedidos/{id}/pago` | `CAJERO_MESERO`, `ADMIN` | `{ estado: "PAGADO", metodo: "CONTRAENTREGA"\|"EFECTIVO_LOCAL"\|"POS_EXTERNO" }` | `200`: pago validado con operador y timestamp. |

#### Ejemplo de DTO `CrearPedidoRequest` (`POST /api/v1/pedidos`)
```json
{
  "modalidad": "DELIVERY",
  "direccion_entrega": "Av. Los Alamos 415, Dpto 302",
  "telefono_contacto": "987654321",
  "metodo_pago": "SIMULADO",
  "resultado_pago_simulado": "APROBADO",
  "items": [
    {
      "producto_id": "2c8d1a10-6e3f-4e4e-9d8a-1234567890ab",
      "cantidad": 2,
      "extra_ids": ["9a1b2c3d-1111-2222-3333-444455556666"]
    }
  ]
}
```
*Validaciones en frontera:*
- `items` debe tener longitud `>= 1` y cada `cantidad >= 1`.
- Si `modalidad == "DELIVERY"`, `direccion_entrega` (>= 8 chars) y `telefono_contacto` (>= 7 dígitos) son obligatorios.
- `precio_unitario`, `subtotal` y `total` **nunca** se confían del cliente: el servidor los calcula siempre desde `productos` y `producto_extras`.

---

### 2.5 Mesas y Reservas (`/mesas`, `/reservas`) — `RF-11`, `RF-12`
| Método y Ruta | Roles | Entrada / Query | Salida |
| :--- | :--- | :--- | :--- |
| `GET /mesas` | `CAJERO_MESERO`, `ADMIN` | `?activas=true` | `200`: lista de mesas (`id`, `codigo`, `capacidad`, `ubicacion`). |
| `POST /admin/mesas` | `ADMIN` | `{ codigo, capacidad, ubicacion? }` | `201`: mesa registrada. |
| `GET /reservas/disponibilidad` | `CLIENTE`, `CAJERO_MESERO`, `ADMIN` | `?fecha_hora=ISO8601&comensales=4` | `200`: `{ disponible: bool, mesas_compatibles: [...], horarios_alternativos: [...] }`. |
| `POST /reservas` | `CLIENTE`, `CAJERO_MESERO` | `{ fecha_hora_inicio, comensales, notas? }` | `201`: reserva creada en estado `CONFIRMADA` con mesa asignada. |
| `GET /reservas/mias` | `CLIENTE` | — | `200`: reservas del cliente autenticado. |
| `GET /operacion/reservas` | `CAJERO_MESERO`, `ADMIN` | `?fecha=YYYY-MM-DD&estado=` | `200`: agenda de reservas del día. |
| `PATCH /reservas/{id}/cancelar` | `CLIENTE` (dueño, `>= 60 min` antes), `CAJERO_MESERO`, `ADMIN` | — | `200`: reserva marcada como `CANCELADA`. |
| `PATCH /operacion/reservas/{id}/estado` | `CAJERO_MESERO`, `ADMIN` | `{ estado: "EN_CURSO"\|"COMPLETADA"\|"NO_SHOW"\|"CANCELADA" }` | `200`: estado actualizado. |

---

### 2.6 Reportes Diarios (`/admin/reportes`) — `RF-13`
| Método y Ruta | Roles | Query | Salida |
| :--- | :--- | :--- | :--- |
| `GET /admin/reportes/diario` | `ADMIN` | `?fecha=YYYY-MM-DD&modalidad=TODOS\|LOCAL\|RECOJO\|DELIVERY` | `200`: `{ fecha, total_ventas, cantidad_pedidos, pedidos_cancelados, ticket_promedio, por_metodo_pago, top_productos, consumo_insumos }` |
| `GET /admin/reportes/diario/exportar` | `ADMIN` | `?fecha=YYYY-MM-DD&modalidad=...&formato=csv` | `200`: archivo `text/csv` descargable. |

---

## 3. Contrato de Canal en Tiempo Real (`WebSocket`)

- **Endpoint:** `WS /api/v1/ws/eventos?token=<jwt>`
- **Suscripción automática según rol del token:**
  - `CLIENTE`: recibe eventos únicamente de sus pedidos activos (`pedido.estado_actualizado`).
  - `CAJERO_MESERO` y `ADMIN`: reciben `pedido.creado`, `pedido.estado_actualizado` e `inventario.stock_bajo` (este último prioritario en `ADMIN`).
- **Payload estándar de evento:**

```json
{
  "event": "pedido.estado_actualizado",
  "timestamp": "2026-12-05T23:50:12Z",
  "data": {
    "pedido_id": "7b2a...",
    "codigo": "PED-20261205-0014",
    "estado_anterior": "CONFIRMADO",
    "estado_nuevo": "EN_PREPARACION"
  }
}
```
- **Resiliencia:** Si el WebSocket se desconecta, el frontend aplica reconexión con *backoff* exponencial (`1 s`, `2 s`, `4 s`, máximo `15 s`) y realiza una sincronización puntual `GET` al reconectar para no perder eventos.
