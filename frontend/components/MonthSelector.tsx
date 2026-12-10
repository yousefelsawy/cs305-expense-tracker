"use client";

import { monthLabel, shiftMonth } from "@/lib/format";

/**
 * Month stepper for the dashboard.
 *
 * Months are "YYYY-MM" strings, which compare correctly as text, so
 * `month < maxMonth` is a valid "can I go forward?" test.
 */
export default function MonthSelector({
  month,
  maxMonth,
  onChange,
}: {
  month: string;
  /** Never navigate past this (usually the current month). */
  maxMonth: string;
  onChange: (month: string) => void;
}) {
  const canGoForward = month < maxMonth;

  const buttonClass =
    "flex h-8 w-8 items-center justify-center rounded-lg border border-white/10 text-slate-300 transition hover:border-neon-cyan/40 hover:text-neon-cyan disabled:cursor-not-allowed disabled:opacity-30 disabled:hover:border-white/10 disabled:hover:text-slate-300";

  return (
    <div className="flex items-center gap-2">
      <button
        type="button"
        aria-label="Previous month"
        className={buttonClass}
        onClick={() => onChange(shiftMonth(month, -1))}
      >
        ←
      </button>

      <span
        aria-live="polite"
        className="min-w-40 text-center text-sm font-medium text-slate-200"
      >
        {monthLabel(month)}
      </span>

      <button
        type="button"
        aria-label="Next month"
        className={buttonClass}
        disabled={!canGoForward}
        onClick={() => onChange(shiftMonth(month, 1))}
      >
        →
      </button>

      {month !== maxMonth ? (
        <button
          type="button"
          className="ml-1 rounded-lg px-2 py-1 text-xs font-medium text-neon-cyan hover:text-cyan-200"
          onClick={() => onChange(maxMonth)}
        >
          This month
        </button>
      ) : null}
    </div>
  );
}
