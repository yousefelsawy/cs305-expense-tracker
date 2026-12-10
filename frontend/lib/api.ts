/**
 * The only place in the front end that talks HTTP.
 *
 * Every call goes through `request()`, which:
 *   - attaches the auth token,
 *   - turns network failures into a readable message,
 *   - turns DRF error responses ({detail: "..."} or {field: ["..."]}) into an
 *     `ApiError` the forms can display.
 *
 * Components never call `fetch` directly, so the API contract lives in one
 * file instead of being re-invented in every page.
 */
import { clearToken, getToken } from "./token";
import type {
  AuthResponse,
  Category,
  Expense,
  ExpenseInput,
  Paginated,
  Summary,
  User,
} from "./types";

const BASE_URL = (
  process.env.NEXT_PUBLIC_API_URL ?? "http://127.0.0.1:8000/api"
).replace(/\/$/, "");

/** Per-field validation messages, e.g. { amount: "Ensure this value is greater than 0." } */
export type FieldErrors = Record<string, string>;

export class ApiError extends Error {
  readonly status: number;
  readonly fields: FieldErrors;

  constructor(status: number, message: string, fields: FieldErrors = {}) {
    super(message);
    this.name = "ApiError";
    this.status = status;
    this.fields = fields;
  }

  /** True when the token is missing/expired — the caller should log the user out. */
  get isAuthError(): boolean {
    return this.status === 401 || this.status === 403;
  }
}

/**
 * The API layer must not import the router, so the app registers what to do
 * when a token turns out to be dead (expired, or revoked in another tab).
 */
let onUnauthorized: (() => void) | null = null;

export function setUnauthorizedHandler(handler: (() => void) | null): void {
  onUnauthorized = handler;
}

function parseErrorBody(body: unknown, status: number): ApiError {
  if (body && typeof body === "object") {
    const data = body as Record<string, unknown>;

    if (typeof data.detail === "string") {
      return new ApiError(status, data.detail);
    }

    // DRF field errors: { "amount": ["This field is required."] }
    const fields: FieldErrors = {};
    for (const [key, value] of Object.entries(data)) {
      if (Array.isArray(value)) fields[key] = value.join(" ");
      else if (typeof value === "string") fields[key] = value;
    }
    const firstMessage = Object.values(fields)[0];
    return new ApiError(
      status,
      firstMessage ?? "The server rejected the request.",
      fields,
    );
  }

  return new ApiError(status, `Request failed (HTTP ${status}).`);
}

async function request<T>(path: string, init: RequestInit = {}): Promise<T> {
  const headers = new Headers(init.headers);
  headers.set("Accept", "application/json");
  if (init.body && !headers.has("Content-Type")) {
    headers.set("Content-Type", "application/json");
  }
  const token = getToken();
  // 🎬 5:40 · point at: the token header attached to every request
  if (token) headers.set("Authorization", `Token ${token}`);

  let response: Response;
  try {
    response = await fetch(`${BASE_URL}${path}`, {
      ...init,
      headers,
      // A hung server must not leave the UI spinning forever.
      signal: AbortSignal.timeout(15_000),
    });
  } catch (caught) {
    if (caught instanceof DOMException && caught.name === "TimeoutError") {
      throw new ApiError(0, "The server took too long to answer. Try again.");
    }
    throw new ApiError(
      0,
      "Cannot reach the API. Is the Django server running on port 8000?",
    );
  }

  if (response.status === 204) return undefined as T;

  const text = await response.text();
  const body: unknown = text ? JSON.parse(text) : null;

  if (!response.ok) {
    // A token that expired or was revoked in another tab would otherwise
    // leave a dead page behind: drop it and let the app navigate away.
    // 🎬 5:50 · point at: 401 clears the session; an outage does not
    if (response.status === 401 && getToken()) {
      clearToken();
      onUnauthorized?.();
    }
    throw parseErrorBody(body, response.status);
  }
  return body as T;
}

function toQuery(params: Record<string, string | number | undefined>): string {
  const search = new URLSearchParams();
  for (const [key, value] of Object.entries(params)) {
    if (value !== undefined && value !== "") search.set(key, String(value));
  }
  const query = search.toString();
  return query ? `?${query}` : "";
}

export const api = {
  // ---------------------------------------------------------------- auth
  login(username: string, password: string): Promise<AuthResponse> {
    return request<AuthResponse>("/auth/login/", {
      method: "POST",
      body: JSON.stringify({ username, password }),
    });
  },

  register(username: string, email: string, password: string): Promise<AuthResponse> {
    return request<AuthResponse>("/auth/register/", {
      method: "POST",
      body: JSON.stringify({ username, email, password }),
    });
  },

  logout(): Promise<void> {
    return request<void>("/auth/logout/", { method: "POST" });
  },

  me(): Promise<User> {
    return request<User>("/auth/me/");
  },

  // ----------------------------------------------------------- categories
  categories(page = 1): Promise<Paginated<Category>> {
    return request<Paginated<Category>>(
      `/categories/${toQuery({ page: page > 1 ? page : undefined })}`,
    );
  },

  /**
   * Every category, following `next` links. The list endpoint is paginated,
   * and the filter dropdowns must not silently lose category 21 onward.
   */
  async allCategories(): Promise<Category[]> {
    const collected: Category[] = [];
    for (let page = 1; page <= 50; page += 1) {
      const response = await this.categories(page);
      collected.push(...response.results);
      if (!response.next) break;
    }
    return collected;
  },

  createCategory(input: { name: string; color?: string; icon?: string }): Promise<Category> {
    return request<Category>("/categories/", {
      method: "POST",
      body: JSON.stringify(input),
    });
  },

  updateCategory(
    id: number,
    input: { name: string; color?: string; icon?: string },
  ): Promise<Category> {
    return request<Category>(`/categories/${id}/`, {
      method: "PATCH",
      body: JSON.stringify(input),
    });
  },

  deleteCategory(id: number): Promise<void> {
    return request<void>(`/categories/${id}/`, { method: "DELETE" });
  },

  // ------------------------------------------------------------- expenses
  expenses(params: { month?: string; category?: number; search?: string; page?: number } = {}): Promise<Paginated<Expense>> {
    return request<Paginated<Expense>>(`/expenses/${toQuery(params)}`);
  },

  createExpense(input: ExpenseInput): Promise<Expense> {
    return request<Expense>("/expenses/", {
      method: "POST",
      body: JSON.stringify(input),
    });
  },

  updateExpense(id: number, input: ExpenseInput): Promise<Expense> {
    return request<Expense>(`/expenses/${id}/`, {
      method: "PUT",
      body: JSON.stringify(input),
    });
  },

  deleteExpense(id: number): Promise<void> {
    return request<void>(`/expenses/${id}/`, { method: "DELETE" });
  },

  // -------------------------------------------------------------- summary
  summary(month: string): Promise<Summary> {
    return request<Summary>(`/summary/${toQuery({ month })}`);
  },
};
