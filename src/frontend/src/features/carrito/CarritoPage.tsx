import { useState, type FormEvent } from "react";
import { Link, useNavigate } from "react-router-dom";
import { apiRequest, ApiClientError } from "../../shared/api/client";
import type { ModalidadPedido, PedidoResumen } from "../../shared/api/types";
import { useAuth } from "../../shared/auth/AuthContext";
import { EmptyState } from "../../shared/components/StateFeedback";

export function CarritoPage() {
  const { carrito, usuario, limpiarCarrito } = useAuth();
  const navigate = useNavigate();
  const [modalidad, setModalidad] = useState<Exclude<ModalidadPedido, "LOCAL">>("RECOJO");
  const [direccion, setDireccion] = useState("");
  const [telefono, setTelefono] = useState("");
  const [metodoPago, setMetodoPago] = useState<"SIMULADO" | "CONTRAENTREGA">("SIMULADO");
  const [enviando, setEnviando] = useState(false);
  const [error, setError] = useState<string | null>(null);

  if (carrito.length === 0) {
    return (
      <EmptyState
        title="Tu carrito está vacío."
        action={
          <Link to="/" className="btn">
            Explorar menú
          </Link>
        }
      />
    );
  }

  async function confirmarPedido(e: FormEvent) {
    e.preventDefault();
    if (!usuario) {
      navigate("/login");
      return;
    }
    setError(null);
    setEnviando(true);
    try {
      const pedido = await apiRequest<PedidoResumen>("/pedidos", {
        method: "POST",
        headers: { "Idempotency-Key": crypto.randomUUID() },
        body: JSON.stringify({
          modalidad,
          direccion_entrega: modalidad === "DELIVERY" ? direccion : null,
          telefono_contacto: modalidad === "DELIVERY" ? telefono : null,
          metodo_pago: metodoPago,
          resultado_pago_simulado: "APROBADO",
          items: carrito.map((item) => ({
            producto_id: item.producto.id,
            cantidad: item.cantidad,
            extra_ids: item.extrasSeleccionados.map((ex) => ex.id)
          }))
        })
      });
      limpiarCarrito();
      navigate(`/pedidos/${pedido.id}`);
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : "No se pudo confirmar el pedido.");
    } finally {
      setEnviando(false);
    }
  }

  return (
    <section>
      <h1>Tu Carrito</h1>
      <div className="card" style={{ marginBottom: 16 }}>
        {carrito.map((item, idx) => (
          <div key={`${item.producto.id}-${idx}`} style={{ padding: "8px 0", borderBottom: "1px solid var(--color-border)" }}>
            <strong>
              {item.cantidad}x {item.producto.nombre}
            </strong>
            <span> — S/ {item.producto.precio_base}</span>
          </div>
        ))}
      </div>

      <form className="card" onSubmit={confirmarPedido}>
        <div className="form-field">
          <label htmlFor="modalidad">Modalidad</label>
          <select
            id="modalidad"
            value={modalidad}
            onChange={(e) => setModalidad(e.target.value as Exclude<ModalidadPedido, "LOCAL">)}
          >
            <option value="RECOJO">Recojo en local</option>
            <option value="DELIVERY">Delivery</option>
          </select>
        </div>

        {modalidad === "DELIVERY" && (
          <>
            <div className="form-field">
              <label htmlFor="direccion">Dirección de entrega</label>
              <input
                id="direccion"
                required
                value={direccion}
                onChange={(e) => setDireccion(e.target.value)}
              />
            </div>
            <div className="form-field">
              <label htmlFor="telefono">Teléfono de contacto</label>
              <input
                id="telefono"
                required
                value={telefono}
                onChange={(e) => setTelefono(e.target.value)}
              />
            </div>
          </>
        )}

        <div className="form-field">
          <label htmlFor="pago">Método de pago</label>
          <select
            id="pago"
            value={metodoPago}
            onChange={(e) => setMetodoPago(e.target.value as "SIMULADO" | "CONTRAENTREGA")}
          >
            <option value="SIMULADO">Pago en línea (simulado)</option>
            <option value="CONTRAENTREGA">Contraentrega</option>
          </select>
        </div>

        {error && (
          <p className="badge badge-danger" role="alert">
            {error}
          </p>
        )}
        <button type="submit" className="btn" style={{ width: "100%" }} disabled={enviando}>
          {enviando ? "Confirmando pedido..." : "Confirmar pedido"}
        </button>
      </form>
    </section>
  );
}
