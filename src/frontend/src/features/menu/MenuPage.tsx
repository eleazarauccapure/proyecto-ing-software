import { useEffect, useState } from "react";
import { apiRequest, ApiClientError } from "../../shared/api/client";
import type { CategoriaConProductos, ProductoExtra, ProductoMenu } from "../../shared/api/types";
import { useAuth } from "../../shared/auth/AuthContext";
import { EmptyState, ErrorState, LoadingState } from "../../shared/components/StateFeedback";

export function MenuPage() {
  const { agregarAlCarrito } = useAuth();
  const [categorias, setCategorias] = useState<CategoriaConProductos[]>([]);
  const [cargando, setCargando] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [buscar, setBuscar] = useState("");
  const [seleccionado, setSeleccionado] = useState<ProductoMenu | null>(null);
  const [extrasIds, setExtrasIds] = useState<string[]>([]);

  const cargarMenu = async (termino = "") => {
    setCargando(true);
    setError(null);
    try {
      const qs = termino ? `?buscar=${encodeURIComponent(termino)}` : "";
      const data = await apiRequest<CategoriaConProductos[]>(`/catalogo/menu${qs}`);
      setCategorias(data);
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : "Error al cargar el menú.");
    } finally {
      setCargando(false);
    }
  };

  useEffect(() => {
    void cargarMenu();
  }, []);

  function toggleExtra(extraId: string) {
    setExtrasIds((prev) =>
      prev.includes(extraId) ? prev.filter((id) => id !== extraId) : [...prev, extraId]
    );
  }

  function confirmarPersonalizacion(producto: ProductoMenu) {
    const elegidos: ProductoExtra[] = producto.extras.filter((ex) => extrasIds.includes(ex.id));
    agregarAlCarrito(producto, elegidos);
    setSeleccionado(null);
    setExtrasIds([]);
  }

  return (
    <section>
      <h1>Menú Digital</h1>
      <div className="form-field">
        <label htmlFor="menu-search">Buscar pizza o sándwich</label>
        <input
          id="menu-search"
          type="search"
          placeholder="Ej. Margherita, Pepperoni, Pollo..."
          value={buscar}
          onChange={(e) => {
            const val = e.target.value;
            setBuscar(val);
            void cargarMenu(val);
          }}
        />
      </div>

      {cargando && <LoadingState message="Cargando menú actualizado..." />}
      {error && <ErrorState message={error} onRetry={() => void cargarMenu(buscar)} />}
      {!cargando && !error && categorias.every((c) => c.productos.length === 0) && (
        <EmptyState title="No hay productos disponibles en este momento." />
      )}

      {!cargando &&
        !error &&
        categorias.map((categoria) => (
          <div key={categoria.id} style={{ marginBottom: 24 }}>
            <h2>{categoria.nombre}</h2>
            <div className="card-grid">
              {categoria.productos.map((prod) => (
                <article key={prod.id} className="card">
                  <div style={{ display: "flex", justifyContent: "space-between", gap: 8 }}>
                    <h3>{prod.nombre}</h3>
                    <span className={`badge ${prod.disponible ? "badge-ok" : "badge-danger"}`}>
                      {prod.disponible ? "Disponible" : "Agotado"}
                    </span>
                  </div>
                  {prod.descripcion && <p>{prod.descripcion}</p>}
                  <p>
                    <strong>S/ {prod.precio_base}</strong>
                  </p>
                  <button
                    type="button"
                    className="btn"
                    disabled={!prod.disponible}
                    onClick={() => {
                      if (prod.extras.length > 0) {
                        setSeleccionado(prod);
                        setExtrasIds([]);
                      } else {
                        agregarAlCarrito(prod, []);
                      }
                    }}
                  >
                    {prod.disponible ? "+ Agregar" : "Agotado"}
                  </button>
                </article>
              ))}
            </div>
          </div>
        ))}

      {seleccionado && (
        <div className="card" role="dialog" aria-label={`Personalizar ${seleccionado.nombre}`}>
          <h3>Personalizar: {seleccionado.nombre}</h3>
          {seleccionado.extras.map((extra) => (
            <label key={extra.id} style={{ display: "flex", gap: 8, alignItems: "center", minHeight: 44 }}>
              <input
                type="checkbox"
                checked={extrasIds.includes(extra.id)}
                onChange={() => toggleExtra(extra.id)}
              />
              <span>
                {extra.tipo === "QUITAR" ? `Sin ${extra.nombre}` : `${extra.nombre} (+ S/ ${extra.precio_adicional})`}
              </span>
            </label>
          ))}
          <div style={{ display: "flex", gap: 8, marginTop: 12 }}>
            <button type="button" className="btn" onClick={() => confirmarPersonalizacion(seleccionado)}>
              Añadir al carrito
            </button>
            <button
              type="button"
              className="btn btn-secondary"
              onClick={() => setSeleccionado(null)}
            >
              Cancelar
            </button>
          </div>
        </div>
      )}
    </section>
  );
}
