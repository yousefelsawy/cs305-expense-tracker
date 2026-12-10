/**
 * Token storage.
 *
 * The token lives in localStorage, not in a cookie, because this app is a
 * client-side React SPA talking to a separate Django origin. That is simple
 * and works, but it does mean the token is readable by any JavaScript on the
 * page — which is why the app never renders user-supplied HTML.
 *
 * All helpers guard on `window` so they are safe to import from code that may
 * also run during server rendering.
 */

const STORAGE_KEY = "expense-tracker-token";

export function getToken(): string | null {
  if (typeof window === "undefined") return null;
  return window.localStorage.getItem(STORAGE_KEY);
}

export function setToken(token: string): void {
  if (typeof window === "undefined") return;
  window.localStorage.setItem(STORAGE_KEY, token);
}

export function clearToken(): void {
  if (typeof window === "undefined") return;
  window.localStorage.removeItem(STORAGE_KEY);
}
