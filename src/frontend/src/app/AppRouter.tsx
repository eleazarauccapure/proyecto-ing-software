import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import type { RolUsuario } from "../shared/api/types";
import { AuthProvider, useAuth } from "../shared/auth/AuthContext";
import { AppShell } from "../shared/components/AppShell";
import { LoadingState } from "../shared/components/StateFeedback";
import { AdminPanelPage } from "../features/admin/AdminPanelPage";
import { LoginPage } from "../features/auth/LoginPage";
import { TableroOperacionPage } from "../features/caja-cocina/TableroOperacionPage";
import { CarritoPage } from "../features/carrito/CarritoPage";
import { MenuPage } from "../features/menu/MenuPage";
import { ReservasPage } from "../features/reservas/ReservasPage";
import { SeguimientoPage } from "../features/seguimiento/SeguimientoPage";

function RoleGuard({
  roles,
  children
}: {
  roles: RolUsuario[];
  children: JSX.Element;
}) {
  const { usuario, cargando } = useAuth();
  if (cargando) return <LoadingState message="Verificando sesión..." />;
  if (!usuario) return <Navigate to="/login" replace />;
  if (!roles.includes(usuario.rol)) return <Navigate to="/" replace />;
  return children;
}

export function AppRouter() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <AppShell>
          <Routes>
            <Route path="/" element={<MenuPage />} />
            <Route path="/login" element={<LoginPage />} />
            <Route path="/carrito" element={<CarritoPage />} />
            <Route path="/pedidos/:id" element={<SeguimientoPage />} />
            <Route
              path="/reservas"
              element={
                <RoleGuard roles={["CLIENTE", "CAJERO_MESERO", "ADMIN"]}>
                  <ReservasPage />
                </RoleGuard>
              }
            />
            <Route
              path="/operacion/tablero"
              element={
                <RoleGuard roles={["CAJERO_MESERO", "ADMIN"]}>
                  <TableroOperacionPage />
                </RoleGuard>
              }
            />
            <Route
              path="/admin"
              element={
                <RoleGuard roles={["ADMIN"]}>
                  <AdminPanelPage />
                </RoleGuard>
              }
            />
          </Routes>
        </AppShell>
      </AuthProvider>
    </BrowserRouter>
  );
}
