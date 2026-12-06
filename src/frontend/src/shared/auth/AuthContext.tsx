import { createContext, useContext, useEffect, useState, type ReactNode } from "react";
import { apiRequest, getStoredToken, setStoredToken } from "../api/client";
import type { CartItem, ProductoExtra, ProductoMenu, Usuario } from "../api/types";

interface AuthContextValue {
  usuario: Usuario | null;
  cargando: boolean;
  carrito: CartItem[];
  iniciarSesion: (email: string, password: string) => Promise<Usuario>;
  cerrarSesion: () => void;
  agregarAlCarrito: (producto: ProductoMenu, extrasSeleccionados: ProductoExtra[]) => void;
  limpiarCarrito: () => void;
}

const AuthContext = createContext<AuthContextValue | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [usuario, setUsuario] = useState<Usuario | null>(null);
  const [cargando, setCargando] = useState<boolean>(true);
  const [carrito, setCarrito] = useState<CartItem[]>([]);

  useEffect(() => {
    const token = getStoredToken();
    if (!token) {
      setCargando(false);
      return;
    }
    apiRequest<Usuario>("/auth/me")
      .then((user) => setUsuario(user))
      .catch(() => setStoredToken(null))
      .finally(() => setCargando(false));
  }, []);

  async function iniciarSesion(email: string, password: string): Promise<Usuario> {
    const data = await apiRequest<{ usuario: Usuario; access_token: string }>("/auth/login", {
      method: "POST",
      body: JSON.stringify({ email, password })
    });
    setStoredToken(data.access_token);
    setUsuario(data.usuario);
    return data.usuario;
  }

  function cerrarSesion(): void {
    setStoredToken(null);
    setUsuario(null);
    setCarrito([]);
  }

  function agregarAlCarrito(producto: ProductoMenu, extrasSeleccionados: ProductoExtra[]): void {
    setCarrito((prev) => [...prev, { producto, cantidad: 1, extrasSeleccionados }]);
  }

  function limpiarCarrito(): void {
    setCarrito([]);
  }

  return (
    <AuthContext.Provider
      value={{
        usuario,
        cargando,
        carrito,
        iniciarSesion,
        cerrarSesion,
        agregarAlCarrito,
        limpiarCarrito
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth(): AuthContextValue {
  const ctx = useContext(AuthContext);
  if (!ctx) {
    throw new Error("useAuth debe usarse dentro de AuthProvider.");
  }
  return ctx;
}
