import { Link } from "react-router-dom";

type Props = {
  message: string;
  onRetry?: () => void;
  backTo?: { to: string; label: string };
};

export function ErrorMessage({ message, onRetry, backTo }: Props) {
  return (
    <div className="error-box" role="alert">
      <p>{message}</p>
      <div className="actions">
        {onRetry && (
          <button type="button" onClick={onRetry}>
            Try again
          </button>
        )}
        {backTo && (
          <Link to={backTo.to} className="button secondary">
            {backTo.label}
          </Link>
        )}
      </div>
    </div>
  );
}