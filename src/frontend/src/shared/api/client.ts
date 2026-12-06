import type { ApiErrorPayload } from "./types";

const API_BASE = "/api/v1";
const TOKEN_STORAGE_KEY = "pizzeria_access_token";

export class ApiClientError extends Error {
  readonly code: string;
  readonly status: number;
  readonly traceId?: string;

  constructor(message: string, code: string, status: number, traceId?: string) {
    super(message);
    this.code = code;
    this.status = status;
    this.traceId = traceId;
  }
}

export function getStoredToken(): string | null {
  return localStorage.getItem(TOKEN_STORAGE_KEY);
}

export function setStoredToken(token: string | null): void {
  if (token) {
    localStorage.setItem(TOKEN_STORAGE_KEY, token);
  } else {
    localStorage.removeItem(TOKEN_STORAGE_KEY);
  }
}

export async function apiRequest<T>(path: string, options: RequestInit = {}): Promise<T> {
  const token = getStoredToken();
  const headers = new Headers(options.headers);
  headers.set("Content-Type", "application/json");
  if (token) {
    headers.set("Authorization", `Bearer ${token}`);
  }

  const response = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers
  });

  if (!response.ok) {
    let payload: ApiErrorPayload | null = null;
    try {
      payload = (await response.json()) as ApiErrorPayload;
    } catch {
      payload = null;
    }
    const message = payload?.error?.message ?? "No se pudo completar la solicitud.";
    const code = payload?.error?.code ?? "ERROR_HTTP";
    throw new ApiClientError(message, code, response.status, payload?.error?.trace_id);
  }

  return (await response.json()) as T;
}
