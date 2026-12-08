const BASE_URL = import.meta.env.VITE_API_URL ?? "http://localhost:8000";

export const UNAUTHORIZED_EVENT = "unauthorized";

export const browserTimeZone = () => Intl.DateTimeFormat().resolvedOptions().timeZone;

export class ApiError extends Error {
  constructor(
    public httpStatus: number,
    public body: any,
  ) {
    super(
      typeof body?.detail === "string"
        ? body.detail
        : (body?.message ?? body?.signal ?? `HTTP ${httpStatus}`),
    );
  }
}

function parseBody(text: string, ok: boolean): any {
  if (!text) return null;
  try {
    return JSON.parse(text);
  } catch {
    return ok ? null : { message: text };
  }
}

export async function request<R>(path: string, init: RequestInit = {}): Promise<R> {
  const response = await fetch(BASE_URL + path, {
    credentials: "include",
    headers: { "Content-Type": "application/json" },
    ...init,
  });
  const body = parseBody(await response.text(), response.ok);

  if (!response.ok) {
    if (response.status === 401 && !path.startsWith("/auth")) {
      window.dispatchEvent(new Event(UNAUTHORIZED_EVENT));
    }
    throw new ApiError(response.status, body);
  }
  return body as R;
}

export const post = <R>(path: string, data?: unknown) =>
  request<R>(path, { method: "POST", body: data ? JSON.stringify(data) : undefined });
