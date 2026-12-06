import { useState, type FormEvent } from "react";
import { apiRequest, ApiClientError } from "../../shared/api/client";

export function ReservasPage() {
  const [fechaHora, setFechaHora] = useState("");
  const [comensales, setComensales] = useState(2);
  const [mensaje, setMensaje] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  async function solicitarReserva(e: FormEvent) {
    e.preventDefault();
    setMensaje(null);
    setError(null);
    try {
      const res = await apiRequest<{ codigo: string; estado: string }>("/reservas", {
        method: "POST",
        body: JSON.stringify({
          fecha_hora_inicio: new Date(fechaHora).toISOString(),
          comensales
        })
      });
      setMensaje(`Reserva ${res.codigo} confirmada (${res.estado}).`);
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : "No se pudo crear la reserva.");
    }
  }

  return (
    <section className="card">
      <h1>Reservar Mesa</h1>
      <form onSubmit={solicitarReserva}>
        <div className="form-field">
          <label htmlFor="res-fecha">Fecha y hora</label>
          <input
            id="res-fecha"
            type="datetime-local"
            required
            value={fechaHora}
            onChange={(e) => setFechaHora(e.target.value)}
          />
        </div>
        <div className="form-field">
          <label htmlFor="res-comensales">Número de comensales</label>
          <input
            id="res-comensales"
            type="number"
            min={1}
            max={30}
            required
            value={comensales}
            onChange={(e) => setComensales(Number(e.target.value))}
          />
        </div>
        {error && (
          <p className="badge badge-danger" role="alert">
            {error}
          </p>
        )}
        {mensaje && <p className="badge badge-ok">{mensaje}</p>}
        <button type="submit" className="btn">
          Confirmar reserva
        </button>
      </form>
    </section>
  );
}
