export const API_BASE_URL = process.env.EXPO_PUBLIC_API_BASE_URL ?? "https://api.dowieziemycie.pl";

/** React Native's fetch has NO timeout on Android: with a weak signal a
 * request can hang for hours, leaving a button spinning forever and — if it
 * was a session renewal — every later request waiting on it, so the app
 * looked frozen and could not even be logged out of. Every call to the
 * server goes through this instead: it gives up after `ms` and throws, which
 * the callers already treat as "offline, try again". */
export const REQUEST_TIMEOUT_MS = 20_000;

export async function fetchWithTimeout(url: string, init: RequestInit = {}, ms = REQUEST_TIMEOUT_MS): Promise<Response> {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), ms);
  try {
    return await fetch(url, { ...init, signal: controller.signal });
  } catch (err) {
    if (controller.signal.aborted) throw new Error("Brak połączenia z serwerem (przekroczony czas). Spróbuj ponownie.");
    throw err;
  } finally {
    clearTimeout(timer);
  }
}

export class ApiError extends Error {
  status: number;
  /** DRF field errors ({"amount": ["…"]}) — shown next to the form fields. */
  fieldErrors: Record<string, string>;
  constructor(status: number, message: string, fieldErrors: Record<string, string> = {}) {
    super(message);
    this.status = status;
    this.fieldErrors = fieldErrors;
  }
}

function fieldErrorsOf(data: unknown): Record<string, string> {
  if (!data || typeof data !== "object" || Array.isArray(data)) return {};
  const out: Record<string, string> = {};
  for (const [key, value] of Object.entries(data as Record<string, unknown>)) {
    if (key === "detail") continue;
    const first = Array.isArray(value) ? value[0] : value;
    if (typeof first === "string") out[key] = first;
  }
  return out;
}

export const SESSION_EXPIRED_MESSAGE = "Sesja wygasła. Zaloguj się ponownie.";

export interface AuthHandlers {
  /** A call with `failedToken` got a 401 — return a working token (renewed
   * or already renewed by someone else), or null if the session is over.
   * Throws when it can't be told (offline) — the session is kept then. */
  renew: (failedToken: string) => Promise<string | null>;
  /** The session is really over: sign the driver out and show the login. */
  onExpired: () => void;
}

let authHandlers: AuthHandlers | null = null;

/** Registered once by AuthProvider, so every apiFetch in the app gets the
 * same recovery from an expired token without each screen handling it. */
export function setAuthHandlers(handlers: AuthHandlers | null) {
  authHandlers = handlers;
}

async function request(path: string, token: string | null, init?: RequestInit): Promise<Response> {
  return fetchWithTimeout(`${API_BASE_URL}${path}`, {
    ...init,
    headers: {
      "Content-Type": "application/json",
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...init?.headers,
    },
  });
}

export async function apiFetch<T>(path: string, token: string | null, init?: RequestInit): Promise<T> {
  let res = await request(path, token, init);

  // 401 on an authenticated call = expired/invalid token (they last 14 days
  // and used to be silently kept forever, so the app looked logged in while
  // every request failed). Renew once and retry; if the session is truly
  // over, sign out and ask for a new login.
  if (res.status === 401 && token && authHandlers) {
    const fresh = await authHandlers.renew(token);
    if (!fresh) {
      authHandlers.onExpired();
      throw new ApiError(401, SESSION_EXPIRED_MESSAGE);
    }
    res = await request(path, fresh, init);
    if (res.status === 401) {
      authHandlers.onExpired();
      throw new ApiError(401, SESSION_EXPIRED_MESSAGE);
    }
  }

  const data = await res.json().catch(() => null);
  if (!res.ok) {
    const fields = fieldErrorsOf(data);
    const message = data?.detail ?? Object.values(fields)[0] ?? "Wystąpił błąd. Spróbuj ponownie.";
    throw new ApiError(res.status, message, fields);
  }
  return data as T;
}
