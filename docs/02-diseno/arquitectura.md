# Arquitectura del Sistema

**Proyecto:** Plataforma de Gestión de Pedidos, Reservas e Inventario para Pizzería y Sandwichería  
**Versión:** 1.0 (MVP)  
**Fecha:** 2026-12-05  
**Entradas:** [especificacion-requerimientos.md](file:///c:/proyecto-ing-software/docs/01-requerimientos/especificacion-requerimientos.md), [historias-usuario.md](file:///c:/proyecto-ing-software/docs/01-requerimientos/historias-usuario.md)  

---

## 1. Drivers Arquitectónicos y Trazabilidad

Los principales conductores (*drivers*) derivados de `docs/01-requerimientos/` son:

1. **Consistencia transaccional estricta (`RNF-04`, `RF-09`, `RF-11`):** Cero sobreventa de insumos por receta y cero doble reserva de mesas ante solicitudes concurrentes.
2. **Sincronización en tiempo real (`RNF-01`, `RF-08`):** Propagación de nuevos pedidos y cambios de estado hacia cocina/caja y clientes en `<= 2 s`, con lecturas de menú `p95 <= 300 ms`.
3. **Experiencia *mobile-first* responsiva (`RNF-02`):** Base visual en `393x852 px` (iPhone 16) escalable a tablets de salón y pantallas de escritorio/cocina.
4. **Seguridad y control de acceso (`RNF-03`, `RF-01`):** Autenticación JWT, hashing seguro (`Argon2`/`bcrypt`) y autorización RBAC estricta en cada caso de uso.
5. **Portabilidad de persistencia (`RNF-06`):** Ejecución ágil en desarrollo (`SQLite`) y despliegue robusto en producción (`PostgreSQL`) sin cambiar lógica de negocio.

### Matriz de Trazabilidad (`RF` / `RNF` -> Módulos)

| Requisito | Módulo(s) Backend (`src/backend/`) | Módulo(s) Frontend (`src/frontend/`) |
| :--- | :--- | :--- |
| `RF-01`, `RNF-03` | `modules/auth` | `features/auth`, `shared/auth` |
| `RF-02`, `RF-03` | `modules/catalogo` | `features/admin-catalogo` |
| `RF-04`, `RF-05`, `RNF-02` | `modules/catalogo`, `modules/pedidos` | `features/menu`, `features/carrito` |
| `RF-06`, `RF-07`, `RNF-05` | `modules/pedidos`, `modules/pagos` | `features/carrito`, `features/caja-cocina` |
| `RF-08`, `RNF-01` | `modules/pedidos`, `modules/tiempo_real` | `features/seguimiento`, `features/caja-cocina` |
| `RF-09`, `RF-10`, `RNF-04` | `modules/inventario`, `modules/pedidos` | `features/admin-inventario` |
| `RF-11`, `RF-12`, `RNF-04` | `modules/reservas` | `features/reservas`, `features/caja-cocina` |
| `RF-13`, `RF-14`, `RNF-07` | `modules/reportes`, `modules/auditoria` | `features/admin-reportes` |
| `RNF-06`, `RNF-08` | `core/database`, `migrations/` | `shared/api`, `app/layouts` |

---

## 2. Estilo Arquitectónico y Límites de Dependencia

Se adopta un **Monolito Modular en Capas** para el backend (**FastAPI**) combinado con una **SPA Modular orientada a *features*** en el frontend (**React + Vite**):

- **Justificación:** El alcance MVP comparte transacciones ACID directas entre `pedidos`, `inventario` y `reservas`. Separar estos módulos en microservicios añadiría latencia de red, complejidad de sagas distribuidas y sobrecarga operativa innecesaria (ver [adr-001](file:///c:/proyecto-ing-software/docs/02-diseno/adr-001-arquitectura-monolito-modular-y-tiempo-real.md)).
- **Reglas de dependencia en Backend:**
  1. `api` (routers HTTP/WebSocket + esquemas Pydantic) -> depende de `services` (casos de uso).
  2. `services` -> depende de `domain` (reglas puras, máquinas de estado, excepciones) y `repositories` (acceso a datos SQLAlchemy).
  3. `domain` -> **cero dependencias** hacia FastAPI, SQLAlchemy o HTTP.
  4. **Comunicación entre módulos:** Un módulo invoca únicamente la interfaz de servicio pública de otro módulo (por ejemplo, `pedidos.service` invoca `inventario.service.descontar_por_receta(...)` dentro de la misma sesión/transacción DB), evitando consultas directas a tablas ajenas y prohibiendo dependencias circulares.
- **Reglas de dependencia en Frontend:**
  1. `app/` (router, providers, guards de rol) -> importa `features/*`.
  2. `features/*` -> solo importa de `shared/` (cliente HTTP, UI base, hooks WebSocket, tipos comunes); no importa internals de otras *features*.

---

## 3. Estructura Proyectada en `src/` y `tests/`

```text
src/
├── backend/
│   ├── main.py                      # Inicialización FastAPI, middlewares, routers y lifespan
│   ├── core/
│   │   ├── config.py                # Variables de entorno tipadas (Pydantic Settings)
│   │   ├── database.py              # Engine SQLAlchemy, SessionLocal y soporte SQLite/PostgreSQL
│   │   ├── security.py              # Hashing Argon2/bcrypt, emisión/validación JWT y RBAC
│   │   ├── logging.py               # Logs estructurados JSON con trace_id
│   │   └── exceptions.py            # Excepciones de dominio y handlers HTTP uniformes
│   ├── modules/
│   │   ├── auth/                    # router.py, schemas.py, service.py, repository.py, models.py
│   │   ├── catalogo/                # Categorías, productos, extras y recetas
│   │   ├── inventario/              # Insumos, kardex, alertas stock mínimo, descuento por receta
│   │   ├── pedidos/                 # Carrito/confirmación, máquina de estados, pagos simulados/local
│   │   ├── reservas/                # Mesas, cálculo de disponibilidad y estados de reserva
│   │   ├── reportes/                # Agregaciones diarias de ventas, consumo y exportador CSV
│   │   ├── auditoria/               # Bitácora inmutable de eventos operativos
│   │   └── tiempo_real/             # Gestor de conexiones WebSocket/SSE por rol y pedido
│   └── migrations/                  # Migraciones Alembic versionadas
└── frontend/
    ├── index.html
    ├── package.json
    ├── vite.config.ts
    └── src/
        ├── app/                     # Router, guards de rol y layouts mobile/desktop
        ├── shared/
        │   ├── api/                 # Cliente fetch/HTTP, interceptores JWT y tipos DTO
        │   ├── realtime/            # Hook de suscripción WebSocket con reconexión exponencial
        │   ├── components/          # Botones, tarjetas, badges de estado, modales, estados vacíos/error
        │   └── styles/              # Tokens visuales CSS (mobile-first 393px base)
        └── features/
            ├── auth/                # Login, registro y perfil
            ├── menu/                # Catálogo digital y modal/drawer de personalización
            ├── carrito/             # Carrito, modalidad recojo/delivery y confirmación
            ├── seguimiento/         # Timeline de estados en tiempo real del pedido del cliente
            ├── reservas/            # Consulta de disponibilidad y reserva de mesas
            ├── caja-cocina/         # Tablero operativo en tiempo real, comandas local y cobros
            └── admin/               # CRUD catálogo/recetas, inventario/alertas y reportes diarios

tests/
├── unit/                            # Reglas de dominio, máquina de estados, cálculos y validadores
├── integration/                     # API FastAPI + SQLite/PostgreSQL real, concurrencia de stock/mesas
└── e2e/                             # Flujos completos cliente -> cocina -> entrega y validación UI
```

---

## 4. Diagramas Técnicos (Mermaid)

### 4.1 Diagrama de Componentes y Flujo (`flowchart`)

```mermaid
flowchart TD
    Cliente["Navegador Móvil / Web (Cliente)"]
    Operador["Tablet / PC Local (Cajero / Mesero / Admin)"]

    subgraph FE["Frontend SPA (React + Vite)"]
        UI_Cli["Features Cliente (Menú, Carrito, Seguimiento, Reservas)"]
        UI_Op["Features Operación y Admin (Tablero Cocina, Inventario, Reportes)"]
        WS_Client["Cliente WebSocket / SSE"]
    end

    subgraph BE["Backend API REST & Tiempo Real (FastAPI)"]
        GW["Routers REST + Guards RBAC"]
        RT["Módulo Tiempo Real (WebSocket Hub)"]
        ModAuth["Auth"]
        ModCat["Catálogo & Recetas"]
        ModPed["Pedidos & Pagos"]
        ModInv["Inventario & Alertas"]
        ModRes["Reservas & Mesas"]
        ModRep["Reportes & Auditoría"]
    end

    DB[("SQLite (Dev) / PostgreSQL (Prod)")]

    Cliente --> UI_Cli
    Operador --> UI_Op
    UI_Cli -->|HTTPS / JSON| GW
    UI_Op -->|HTTPS / JSON| GW
    UI_Cli <-->|WSS eventos pedido| WS_Client
    UI_Op <-->|WSS tablero cocina y alertas| WS_Client
    WS_Client <--> RT

    GW --> ModAuth
    GW --> ModCat
    GW --> ModPed
    GW --> ModInv
    GW --> ModRes
    GW --> ModRep

    ModPed -->|Descuento atómico| ModInv
    ModPed -->|Publica evento| RT
    ModPed -->|Registra traza| ModRep
    ModInv -->|Alerta stock mínimo| RT
    ModCat --> DB
    ModAuth --> DB
    ModPed --> DB
    ModInv --> DB
    ModRes --> DB
    ModRep --> DB
```

### 4.2 Diagrama de Secuencia: Confirmación de Pedido y Descuento Atómico (`CU-02` / `CU-05`)

```mermaid
sequenceDiagram
    autonumber
    actor C as Cliente (React SPA)
    participant API as FastAPI /pedidos
    participant Ped as PedidosService
    participant Inv as InventarioService
    participant DB as Base de Datos (ACID)
    participant RT as TiempoRealHub
    actor Op as Cajero / Cocina

    C->>API: POST /api/v1/pedidos (items, extras, modalidad, pago, Idempotency-Key)
    API->>Ped: confirmar_pedido(usuario_id, payload)
    Ped->>DB: BEGIN TRANSACTION
    Ped->>DB: Verificar productos activos y recalcular precios/extras
    Ped->>Inv: validar_y_descontar_por_receta(items_calculados)
    Inv->>DB: SELECT insumos FOR UPDATE (bloqueo de filas)
    alt Stock insuficiente en algún insumo
        Inv-->>Ped: Error StockInsuficiente(producto, insumo)
        Ped->>DB: ROLLBACK
        Ped-->>API: 409 Conflict (STOCK_INSUFICIENTE)
        API-->>C: Error accionable manteniendo carrito
    else Stock suficiente para toda la comanda
        Inv->>DB: UPDATE insumos SET stock_actual = stock_actual - requerido
        Inv->>DB: INSERT movimientos_inventario (SALIDA_PEDIDO)
        opt stock_actual <= stock_minimo
            Inv->>RT: emitir_alerta_stock_bajo(insumo_id, saldo)
        end
        Ped->>DB: INSERT pedidos, pedido_items, pagos, bitacora_eventos
        Ped->>DB: COMMIT
        Ped->>RT: publicar_nuevo_pedido(pedido_id, estado=CONFIRMADO)
        RT-->>Op: Evento WS: nuevo pedido en cola de cocina
        Ped-->>API: 201 Created (codigo_seguimiento, total, estado)
        API-->>C: Confirmación + apertura de vista seguimiento
    end
```

### 4.3 Diagrama de Secuencia: Actualización de Estado en Tiempo Real y Reserva de Mesa (`CU-04` / `CU-06`)

```mermaid
sequenceDiagram
    autonumber
    actor Op as Cajero / Mesero
    participant API as FastAPI
    participant Ped as PedidosService
    participant Res as ReservasService
    participant DB as Base de Datos
    participant RT as TiempoRealHub
    actor C as Cliente

    rect rgb(245, 248, 255)
        Note over Op,C: Actualización de estado de pedido en tiempo real
        Op->>API: PATCH /api/v1/operacion/pedidos/{id}/estado (EN_PREPARACION)
        API->>Ped: transicionar_estado(pedido_id, nuevo_estado, operador_id)
        Ped->>DB: Validar transición en máquina de estados + INSERT bitacora_eventos
        Ped->>RT: emitir_cambio_estado(pedido_id, codigo, EN_PREPARACION)
        RT-->>C: Push WS (< 2 s): estado actualizado a EN_PREPARACION
        API-->>Op: 200 OK
    end

    rect rgb(248, 252, 245)
        Note over Op,C: Reserva de mesa con control de solapamiento
        C->>API: POST /api/v1/reservas (fecha_hora, comensales)
        API->>Res: crear_reserva(cliente_id, fecha_hora, comensales)
        Res->>DB: BEGIN TRANSACTION + bloqueo tabla mesas compatibles
        Res->>DB: Verificar reservas activas en [t, t + 90 min]
        alt Mesa disponible
            Res->>DB: INSERT reservas (estado=CONFIRMADA) + COMMIT
            API-->>C: 201 Created (mesa asignada, código reserva)
        else Sin disponibilidad en franja
            Res->>DB: ROLLBACK
            API-->>C: 409 Conflict (SIN_DISPONIBILIDAD)
        end
    end
```

### 4.4 Diagrama de Clases del Dominio (`classDiagram`)

```mermaid
classDiagram
    class Usuario {
        +UUID id
        +String nombre
        +String email
        +RolUsuario rol
        +Boolean activo
    }

    class Producto {
        +UUID id
        +String nombre
        +Decimal precioBase
        +Boolean activo
        +estaDisponible(stockActual) Boolean
    }

    class RecetaItem {
        +UUID productoId
        +UUID insumoId
        +Decimal cantidadRequerida
    }

    class ProductoExtra {
        +UUID id
        +UUID productoId
        +UUID insumoId
        +String nombre
        +TipoPersonalizacion tipo
        +Decimal precioAdicional
        +Decimal cantidadInsumo
    }

    class Insumo {
        +UUID id
        +String nombre
        +UnidadMedida unidad
        +Decimal stockActual
        +Decimal stockMinimo
        +requiereReposicion() Boolean
        +descontar(cantidad) void
        +reponer(cantidad, motivo) void
    }

    class Pedido {
        +UUID id
        +String codigo
        +ModalidadPedido modalidad
        +EstadoPedido estado
        +Decimal total
        +transicionarA(nuevoEstado, motivo) void
        +calcularTotal() Decimal
    }

    class PedidoItem {
        +UUID id
        +Integer cantidad
        +Decimal precioUnitario
        +Decimal subtotal
    }

    class Pago {
        +UUID id
        +MetodoPago metodo
        +EstadoPago estado
        +Decimal monto
        +validarCobro(operadorId) void
    }

    class Mesa {
        +UUID id
        +String codigo
        +Integer capacidad
        +Boolean activa
    }

    class Reserva {
        +UUID id
        +DateTime fechaHoraInicio
        +DateTime fechaHoraFin
        +Integer comensales
        +EstadoReserva estado
        +cancelar(ahora) void
    }

    Usuario "1" --> "0..*" Pedido : realiza
    Usuario "1" --> "0..*" Reserva : solicita
    Producto "1" *-- "1..*" RecetaItem : compone
    Producto "1" *-- "0..*" ProductoExtra : personaliza
    RecetaItem "0..*" --> "1" Insumo : consume
    ProductoExtra "0..*" --> "1" Insumo : ajusta
    Pedido "1" *-- "1..*" PedidoItem : contiene
    PedidoItem "0..*" --> "1" Producto : referencia
    Pedido "1" *-- "1" Pago : liquida
    Mesa "1" --> "0..*" Reserva : aloja
    Mesa "0..1" --> "0..*" Pedido : atiende_en_local
```

---

## 5. Máquinas de Estado Clave

### 5.1 Ciclo de Vida del Pedido (`RF-08`)
- `PENDIENTE` -> `CONFIRMADO` | `CANCELADO`
- `CONFIRMADO` -> `EN_PREPARACION` | `CANCELADO` (requiere motivo)
- `EN_PREPARACION` -> `LISTO` | `CANCELADO` (requiere motivo)
- `LISTO` -> `EN_CAMINO` (solo si `modalidad == DELIVERY`) | `ENTREGADO` (si `RECOJO` o `LOCAL`)
- `EN_CAMINO` -> `ENTREGADO`
- `ENTREGADO` y `CANCELADO` son estados terminales (no admiten retrocesos).

### 5.2 Ciclo de Vida de la Reserva (`RF-12`)
- `PENDIENTE` -> `CONFIRMADA` | `CANCELADA`
- `CONFIRMADA` -> `EN_CURSO` | `CANCELADA` | `NO_SHOW`
- `EN_CURSO` -> `COMPLETADA`
- `COMPLETADA`, `CANCELADA` y `NO_SHOW` son estados terminales.
