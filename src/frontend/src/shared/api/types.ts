export type RolUsuario = "CLIENTE" | "CAJERO_MESERO" | "ADMIN";
export type ModalidadPedido = "RECOJO" | "DELIVERY" | "LOCAL";
export type EstadoPedido =
  | "PENDIENTE"
  | "CONFIRMADO"
  | "EN_PREPARACION"
  | "LISTO"
  | "EN_CAMINO"
  | "ENTREGADO"
  | "CANCELADO";

export interface ApiErrorDetail {
  field: string;
  reason: string;
}

export interface ApiErrorPayload {
  error: {
    code: string;
    message: string;
    details: ApiErrorDetail[];
    trace_id: string;
  };
}

export interface Usuario {
  id: string;
  nombre: string;
  email: string;
  rol: RolUsuario;
  telefono?: string | null;
  activo: boolean;
}

export interface ProductoExtra {
  id: string;
  nombre: string;
  tipo: "AGREGAR" | "QUITAR";
  precio_adicional: string;
  activo: boolean;
}

export interface ProductoMenu {
  id: string;
  categoria_id: string;
  nombre: string;
  descripcion: string | null;
  precio_base: string;
  imagen_url: string | null;
  disponible: boolean;
  extras: ProductoExtra[];
}

export interface CategoriaConProductos {
  id: string;
  nombre: string;
  orden: number;
  productos: ProductoMenu[];
}

export interface PedidoResumen {
  id: string;
  codigo: string;
  modalidad: ModalidadPedido;
  estado: EstadoPedido;
  total: string;
  creado_en: string;
}

export interface CartItem {
  producto: ProductoMenu;
  cantidad: number;
  extrasSeleccionados: ProductoExtra[];
}
