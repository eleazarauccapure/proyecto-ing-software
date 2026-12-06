import { useCallback, useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import { apiRequest, ApiClientError } from "../../shared/api/client";
import type { EstadoPedido, PedidoResumen } from "../../shared/api/types";
import { ErrorState, LoadingState } from "../../shared/components/StateFeedback";
import { useOrderEvents } from "../../shared/realtime/useOrderEvents";

export function SeguimientoPage() {
  const { id } = useParams<{ id: string }>();
  const [pedido, setPedido] = useState<PedidoResumen | null>(null);
  const [error, setError] = useState<string | null>(null);

  const cargarPedido = useCallback(async () => {
    if (!id) return;
    try {
      const data = await apiRequest<PedidoResumen>(`/pedidos/${id}`);
      setPedido(data);
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : "No se encontró el pedido.");
    }
  }, [id]);

  useEffect(() => {
    void cargarPedido();
  }, [cargarPedido]);

  useOrderEvents(Boolean(id), (ev) => {
    if (ev.event === "pedido.estado_actualizado" && ev.data.pedido_id === id) {
      setPedido((prev) =>
        prev ? { ...prev, estado: ev.data.estado_nuevo as EstadoPedido } : prev
      );
    }
  });

  if (error) return <ErrorState message={error} onRetry={() => void cargarPedido()} />;
  if (!pedido) return <LoadingState message="Cargando estado del pedido..." />;

  return (
    <section className="card" aria-live="polite">
      <h1>Seguimiento {pedido.codigo}</h1>
      <p>
        Estado actual: <span className="badge badge-ok">{pedido.estado}</span>
      </p>
      <p>Modalidad: {pedido.modalidad}</p>
      <p>Total: S/ {pedido.total}</p>
    </section>
  );
}
