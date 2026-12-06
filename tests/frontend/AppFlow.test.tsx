import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it, vi } from "vitest";
import { AppRouter } from "../../src/frontend/src/app/AppRouter";
import { LoginPage } from "../../src/frontend/src/features/auth/LoginPage";
import { TableroOperacionPage } from "../../src/frontend/src/features/caja-cocina/TableroOperacionPage";
import { CarritoPage } from "../../src/frontend/src/features/carrito/CarritoPage";
import { MenuPage } from "../../src/frontend/src/features/menu/MenuPage";
import { AuthProvider } from "../../src/frontend/src/shared/auth/AuthContext";

function jsonResponse(data: unknown, status = 200): Response {
  return new Response(JSON.stringify(data), {
    status,
    headers: { "Content-Type": "application/json" }
  });
}

describe("Interfaz React Mobile-First (HU-01, HU-04, HU-05, HU-07)", () => {
  it("muestra productos disponibles y bloquea productos agotados en MenuPage", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue(
        jsonResponse([
          {
            id: "cat-1",
            nombre: "Pizzas",
            orden: 1,
            productos: [
              {
                id: "p1",
                categoria_id: "cat-1",
                nombre: "Pizza Margherita",
                descripcion: "Tomate y mozzarella",
                precio_base: "30.00",
                imagen_url: null,
                disponible: true,
                extras: [
                  {
                    id: "ex-1",
                    nombre: "Queso extra",
                    tipo: "AGREGAR",
                    precio_adicional: "4.50",
                    activo: true
                  }
                ]
              },
              {
                id: "p2",
                categoria_id: "cat-1",
                nombre: "Pizza Pepperoni",
                descripcion: null,
                precio_base: "34.00",
                imagen_url: null,
                disponible: false,
                extras: []
              }
            ]
          }
        ])
      )
    );

    render(
      <MemoryRouter>
        <AuthProvider>
          <MenuPage />
        </AuthProvider>
      </MemoryRouter>
    );

    expect(await screen.findByText("Pizza Margherita")).toBeInTheDocument();
    const botones = screen.getAllByRole("button");
    const botonAgregar = botones.find((b) => b.textContent === "+ Agregar");
    const botonAgotado = botones.find((b) => b.textContent === "Agotado");

    expect(botonAgregar).toBeEnabled();
    expect(botonAgotado).toBeDisabled();

    fireEvent.click(botonAgregar!);
    expect(
      await screen.findByRole("dialog", { name: /Personalizar Pizza Margherita/i })
    ).toBeInTheDocument();
    expect(screen.getByText(/Queso extra \(\+ S\/ 4\.50\)/i)).toBeInTheDocument();
  });

  it("muestra estado vacío en CarritoPage cuando no hay ítems", () => {
    render(
      <MemoryRouter>
        <AuthProvider>
          <CarritoPage />
        </AuthProvider>
      </MemoryRouter>
    );

    expect(screen.getByText("Tu carrito está vacío.")).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "Explorar menú" })).toBeInTheDocument();
  });

  it("muestra campos de entrega al elegir modalidad DELIVERY en flujo de compra", async () => {
    localStorage.setItem("pizzeria_access_token", "fake-jwt");
    const fetchMock = vi.fn().mockImplementation((url: string) => {
      if (url.endsWith("/auth/me")) {
        return Promise.resolve(
          jsonResponse({
            id: "u1",
            nombre: "Cliente Test",
            email: "cli@test.com",
            rol: "CLIENTE",
            activo: true
          })
        );
      }
      if (url.includes("/catalogo/menu")) {
        return Promise.resolve(
          jsonResponse([
            {
              id: "cat-1",
              nombre: "Sándwiches",
              orden: 1,
              productos: [
                {
                  id: "p1",
                  categoria_id: "cat-1",
                  nombre: "Sándwich Pollo",
                  descripcion: null,
                  precio_base: "20.00",
                  imagen_url: null,
                  disponible: true,
                  extras: []
                }
              ]
            }
          ])
        );
      }
      return Promise.resolve(
        jsonResponse({
          id: "ped-99",
          codigo: "PED-20261206-ABC123",
          modalidad: "DELIVERY",
          estado: "CONFIRMADO",
          total: "20.00",
          creado_en: "2026-12-06T00:00:00Z"
        })
      );
    });
    vi.stubGlobal("fetch", fetchMock);
    window.history.pushState({}, "", "/");

    render(<AppRouter />);

    const agregar = await screen.findByRole("button", { name: "+ Agregar" });
    fireEvent.click(agregar);

    const linkCarrito = screen.getByRole("link", { name: /Carrito \(1\)/i });
    fireEvent.click(linkCarrito);

    fireEvent.change(await screen.findByLabelText("Modalidad"), {
      target: { value: "DELIVERY" }
    });
    fireEvent.change(screen.getByLabelText("Dirección de entrega"), {
      target: { value: "Av. Principal 555" }
    });
    fireEvent.change(screen.getByLabelText("Teléfono de contacto"), {
      target: { value: "987654321" }
    });
    fireEvent.click(screen.getByRole("button", { name: "Confirmar pedido" }));

    expect(await screen.findByText(/Seguimiento PED-20261206-ABC123/i)).toBeInTheDocument();
  });

  it("muestra error accesible en LoginPage ante credenciales incorrectas", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue(
        jsonResponse(
          {
            error: {
              code: "NO_AUTENTICADO",
              message: "Correo o contraseña incorrectos.",
              details: [],
              trace_id: "req-1"
            }
          },
          401
        )
      )
    );

    render(
      <MemoryRouter>
        <AuthProvider>
          <LoginPage />
        </AuthProvider>
      </MemoryRouter>
    );

    fireEvent.change(screen.getByLabelText("Correo electrónico"), {
      target: { value: "user@test.com" }
    });
    fireEvent.change(screen.getByLabelText("Contraseña"), {
      target: { value: "mala" }
    });
    fireEvent.click(screen.getByRole("button", { name: "Ingresar" }));

    const alert = await screen.findByRole("alert");
    expect(alert).toHaveTextContent("Correo o contraseña incorrectos.");
  });

  it("muestra estado vacío en TableroOperacionPage sin comandas activas", async () => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(jsonResponse([])));
    render(
      <MemoryRouter>
        <TableroOperacionPage />
      </MemoryRouter>
    );

    expect(await screen.findByText("No hay comandas registradas.")).toBeInTheDocument();
  });

  it("redirige a /login cuando un visitante intenta abrir /admin", async () => {
    window.history.pushState({}, "", "/admin");
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(jsonResponse([])));

    render(<AppRouter />);

    await waitFor(() => {
      expect(screen.getByRole("heading", { name: "Iniciar sesión" })).toBeInTheDocument();
    });
  });
});
