import { useEffect, useState } from "react";
import { apiRequest, ApiClientError } from "../../shared/api/client";
import { ErrorState, LoadingState } from "../../shared/components/StateFeedback";

interface ReporteResumen {
  fecha: string;
  total_ventas: string;
  cantidad_pedidos: number;
  pedidos_cancelados: number;
  ticket_promedio: string;
}

export function AdminPanelPage() {
  const [reporte, setReporte] = useState<ReporteResumen | null>(null);
  const [alertasCount, setAlertasCount] = useState(0);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    Promise.all([
      apiRequest<ReporteResumen>("/admin/reportes/diario"),
      apiRequest<unknown[]>("/admin/insumos?solo_alerta=true")
    ])
      .then(([rep, alertas]) => {
        setReporte(rep);
        setAlertasCount(alertas.length);
      })
      .catch((err) => {
        setError(err instanceof ApiClientError ? err.message : "Error cargando panel admin.");
      });
  }, []);

  if (error) return <ErrorState message={error} />;
  if (!reporte) return <LoadingState message="Cargando indicadores administrativos..." />;

  return (
    <section>
      <h1>Panel Administrativo</h1>
      <div className="card-grid">
        <article className="card">
          <h2>Ventas del día ({reporte.fecha})</h2>
          <p>
            <strong>S/ {reporte.total_ventas}</strong> ({reporte.cantidad_pedidos} pedidos)
          </p>
          <p>Ticket promedio: S/ {reporte.ticket_promedio}</p>
        </article>
        <article className="card">
          <h2>Alertas de Stock Mínimo</h2>
          <p className={`badge ${alertasCount > 0 ? "badge-danger" : "badge-ok"}`}>
            {alertasCount} insumo(s) en alerta
          </p>
        </article>
      </div>
    </section>
  );
}
