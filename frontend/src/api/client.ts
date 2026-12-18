import { clearToken, getToken } from "../auth/token";

const API_URL: string =
  import.meta.env.VITE_API_URL ?? "http://localhost:8000/api/v1";

export class ApiError extends Error {
  status: number;

  constructor(status: number, message: string) {
    super(message);
    this.name = "ApiError";
    this.status = status;
  }
}

let onUnauthorized: (() => void) | null = null;

/** The auth provider registers a callback so a 401 can log the user out. */
export function setUnauthorizedHandler(handler: (() => void) | null): void {
  onUnauthorized = handler;
}

type ValidationItem = { loc?: (string | number)[]; msg?: string };

function errorMessage(status: number, body: unknown): string {
  if (body && typeof body === "object" && "detail" in body) {
    const detail = (body as { detail: unknown }).detail;
    if (typeof detail === "string") return detail;
    if (Array.isArray(detail)) {
      // FastAPI's 422 body: a list of {loc, msg}
      return (detail as ValidationItem[])
        .map((item) => {
          const field = item.loc
            ?.filter((part) => part !== "body" && part !== "query")
            .join(".");
          const message = item.msg ?? "Invalid value";
          return field ? `${field}: ${message}` : message;
        })
        .join("; ");
    }
  }
  return `Request failed (${status})`;
}

type RequestOptions = {
  method?: string;
  json?: unknown;
  form?: Record<string, string>;
  auth?: boolean;
};

export async function request<T>(
  path: string,
  { method = "GET", json, form, auth = true }: RequestOptions = {},
): Promise<T> {
  const headers: Record<string, string> = {};
  let body: BodyInit | undefined;

  if (json !== undefined) {
    headers["Content-Type"] = "application/json";
    body = JSON.stringify(json);
  } else if (form) {
    body = new URLSearchParams(form); // the browser sets the form content type
  }

  const token = auth ? getToken() : null;
  if (token) headers.Authorization = `Bearer ${token}`;

  let response: Response;
  try {
    response = await fetch(`${API_URL}${path}`, { method, headers, body });
  } catch {
    throw new ApiError(0, "Cannot reach the server. Is the API running?");
  }

  if (response.status === 401 && token) {
    clearToken();
    onUnauthorized?.();
  }
  if (response.status === 204) return undefined as T;

  const data: unknown = await response.json().catch(() => null);
  if (!response.ok) {
    throw new ApiError(response.status, errorMessage(response.status, data));
  }
  return data as T;
}

export function getErrorMessage(error: unknown): string {
  return error instanceof ApiError ? error.message : "Something went wrong";
}