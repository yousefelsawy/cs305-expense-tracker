/** Small formatting helpers shared by the dashboard screens. */

/** Money as "1,234.56" (no symbol) — the currency is a single constant below. */
export const CURRENCY = "EGP";

export function formatMoney(value: number): string {
  return value.toLocaleString("en-US", {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  });
}

export function formatMoneyWithCurrency(value: number): string {
  return `${formatMoney(value)} ${CURRENCY}`;
}

/** "2026-12" for the browser's local date. */
export function currentMonth(): string {
  const now = new Date();
  return `${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, "0")}`;
}

/** "2026-12" -> "December 2026". */
export function monthLabel(month: string): string {
  const [year, monthNumber] = month.split("-").map(Number);
  return new Date(year, monthNumber - 1, 1).toLocaleDateString("en-US", {
    month: "long",
    year: "numeric",
  });
}
