import { useEffect, useRef } from "react";
import { getStoredToken } from "../api/client";

export interface RealtimeEvent {
  event: string;
  timestamp: string;
  data: Record<string, string>;
}

/**
 * Suscripción WebSocket con reconexión exponencial (1s -> 2s -> 4s -> máx 15s)
 * según contratos-api.md.
 */
export function useOrderEvents(enabled: boolean, onEvent: (ev: RealtimeEvent) => void): void {
  const callbackRef = useRef(onEvent);
  callbackRef.current = onEvent;

  useEffect(() => {
    const token = getStoredToken();
    if (!enabled || !token) return;

    let closedByUser = false;
    let retryMs = 1000;
    let timerId: number | undefined;
    let ws: WebSocket | null = null;

    const connect = () => {
      const protocol = window.location.protocol === "https:" ? "wss:" : "ws:";
      const url = `${protocol}//${window.location.host}/api/v1/ws/eventos?token=${encodeURIComponent(token)}`;
      ws = new WebSocket(url);

      ws.onopen = () => {
        retryMs = 1000;
      };

      ws.onmessage = (message) => {
        try {
          const parsed = JSON.parse(message.data) as RealtimeEvent;
          callbackRef.current(parsed);
        } catch {
          // Ignora mensajes no JSON
        }
      };

      ws.onclose = () => {
        if (closedByUser) return;
        timerId = window.setTimeout(() => {
          retryMs = Math.min(retryMs * 2, 15000);
          connect();
        }, retryMs);
      };
    };

    connect();

    return () => {
      closedByUser = true;
      if (timerId !== undefined) window.clearTimeout(timerId);
      ws?.close();
    };
  }, [enabled]);
}
