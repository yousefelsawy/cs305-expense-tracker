/** Shapes returned by the Django REST API. Keep in sync with `backend/expenses/serializers.py`. */

export type User = {
  id: number;
  username: string;
  email: string;
};

export type AuthResponse = {
  token: string;
  user?: User;
};

export type Category = {
  id: number;
  name: string;
  /** Hex colour, e.g. "#f97316" — used by charts. */
  color: string;
  /** A single emoji, e.g. "🍔". */
  icon: string;
  expense_count: number;
  created_at: string;
};

export type Expense = {
  id: number;
  category: number;
  category_name: string;
  category_color: string;
  /** DRF serialises Decimal as a string to avoid float rounding: "12.50". */
  amount: string;
  /** ISO date: "2026-12-01". */
  date: string;
  note: string;
  created_at: string;
};

export type ExpenseInput = {
  category: number;
  amount: string;
  date: string;
  note?: string;
};

export type Paginated<T> = {
  count: number;
  next: string | null;
  previous: string | null;
  results: T[];
};

export type SummaryCategory = {
  id: number;
  name: string;
  color: string;
  icon: string;
  total: number;
  share: number;
};

export type SummaryDay = { date: string; total: number };
export type SummaryTrend = { month: string; total: number };

export type Summary = {
  month: string;
  total: number;
  count: number;
  average: number;
  by_category: SummaryCategory[];
  by_day: SummaryDay[];
  trend: SummaryTrend[];
};
