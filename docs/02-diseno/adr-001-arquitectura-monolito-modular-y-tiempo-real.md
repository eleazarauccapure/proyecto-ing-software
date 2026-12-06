# ADR-001: Monolito Modular en FastAPI y Sincronización en Tiempo Real vía WebSocket

- **Fecha:** 2026-12-05
- **Estado:** Aceptado
- **Requisitos relacionados:** `RF-08`, `RF-09`, `RF-11`, `RNF-01`, `RNF-07`

## Contexto
El sistema de la pizzería y sandwichería requiere:
1. Ejecutar transacciones atómicas entre pedidos, pagos, recetas e inventario (`RF-09`, `RNF-04`).
2. Notificar en tiempo real (`<= 2 s`) nuevos pedidos hacia cocina/caja y cambios de estado hacia el cliente (`RF-08`, `RNF-01`).
3. Mantener un equipo y despliegue simples para el MVP dentro del stack definido (`React + Vite`, `Python FastAPI`, `SQLite/PostgreSQL`).

## Decisión
Implementar el backend como un **Monolito Modular en Capas** en FastAPI (`src/backend/modules/*`) con un **Hub WebSocket integrado** (`modules/tiempo_real`) para emitir eventos de pedidos y alertas de stock mínimo en tiempo real, acompañado de sincronización `GET` al reconectar.

## Alternativas Consideradas
- **Microservicios separados (Pedidos, Inventario, Reservas, Notificaciones) + Broker externo (RabbitMQ/Kafka):**
  - *Pros:* Escalado independiente por dominio.
  - *Contras:* Requiere transacciones distribuidas (Sagas), multiplica la infraestructura (Docker, colas, descubrimiento de servicios) y agrega latencia innecesaria para el volumen del MVP.
- **Polling HTTP cada 3–5 segundos desde el frontend sin WebSocket:**
  - *Pros:* Implementación trivial.
  - *Contras:* Genera tráfico constante innecesario y puede superar el umbral de `<= 2 s` definido en `RNF-01`.

## Consecuencias
- **Positivas:** Transacciones ACID directas entre `pedidos` e `inventario` en una sola sesión de base de datos; un solo proceso desplegable en desarrollo y producción; latencia sub-segundo en tablero de cocina y vista del cliente.
- **Trade-offs aceptados:** El hub WebSocket en memoria asume una única instancia de backend en el MVP; si en el futuro se escala horizontalmente a múltiples réplicas, deberá acoplarse un canal Pub/Sub (ej. Redis) detrás de la interfaz `TiempoRealHub` sin modificar los módulos de negocio.
