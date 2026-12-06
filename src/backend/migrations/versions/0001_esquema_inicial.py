"""Esquema inicial completo del sistema (14 tablas e índices).

Revision ID: 0001_esquema_inicial
Revises:
Create Date: 2026-12-05
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0001_esquema_inicial"
down_revision: str | Sequence[str] | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "usuarios",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("nombre", sa.String(length=120), nullable=False),
        sa.Column("email", sa.String(length=180), nullable=False),
        sa.Column("password_hash", sa.String(length=255), nullable=False),
        sa.Column("rol", sa.String(length=20), nullable=False),
        sa.Column("telefono", sa.String(length=20), nullable=True),
        sa.Column("activo", sa.Boolean(), nullable=False),
        sa.Column("creado_en", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("rol IN ('CLIENTE','CAJERO_MESERO','ADMIN')", name="ck_usuarios_rol_valido"),
        sa.PrimaryKeyConstraint("id", name="pk_usuarios"),
        sa.UniqueConstraint("email", name="uq_usuarios_email"),
    )

    op.create_table(
        "categorias",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("nombre", sa.String(length=80), nullable=False),
        sa.Column("orden", sa.Integer(), nullable=False),
        sa.Column("activa", sa.Boolean(), nullable=False),
        sa.CheckConstraint("orden >= 0", name="ck_categorias_orden_no_negativo"),
        sa.PrimaryKeyConstraint("id", name="pk_categorias"),
        sa.UniqueConstraint("nombre", name="uq_categorias_nombre"),
    )

    op.create_table(
        "insumos",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("nombre", sa.String(length=120), nullable=False),
        sa.Column("unidad_medida", sa.String(length=16), nullable=False),
        sa.Column("stock_actual", sa.Numeric(precision=12, scale=3), nullable=False),
        sa.Column("stock_minimo", sa.Numeric(precision=12, scale=3), nullable=False),
        sa.Column("version", sa.Integer(), nullable=False),
        sa.Column("activo", sa.Boolean(), nullable=False),
        sa.Column("actualizado_en", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("unidad_medida IN ('g','ml','unidad')", name="ck_insumos_unidad_medida_valida"),
        sa.CheckConstraint("stock_actual >= 0", name="ck_insumos_stock_actual_no_negativo"),
        sa.CheckConstraint("stock_minimo >= 0", name="ck_insumos_stock_minimo_no_negativo"),
        sa.PrimaryKeyConstraint("id", name="pk_insumos"),
        sa.UniqueConstraint("nombre", name="uq_insumos_nombre"),
    )
    op.create_index("idx_insumos_alerta", "insumos", ["activo", "stock_actual", "stock_minimo"])

    op.create_table(
        "mesas",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("codigo", sa.String(length=20), nullable=False),
        sa.Column("capacidad", sa.Integer(), nullable=False),
        sa.Column("ubicacion", sa.String(length=60), nullable=True),
        sa.Column("activa", sa.Boolean(), nullable=False),
        sa.CheckConstraint("capacidad > 0", name="ck_mesas_capacidad_mesa_positiva"),
        sa.PrimaryKeyConstraint("id", name="pk_mesas"),
        sa.UniqueConstraint("codigo", name="uq_mesas_codigo"),
    )

    op.create_table(
        "productos",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("categoria_id", sa.String(length=36), nullable=False),
        sa.Column("nombre", sa.String(length=120), nullable=False),
        sa.Column("descripcion", sa.Text(), nullable=True),
        sa.Column("precio_base", sa.Numeric(precision=10, scale=2), nullable=False),
        sa.Column("imagen_url", sa.String(length=500), nullable=True),
        sa.Column("activo", sa.Boolean(), nullable=False),
        sa.Column("actualizado_en", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("precio_base > 0", name="ck_productos_precio_base_positivo"),
        sa.ForeignKeyConstraint(["categoria_id"], ["categorias.id"], name="fk_productos_categoria_id_categorias"),
        sa.PrimaryKeyConstraint("id", name="pk_productos"),
        sa.UniqueConstraint("categoria_id", "nombre", name="uq_producto_categoria_nombre"),
    )
    op.create_index("idx_productos_cat_activo", "productos", ["categoria_id", "activo"])

    op.create_table(
        "receta_items",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("producto_id", sa.String(length=36), nullable=False),
        sa.Column("insumo_id", sa.String(length=36), nullable=False),
        sa.Column("cantidad_requerida", sa.Numeric(precision=10, scale=3), nullable=False),
        sa.CheckConstraint("cantidad_requerida > 0", name="ck_receta_items_cantidad_receta_positiva"),
        sa.ForeignKeyConstraint(["insumo_id"], ["insumos.id"], name="fk_receta_items_insumo_id_insumos"),
        sa.ForeignKeyConstraint(["producto_id"], ["productos.id"], name="fk_receta_items_producto_id_productos"),
        sa.PrimaryKeyConstraint("id", name="pk_receta_items"),
        sa.UniqueConstraint("producto_id", "insumo_id", name="uq_receta_producto_insumo"),
    )

    op.create_table(
        "producto_extras",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("producto_id", sa.String(length=36), nullable=False),
        sa.Column("insumo_id", sa.String(length=36), nullable=True),
        sa.Column("nombre", sa.String(length=80), nullable=False),
        sa.Column("tipo", sa.String(length=20), nullable=False),
        sa.Column("precio_adicional", sa.Numeric(precision=10, scale=2), nullable=False),
        sa.Column("cantidad_insumo", sa.Numeric(precision=10, scale=3), nullable=False),
        sa.Column("activo", sa.Boolean(), nullable=False),
        sa.CheckConstraint("tipo IN ('AGREGAR','QUITAR')", name="ck_producto_extras_tipo_extra_valido"),
        sa.CheckConstraint("precio_adicional >= 0", name="ck_producto_extras_precio_extra_no_negativo"),
        sa.CheckConstraint("cantidad_insumo >= 0", name="ck_producto_extras_cantidad_insumo_extra_no_negativa"),
        sa.ForeignKeyConstraint(["insumo_id"], ["insumos.id"], name="fk_producto_extras_insumo_id_insumos"),
        sa.ForeignKeyConstraint(["producto_id"], ["productos.id"], name="fk_producto_extras_producto_id_productos"),
        sa.PrimaryKeyConstraint("id", name="pk_producto_extras"),
    )

    op.create_table(
        "reservas",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("codigo", sa.String(length=24), nullable=False),
        sa.Column("cliente_id", sa.String(length=36), nullable=False),
        sa.Column("mesa_id", sa.String(length=36), nullable=False),
        sa.Column("fecha_hora_inicio", sa.DateTime(timezone=True), nullable=False),
        sa.Column("fecha_hora_fin", sa.DateTime(timezone=True), nullable=False),
        sa.Column("comensales", sa.Integer(), nullable=False),
        sa.Column("estado", sa.String(length=20), nullable=False),
        sa.Column("notas", sa.Text(), nullable=True),
        sa.Column("creado_en", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("fecha_hora_fin > fecha_hora_inicio", name="ck_reservas_rango_horario_valido"),
        sa.CheckConstraint("comensales > 0", name="ck_reservas_comensales_positivos"),
        sa.CheckConstraint(
            "estado IN ('PENDIENTE','CONFIRMADA','EN_CURSO','COMPLETADA','CANCELADA','NO_SHOW')",
            name="ck_reservas_estado_reserva_valido",
        ),
        sa.ForeignKeyConstraint(["cliente_id"], ["usuarios.id"], name="fk_reservas_cliente_id_usuarios"),
        sa.ForeignKeyConstraint(["mesa_id"], ["mesas.id"], name="fk_reservas_mesa_id_mesas"),
        sa.PrimaryKeyConstraint("id", name="pk_reservas"),
        sa.UniqueConstraint("codigo", name="uq_reservas_codigo"),
    )
    op.create_index(
        "idx_reservas_mesa_rango",
        "reservas",
        ["mesa_id", "fecha_hora_inicio", "fecha_hora_fin", "estado"],
    )

    op.create_table(
        "pedidos",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("codigo", sa.String(length=24), nullable=False),
        sa.Column("cliente_id", sa.String(length=36), nullable=True),
        sa.Column("operador_id", sa.String(length=36), nullable=True),
        sa.Column("mesa_id", sa.String(length=36), nullable=True),
        sa.Column("modalidad", sa.String(length=20), nullable=False),
        sa.Column("estado", sa.String(length=20), nullable=False),
        sa.Column("direccion_entrega", sa.String(length=255), nullable=True),
        sa.Column("telefono_contacto", sa.String(length=20), nullable=True),
        sa.Column("subtotal", sa.Numeric(precision=10, scale=2), nullable=False),
        sa.Column("total", sa.Numeric(precision=10, scale=2), nullable=False),
        sa.Column("idempotency_key", sa.String(length=64), nullable=True),
        sa.Column("motivo_cancelacion", sa.Text(), nullable=True),
        sa.Column("creado_en", sa.DateTime(timezone=True), nullable=False),
        sa.Column("actualizado_en", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("modalidad IN ('RECOJO','DELIVERY','LOCAL')", name="ck_pedidos_modalidad_pedido_valida"),
        sa.CheckConstraint(
            "estado IN ('PENDIENTE','CONFIRMADO','EN_PREPARACION','LISTO','EN_CAMINO','ENTREGADO','CANCELADO')",
            name="ck_pedidos_estado_pedido_valido",
        ),
        sa.CheckConstraint("subtotal >= 0", name="ck_pedidos_subtotal_no_negativo"),
        sa.CheckConstraint("total >= 0", name="ck_pedidos_total_no_negativo"),
        sa.ForeignKeyConstraint(["cliente_id"], ["usuarios.id"], name="fk_pedidos_cliente_id_usuarios"),
        sa.ForeignKeyConstraint(["mesa_id"], ["mesas.id"], name="fk_pedidos_mesa_id_mesas"),
        sa.ForeignKeyConstraint(["operador_id"], ["usuarios.id"], name="fk_pedidos_operador_id_usuarios"),
        sa.PrimaryKeyConstraint("id", name="pk_pedidos"),
        sa.UniqueConstraint("codigo", name="uq_pedidos_codigo"),
        sa.UniqueConstraint("idempotency_key", name="uq_pedidos_idempotency_key"),
    )
    op.create_index("idx_pedidos_estado_creado", "pedidos", ["estado", "creado_en"])
    op.create_index("idx_pedidos_cliente_creado", "pedidos", ["cliente_id", "creado_en"])
    op.create_index("idx_pedidos_fecha_mod", "pedidos", ["creado_en", "modalidad", "estado"])

    op.create_table(
        "pedido_items",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("pedido_id", sa.String(length=36), nullable=False),
        sa.Column("producto_id", sa.String(length=36), nullable=False),
        sa.Column("nombre_snapshot", sa.String(length=120), nullable=False),
        sa.Column("cantidad", sa.Integer(), nullable=False),
        sa.Column("precio_unitario", sa.Numeric(precision=10, scale=2), nullable=False),
        sa.Column("subtotal_item", sa.Numeric(precision=10, scale=2), nullable=False),
        sa.CheckConstraint("cantidad > 0", name="ck_pedido_items_cantidad_item_positiva"),
        sa.CheckConstraint("precio_unitario >= 0", name="ck_pedido_items_precio_item_no_negativo"),
        sa.CheckConstraint("subtotal_item >= 0", name="ck_pedido_items_subtotal_item_no_negativo"),
        sa.ForeignKeyConstraint(["pedido_id"], ["pedidos.id"], name="fk_pedido_items_pedido_id_pedidos"),
        sa.ForeignKeyConstraint(["producto_id"], ["productos.id"], name="fk_pedido_items_producto_id_productos"),
        sa.PrimaryKeyConstraint("id", name="pk_pedido_items"),
    )

    op.create_table(
        "pedido_item_extras",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("pedido_item_id", sa.String(length=36), nullable=False),
        sa.Column("producto_extra_id", sa.String(length=36), nullable=False),
        sa.Column("nombre_snapshot", sa.String(length=80), nullable=False),
        sa.Column("tipo", sa.String(length=20), nullable=False),
        sa.Column("precio_adicional", sa.Numeric(precision=10, scale=2), nullable=False),
        sa.CheckConstraint("tipo IN ('AGREGAR','QUITAR')", name="ck_pedido_item_extras_tipo_item_extra_valido"),
        sa.CheckConstraint("precio_adicional >= 0", name="ck_pedido_item_extras_precio_item_extra_no_negativo"),
        sa.ForeignKeyConstraint(["pedido_item_id"], ["pedido_items.id"], name="fk_pedido_item_extras_pedido_item_id_pedido_items"),
        sa.ForeignKeyConstraint(["producto_extra_id"], ["producto_extras.id"], name="fk_pedido_item_extras_producto_extra_id_producto_extras"),
        sa.PrimaryKeyConstraint("id", name="pk_pedido_item_extras"),
    )

    op.create_table(
        "pagos",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("pedido_id", sa.String(length=36), nullable=False),
        sa.Column("metodo", sa.String(length=25), nullable=False),
        sa.Column("estado", sa.String(length=25), nullable=False),
        sa.Column("monto", sa.Numeric(precision=10, scale=2), nullable=False),
        sa.Column("referencia_simulada", sa.String(length=80), nullable=True),
        sa.Column("validado_por", sa.String(length=36), nullable=True),
        sa.Column("pagado_en", sa.DateTime(timezone=True), nullable=True),
        sa.CheckConstraint(
            "metodo IN ('SIMULADO','CONTRAENTREGA','EFECTIVO_LOCAL','POS_EXTERNO')",
            name="ck_pagos_metodo_pago_valido",
        ),
        sa.CheckConstraint(
            "estado IN ('PENDIENTE','PAGADO','FALLIDO','REEMBOLSADO_SIMULADO')",
            name="ck_pagos_estado_pago_valido",
        ),
        sa.CheckConstraint("monto >= 0", name="ck_pagos_monto_pago_no_negativo"),
        sa.ForeignKeyConstraint(["pedido_id"], ["pedidos.id"], name="fk_pagos_pedido_id_pedidos"),
        sa.ForeignKeyConstraint(["validado_por"], ["usuarios.id"], name="fk_pagos_validado_por_usuarios"),
        sa.PrimaryKeyConstraint("id", name="pk_pagos"),
        sa.UniqueConstraint("pedido_id", name="uq_pagos_pedido_id"),
    )

    op.create_table(
        "movimientos_inventario",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("insumo_id", sa.String(length=36), nullable=False),
        sa.Column("pedido_id", sa.String(length=36), nullable=True),
        sa.Column("usuario_id", sa.String(length=36), nullable=True),
        sa.Column("tipo", sa.String(length=30), nullable=False),
        sa.Column("cantidad", sa.Numeric(precision=12, scale=3), nullable=False),
        sa.Column("saldo_resultante", sa.Numeric(precision=12, scale=3), nullable=False),
        sa.Column("motivo", sa.String(length=200), nullable=False),
        sa.Column("creado_en", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint(
            "tipo IN ('ENTRADA_COMPRA','SALIDA_PEDIDO','AJUSTE_MERMA','AJUSTE_CORRECCION','REINTEGRO_CANCELACION')",
            name="ck_movimientos_inventario_tipo_movimiento_valido",
        ),
        sa.CheckConstraint("cantidad > 0", name="ck_movimientos_inventario_cantidad_movimiento_positiva"),
        sa.CheckConstraint("saldo_resultante >= 0", name="ck_movimientos_inventario_saldo_resultante_no_negativo"),
        sa.ForeignKeyConstraint(["insumo_id"], ["insumos.id"], name="fk_movimientos_inventario_insumo_id_insumos"),
        sa.ForeignKeyConstraint(["pedido_id"], ["pedidos.id"], name="fk_movimientos_inventario_pedido_id_pedidos"),
        sa.ForeignKeyConstraint(["usuario_id"], ["usuarios.id"], name="fk_movimientos_inventario_usuario_id_usuarios"),
        sa.PrimaryKeyConstraint("id", name="pk_movimientos_inventario"),
    )
    op.create_index("idx_mov_insumo_fecha", "movimientos_inventario", ["insumo_id", "creado_en"])

    op.create_table(
        "bitacora_eventos",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("entidad", sa.String(length=30), nullable=False),
        sa.Column("entidad_id", sa.String(length=36), nullable=False),
        sa.Column("pedido_id", sa.String(length=36), nullable=True),
        sa.Column("usuario_id", sa.String(length=36), nullable=True),
        sa.Column("estado_anterior", sa.String(length=30), nullable=True),
        sa.Column("estado_nuevo", sa.String(length=30), nullable=False),
        sa.Column("detalle", sa.Text(), nullable=True),
        sa.Column("creado_en", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["pedido_id"], ["pedidos.id"], name="fk_bitacora_eventos_pedido_id_pedidos"),
        sa.ForeignKeyConstraint(["usuario_id"], ["usuarios.id"], name="fk_bitacora_eventos_usuario_id_usuarios"),
        sa.PrimaryKeyConstraint("id", name="pk_bitacora_eventos"),
    )
    op.create_index("idx_bitacora_entidad", "bitacora_eventos", ["entidad", "entidad_id", "creado_en"])


def downgrade() -> None:
    op.drop_index("idx_bitacora_entidad", table_name="bitacora_eventos")
    op.drop_table("bitacora_eventos")
    op.drop_index("idx_mov_insumo_fecha", table_name="movimientos_inventario")
    op.drop_table("movimientos_inventario")
    op.drop_table("pagos")
    op.drop_table("pedido_item_extras")
    op.drop_table("pedido_items")
    op.drop_index("idx_pedidos_fecha_mod", table_name="pedidos")
    op.drop_index("idx_pedidos_cliente_creado", table_name="pedidos")
    op.drop_index("idx_pedidos_estado_creado", table_name="pedidos")
    op.drop_table("pedidos")
    op.drop_index("idx_reservas_mesa_rango", table_name="reservas")
    op.drop_table("reservas")
    op.drop_table("producto_extras")
    op.drop_table("receta_items")
    op.drop_index("idx_productos_cat_activo", table_name="productos")
    op.drop_table("productos")
    op.drop_table("mesas")
    op.drop_index("idx_insumos_alerta", table_name="insumos")
    op.drop_table("insumos")
    op.drop_table("categorias")
    op.drop_table("usuarios")
