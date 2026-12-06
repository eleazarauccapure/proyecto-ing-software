import { useState, type FormEvent } from "react";
import { useNavigate } from "react-router-dom";
import { ApiClientError } from "../../shared/api/client";
import { useAuth } from "../../shared/auth/AuthContext";

export function LoginPage() {
  const { iniciarSesion } = useAuth();
  const navigate = useNavigate();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [enviando, setEnviando] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    setError(null);
    setEnviando(true);
    try {
      const usuario = await iniciarSesion(email, password);
      if (usuario.rol === "CAJERO_MESERO") navigate("/operacion/tablero");
      else if (usuario.rol === "ADMIN") navigate("/admin");
      else navigate("/");
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : "No se pudo iniciar sesión.");
    } finally {
      setEnviando(false);
    }
  }

  return (
    <section className="card" style={{ maxWidth: 420, margin: "0 auto" }}>
      <h1>Iniciar sesión</h1>
      <form onSubmit={handleSubmit}>
        <div className="form-field">
          <label htmlFor="login-email">Correo electrónico</label>
          <input
            id="login-email"
            type="email"
            required
            value={email}
            onChange={(e) => setEmail(e.target.value)}
          />
        </div>
        <div className="form-field">
          <label htmlFor="login-password">Contraseña</label>
          <input
            id="login-password"
            type="password"
            required
            value={password}
            onChange={(e) => setPassword(e.target.value)}
          />
        </div>
        {error && (
          <p className="badge badge-danger" role="alert">
            {error}
          </p>
        )}
        <button type="submit" className="btn" style={{ width: "100%" }} disabled={enviando}>
          {enviando ? "Ingresando..." : "Ingresar"}
        </button>
      </form>
    </section>
  );
}
