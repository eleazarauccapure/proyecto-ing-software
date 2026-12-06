import { useCallback, useEffect, useState } from "react";
import { apiRequest, ApiClientError } from "../../shared/api/client";
import type { PedidoResumen } from "../../shared/api/types";
import { EmptyState, ErrorState, LoadingState } from "../../shared/components/StateFeedback";
import { useOrderEvents } from "../../shared/realtime/useOrderEvents";

export function TableroOperacionPage() {
  const [pedidos, setPedidos] = useState<PedidoResumen[]>([]);
  const [cargando, setCargando] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const cargarPedidos = useCallback(async () => {
    setCargando(true);
    setError(null);
    try {
      const data = await apiRequest<PedidoResumen[]>("/operacion/pedidos");
      setPedidos(data);
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : "Error cargando tablero.");
    } finally {
      setCargando(false);
    }
  }, []);

  useEffect(() => {
    void cargarPedidos();
  }, [cargarPedidos]);

  useOrderEvents(true, () => {
    void cargarPedidos();
  });

  if (cargando) return <LoadingState message="Sincronizando tablero de cocina y caja..." />;
  if (error) return <ErrorState message={error} onRetry={() => void cargarPedidos()} />;
  if (pedidos.length === 0) return <EmptyState title="No hay comandas registradas." />;

  return (
    <section>
      <h1>Tablero Operativo (Tiempo Real)</h1>
      <div className="card-grid">
        {pedidos.map((p) => (
          <article key={p.id} className="card">
            <h3>{p.codigo}</h3>
            <p>
              <span className="badge badge-warn">{p.estado}</span> ({p.modalidad})
            </p>
            <p>Total: S/ {p.total}</p>
          </article>
        ))}
      </div>
    </section>
  );
}
