# Modelo de Base de Datos

**Proyecto:** Plataforma de Gestión de Pedidos, Reservas e Inventario para Pizzería y Sandwichería  
**Motores soportados:** SQLite 3 (desarrollo/pruebas) y PostgreSQL 15+ (producción)  
**ORM / Migraciones:** SQLAlchemy 2.x + Alembic  
**Requisitos cubiertos:** `RF-01`..`RF-14`, `RNF-04`, `RNF-06`  

---

## 1. Diagrama Entidad-Relación (`erDiagram`)

```mermaid
erDiagram
    USUARIOS ||--o{ PEDIDOS : realiza
    USUARIOS ||--o{ PEDIDOS : registra_operador
    USUARIOS ||--o{ MOVIMIENTOS_INVENTARIO : ejecuta
    USUARIOS ||--o{ RESERVAS : solicita
    USUARIOS ||--o{ BITACORA_EVENTOS : origina

    CATEGORIAS ||--o{ PRODUCTOS : agrupa
    PRODUCTOS ||--o{ RECETA_ITEMS : requiere
    INSUMOS ||--o{ RECETA_ITEMS : compone
    PRODUCTOS ||--o{ PRODUCTO_EXTRAS : permite
    INSUMOS ||--o{ PRODUCTO_EXTRAS : vincula

    INSUMOS ||--o{ MOVIMIENTOS_INVENTARIO : registra
    PEDIDOS ||--o{ MOVIMIENTOS_INVENTARIO : origina_salida

    MESAS ||--o{ RESERVAS : aloja
    MESAS ||--o{ PEDIDOS : atiende

    PEDIDOS ||--|{ PEDIDO_ITEMS : contiene
    PRODUCTOS ||--o{ PEDIDO_ITEMS : instancia
    PEDIDO_ITEMS ||--o{ PEDIDO_ITEM_EXTRAS : personaliza
    PRODUCTO_EXTRAS ||--o{ PEDIDO_ITEM_EXTRAS : aplica
    PEDIDOS ||--|| PAGOS : liquida
    PEDIDOS ||--o{ BITACORA_EVENTOS : audita

    USUARIOS {
        uuid id PK
        varchar nombre
        varchar email UK
        varchar password_hash
        varchar rol
        varchar telefono
        boolean activo
        datetime creado_en
    }

    CATEGORIAS {
        uuid id PK
        varchar nombre UK
        integer orden
        boolean activa
    }

    PRODUCTOS {
        uuid id PK
        uuid categoria_id FK
        varchar nombre
        text descripcion
        numeric precio_base
        varchar imagen_url
        boolean activo
        datetime actualizado_en
    }

    INSUMOS {
        uuid id PK
        varchar nombre UK
        varchar unidad_medida
        numeric stock_actual
        numeric stock_minimo
        integer version
        boolean activo
        datetime actualizado_en
    }

    RECETA_ITEMS {
        uuid id PK
        uuid producto_id FK
        uuid insumo_id FK
        numeric cantidad_requerida
    }

    PRODUCTO_EXTRAS {
        uuid id PK
        uuid producto_id FK
        uuid insumo_id FK
        varchar nombre
        varchar tipo
        numeric precio_adicional
        numeric cantidad_insumo
        boolean activo
    }

    MESAS {
        uuid id PK
        varchar codigo UK
        integer capacidad
        varchar ubicacion
        boolean activa
    }

    RESERVAS {
        uuid id PK
        varchar codigo UK
        uuid cliente_id FK
        uuid mesa_id FK
        datetime fecha_hora_inicio
        datetime fecha_hora_fin
        integer comensales
        varchar estado
        text notas
        datetime creado_en
    }

    PEDIDOS {
        uuid id PK
        varchar codigo UK
        uuid cliente_id FK
        uuid operador_id FK
        uuid mesa_id FK
        varchar modalidad
        varchar estado
        varchar direccion_entrega
        varchar telefono_contacto
        numeric subtotal
        numeric total
        varchar idempotency_key UK
        text motivo_cancelacion
        datetime creado_en
        datetime actualizado_en
    }

    PEDIDO_ITEMS {
        uuid id PK
        uuid pedido_id FK
        uuid producto_id FK
        varchar nombre_snapshot
        integer cantidad
        numeric precio_unitario
        numeric subtotal_item
    }

    PEDIDO_ITEM_EXTRAS {
        uuid id PK
        uuid pedido_item_id FK
        uuid producto_extra_id FK
        varchar nombre_snapshot
        varchar tipo
        numeric precio_adicional
    }

    PAGOS {
        uuid id PK
        uuid pedido_id FK
        varchar metodo
        varchar estado
        numeric monto
        varchar referencia_simulada
        uuid validado_por FK
        datetime pagado_en
    }

    MOVIMIENTOS_INVENTARIO {
        uuid id PK
        uuid insumo_id FK
        uuid pedido_id FK
        uuid usuario_id FK
        varchar tipo
        numeric cantidad
        numeric saldo_resultante
        varchar motivo
        datetime creado_en
    }

    BITACORA_EVENTOS {
        uuid id PK
        varchar entidad
        uuid entidad_id
        uuid pedido_id FK
        uuid usuario_id FK
        varchar estado_anterior
        varchar estado_nuevo
        text detalle
        datetime creado_en
    }
```

---

## 2. Especificación Detallada de Tablas y Restricciones

### 2.1 `usuarios` (`RF-01`)
| Columna | Tipo (SQLite / PostgreSQL) | Restricciones | Descripción |
| :--- | :--- | :--- | :--- |
| `id` | `UUID` / `CHAR(36)` | `PK`, `NOT NULL` | Identificador único. |
| `nombre` | `VARCHAR(120)` | `NOT NULL` | Nombre completo. |
| `email` | `VARCHAR(180)` | `NOT NULL`, `UNIQUE` | Correo normalizado en minúsculas. |
| `password_hash` | `VARCHAR(255)` | `NOT NULL` | Hash Argon2/bcrypt. |
| `rol` | `VARCHAR(20)` | `NOT NULL`, `CHECK (rol IN ('CLIENTE','CAJERO_MESERO','ADMIN'))` | Rol RBAC. |
| `telefono` | `VARCHAR(20)` | `NULL` | Teléfono de contacto. |
| `activo` | `BOOLEAN` | `NOT NULL DEFAULT TRUE` | Estado de cuenta. |
| `creado_en` | `TIMESTAMP` | `NOT NULL` | Fecha UTC de alta. |

### 2.2 `categorias`, `productos`, `receta_items`, `producto_extras` (`RF-02`, `RF-03`)
- **`categorias`:** `id (PK)`, `nombre (VARCHAR(80), UNIQUE, NOT NULL)`, `orden (INT >= 0)`, `activa (BOOLEAN DEFAULT TRUE)`.
- **`productos`:** `id (PK)`, `categoria_id (FK -> categorias.id, NOT NULL)`, `nombre (VARCHAR(120), NOT NULL)`, `descripcion (TEXT)`, `precio_base (NUMERIC(10,2), CHECK > 0)`, `imagen_url (VARCHAR(500))`, `activo (BOOLEAN DEFAULT TRUE)`, `actualizado_en (TIMESTAMP)`.
  - Restricción única compuesta: `UNIQUE (categoria_id, nombre)`.
- **`receta_items`:** `id (PK)`, `producto_id (FK -> productos.id, NOT NULL)`, `insumo_id (FK -> insumos.id, NOT NULL)`, `cantidad_requerida (NUMERIC(10,3), CHECK > 0)`.
  - Restricción única compuesta: `UNIQUE (producto_id, insumo_id)`.
- **`producto_extras`:** `id (PK)`, `producto_id (FK -> productos.id, NOT NULL)`, `insumo_id (FK -> insumos.id, NULLABLE solo si es exclusión sin impacto, recomendado NOT NULL)`, `nombre (VARCHAR(80), NOT NULL)`, `tipo (CHECK IN ('AGREGAR','QUITAR'))`, `precio_adicional (NUMERIC(10,2), CHECK >= 0)`, `cantidad_insumo (NUMERIC(10,3), CHECK >= 0)`, `activo (BOOLEAN DEFAULT TRUE)`.

### 2.3 `insumos` y `movimientos_inventario` (`RF-09`, `RF-10`, `RF-14`)
- **`insumos`:**
  - `id (PK)`, `nombre (VARCHAR(120), UNIQUE, NOT NULL)`, `unidad_medida (CHECK IN ('g','ml','unidad'))`.
  - `stock_actual (NUMERIC(12,3), NOT NULL, CHECK (stock_actual >= 0))`.
  - `stock_minimo (NUMERIC(12,3), NOT NULL, CHECK (stock_minimo >= 0))`.
  - `version (INTEGER, NOT NULL DEFAULT 1)` -> soporte para bloqueo optimista adicional en SQLite.
  - `activo (BOOLEAN DEFAULT TRUE)`, `actualizado_en (TIMESTAMP)`.
- **`movimientos_inventario`** *(tabla de solo inserción — kardex)*:
  - `id (PK)`, `insumo_id (FK -> insumos.id, NOT NULL)`, `pedido_id (FK -> pedidos.id, NULL)`, `usuario_id (FK -> usuarios.id, NULL)`.
  - `tipo (CHECK IN ('ENTRADA_COMPRA','SALIDA_PEDIDO','AJUSTE_MERMA','AJUSTE_CORRECCION','REINTEGRO_CANCELACION'))`.
  - `cantidad (NUMERIC(12,3), NOT NULL, CHECK (cantidad > 0))`.
  - `saldo_resultante (NUMERIC(12,3), NOT NULL, CHECK (saldo_resultante >= 0))`.
  - `motivo (VARCHAR(200), NOT NULL)`, `creado_en (TIMESTAMP, NOT NULL)`.

### 2.4 `mesas` y `reservas` (`RF-11`, `RF-12`)
- **`mesas`:** `id (PK)`, `codigo (VARCHAR(20), UNIQUE, NOT NULL)`, `capacidad (INTEGER, NOT NULL, CHECK (capacidad > 0))`, `ubicacion (VARCHAR(60))`, `activa (BOOLEAN DEFAULT TRUE)`.
- **`reservas`:**
  - `id (PK)`, `codigo (VARCHAR(24), UNIQUE, NOT NULL)`, `cliente_id (FK -> usuarios.id, NOT NULL)`, `mesa_id (FK -> mesas.id, NOT NULL)`.
  - `fecha_hora_inicio (TIMESTAMP, NOT NULL)`, `fecha_hora_fin (TIMESTAMP, NOT NULL, CHECK (fecha_hora_fin > fecha_hora_inicio))`.
  - `comensales (INTEGER, NOT NULL, CHECK (comensales > 0))`.
  - `estado (CHECK IN ('PENDIENTE','CONFIRMADA','EN_CURSO','COMPLETADA','CANCELADA','NO_SHOW'))`.
  - `notas (TEXT)`, `creado_en (TIMESTAMP, NOT NULL)`.

### 2.5 `pedidos`, `pedido_items`, `pedido_item_extras`, `pagos` y `bitacora_eventos` (`RF-05`..`RF-08`, `RF-13`, `RF-14`)
- **`pedidos`:**
  - `id (PK)`, `codigo (VARCHAR(24), UNIQUE, NOT NULL)`, `cliente_id (FK -> usuarios.id, NULL para mostrador sin cuenta)`, `operador_id (FK -> usuarios.id, NULL)`, `mesa_id (FK -> mesas.id, NULL)`.
  - `modalidad (CHECK IN ('RECOJO','DELIVERY','LOCAL'))`.
  - `estado (CHECK IN ('PENDIENTE','CONFIRMADO','EN_PREPARACION','LISTO','EN_CAMINO','ENTREGADO','CANCELADO'))`.
  - `direccion_entrega (VARCHAR(255), NULL)`, `telefono_contacto (VARCHAR(20), NULL)`.
  - `subtotal (NUMERIC(10,2), CHECK >= 0)`, `total (NUMERIC(10,2), CHECK >= 0)`.
  - `idempotency_key (VARCHAR(64), UNIQUE, NULL)`, `motivo_cancelacion (TEXT, NULL)`, `creado_en (TIMESTAMP)`, `actualizado_en (TIMESTAMP)`.
- **`pedido_items`:** `id (PK)`, `pedido_id (FK, NOT NULL)`, `producto_id (FK, NOT NULL)`, `nombre_snapshot (VARCHAR(120), NOT NULL)`, `cantidad (INTEGER, CHECK > 0)`, `precio_unitario (NUMERIC(10,2), CHECK >= 0)`, `subtotal_item (NUMERIC(10,2), CHECK >= 0)`.
  - *Nota:* `nombre_snapshot` y `precio_unitario` garantizan que cambios futuros en el catálogo no alteren el historial ni los reportes (`HU-02` Escenario 3).
- **`pedido_item_extras`:** `id (PK)`, `pedido_item_id (FK, NOT NULL)`, `producto_extra_id (FK, NOT NULL)`, `nombre_snapshot (VARCHAR(80))`, `tipo (CHECK IN ('AGREGAR','QUITAR'))`, `precio_adicional (NUMERIC(10,2), CHECK >= 0)`.
- **`pagos`:** `id (PK)`, `pedido_id (FK, UNIQUE, NOT NULL)`, `metodo (CHECK IN ('SIMULADO','CONTRAENTREGA','EFECTIVO_LOCAL','POS_EXTERNO'))`, `estado (CHECK IN ('PENDIENTE','PAGADO','FALLIDO','REEMBOLSADO_SIMULADO'))`, `monto (NUMERIC(10,2), CHECK >= 0)`, `referencia_simulada (VARCHAR(80))`, `validado_por (FK -> usuarios.id, NULL)`, `pagado_en (TIMESTAMP, NULL)`.
- **`bitacora_eventos`:** `id (PK)`, `entidad (VARCHAR(30), NOT NULL)`, `entidad_id (UUID, NOT NULL)`, `pedido_id (FK -> pedidos.id, NULL)`, `usuario_id (FK -> usuarios.id, NULL)`, `estado_anterior (VARCHAR(30))`, `estado_nuevo (VARCHAR(30), NOT NULL)`, `detalle (TEXT)`, `creado_en (TIMESTAMP, NOT NULL)`.

---

## 3. Índices de Consulta Frecuente

| Tabla | Índice | Propósito |
| :--- | :--- | :--- |
| `productos` | `idx_productos_cat_activo (categoria_id, activo)` | Lectura rápida del catálogo público (`RNF-01`). |
| `pedidos` | `idx_pedidos_estado_creado (estado, creado_en)` | Tablero en tiempo real de cocina/caja ordenado por antigüedad. |
| `pedidos` | `idx_pedidos_cliente_creado (cliente_id, creado_en DESC)` | Historial y seguimiento de pedidos del cliente. |
| `pedidos` | `idx_pedidos_fecha_mod (creado_en, modalidad, estado)` | Agregaciones del reporte diario (`RF-13`). |
| `reservas` | `idx_reservas_mesa_rango (mesa_id, fecha_hora_inicio, fecha_hora_fin, estado)` | Verificación rápida de solapamiento de reservas (`RF-11`). |
| `movimientos_inventario` | `idx_mov_insumo_fecha (insumo_id, creado_en DESC)` | Consulta de kardex y consumo diario de insumos. |
| `insumos` | `idx_insumos_alerta (activo, stock_actual, stock_minimo)` | Listado de insumos con stock bajo. |

---

## 4. Estrategia de Concurrencia, Borrado y Migraciones

1. **Concurrencia en Stock (`RNF-04`):**
   - En **PostgreSQL:** `SELECT ... FROM insumos WHERE id IN (...) ORDER BY id FOR UPDATE` (orden determinístico por `id` para prevenir *deadlocks*).
   - En **SQLite:** transacción `BEGIN IMMEDIATE` + verificación en la sentencia `UPDATE insumos SET stock_actual = stock_actual - :req, version = version + 1 WHERE id = :id AND stock_actual >= :req` validando `rowcount == 1`.
2. **Concurrencia en Reservas:** Bloqueo de mesa candidata dentro de transacción `BEGIN IMMEDIATE` / `FOR UPDATE` validando ausencia de reservas en estado `('PENDIENTE','CONFIRMADA','EN_CURSO')` con `inicio < nueva_fin AND fin > nueva_inicio`.
3. **Política de Borrado:** **Borrado lógico** (`activo = FALSE`) en `usuarios`, `categorias`, `productos`, `insumos` y `mesas`. **Inmutabilidad total** (sin `DELETE` ni `UPDATE`) en `movimientos_inventario` y `bitacora_eventos`.
4. **Migraciones:** Versionadas con **Alembic** (`src/backend/migrations/`), asegurando tipos estándar SQLAlchemy (`Numeric`, `DateTime(timezone=True)`, `Uuid`) compatibles con SQLite y PostgreSQL.
