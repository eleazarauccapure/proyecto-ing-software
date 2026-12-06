import type { ReactNode } from "react";

export function LoadingState({ message = "Cargando información..." }: { message?: string }) {
  return (
    <div className="state-box" role="status" aria-live="polite">
      <p>{message}</p>
    </div>
  );
}

export function EmptyState({
  title,
  action
}: {
  title: string;
  action?: ReactNode;
}) {
  return (
    <div className="state-box">
      <p>{title}</p>
      {action}
    </div>
  );
}

export function ErrorState({
  message,
  onRetry
}: {
  message: string;
  onRetry?: () => void;
}) {
  return (
    <div className="state-box state-error" role="alert">
      <p>{message}</p>
      {onRetry && (
        <button type="button" className="btn btn-secondary" onClick={onRetry}>
          Reintentar
        </button>
      )}
    </div>
  );
}
