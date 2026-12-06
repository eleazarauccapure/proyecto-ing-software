import { NavLink } from "react-router-dom";
import type { ReactNode } from "react";
import { useAuth } from "../auth/AuthContext";

export function AppShell({ children }: { children: ReactNode }) {
  const { usuario, carrito, cerrarSesion } = useAuth();

  return (
    <div className="app-shell">
      <header className="app-header">
        <strong>Pizzería &amp; Sandwichería</strong>
        <div>
          {usuario ? (
            <button type="button" className="btn btn-secondary" onClick={cerrarSesion}>
              Salir ({usuario.rol})
            </button>
          ) : (
            <NavLink to="/login" className="btn btn-secondary">
              Ingresar
            </NavLink>
          )}
        </div>
      </header>

      <nav className="bottom-nav" aria-label="Navegación principal">
        <NavLink to="/" className={({ isActive }) => `nav-link ${isActive ? "active" : ""}`}>
          Menú
        </NavLink>
        <NavLink to="/carrito" className={({ isActive }) => `nav-link ${isActive ? "active" : ""}`}>
          Carrito ({carrito.length})
        </NavLink>
        <NavLink to="/reservas" className={({ isActive }) => `nav-link ${isActive ? "active" : ""}`}>
          Reservas
        </NavLink>
        {(usuario?.rol === "CAJERO_MESERO" || usuario?.rol === "ADMIN") && (
          <NavLink
            to="/operacion/tablero"
            className={({ isActive }) => `nav-link ${isActive ? "active" : ""}`}
          >
            Operación
          </NavLink>
        )}
        {usuario?.rol === "ADMIN" && (
          <NavLink to="/admin" className={({ isActive }) => `nav-link ${isActive ? "active" : ""}`}>
            Admin
          </NavLink>
        )}
      </nav>

      <main className="app-main">{children}</main>
    </div>
  );
}
