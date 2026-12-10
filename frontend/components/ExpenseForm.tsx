"use client";

import { useEffect, useState, type FormEvent } from "react";

import { ApiError, api } from "@/lib/api";
import { CURRENCY, todayIso } from "@/lib/format";
import type { Category, Expense } from "@/lib/types";

const controlClass =
  "w-full rounded-xl border border-white/10 bg-ink-950/70 px-3 py-2 text-sm text-slate-100 outline-none transition placeholder:text-slate-500 focus:border-neon-cyan/60 focus:ring-2 focus:ring-neon-cyan/15";

/** Amount as typed by a human: up to 8 digits, at most 2 decimals. */
const AMOUNT_PATTERN = /^\d{1,8}(\.\d{1,2})?$/;

/**
 * Create/edit dialog for one expense.
 *
 * The same component does both jobs: passing `initial` switches it from POST
 * to PUT. Values are validated locally first (instant feedback), then the API
 * is the authority — its field errors replace the local ones.
 */
export default function ExpenseForm({
  categories,
  initial,
  onClose,
  onSaved,
}: {
  categories: Category[];
  /** null = create a new expense. */
  initial: Expense | null;
  onClose: () => void;
  /** Receives the saved row so the list can follow it to the right month. */
  onSaved: (expense: Expense) => void;
}) {
  const [amount, setAmount] = useState(initial?.amount ?? "");
  const [categoryId, setCategoryId] = useState(
    initial ? String(initial.category) : String(categories[0]?.id ?? ""),
  );
  const [date, setDate] = useState(initial?.date ?? todayIso());
  const [note, setNote] = useState(initial?.note ?? "");
  const [errors, setErrors] = useState<Record<string, string>>({});
  const [formError, setFormError] = useState<string | null>(null);
  const [saving, setSaving] = useState(false);
  const today = todayIso();

  // Escape closes the dialog, but never in the middle of a save: that would
  // look like a cancel while the request still lands.
  useEffect(() => {
    function onKeyDown(event: KeyboardEvent) {
      if (event.key === "Escape" && !saving) onClose();
    }
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [onClose, saving]);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setErrors({});
    setFormError(null);

    const trimmed = amount.trim();
    const nextErrors: Record<string, string> = {};
    if (!trimmed) nextErrors.amount = "Enter an amount.";
    else if (!AMOUNT_PATTERN.test(trimmed))
      nextErrors.amount = "Use a number like 42 or 42.50 (max 2 decimals).";
    else if (Number(trimmed) <= 0) nextErrors.amount = "Amount must be greater than 0.";
    if (!categoryId) nextErrors.category = "Pick a category.";
    if (!date) nextErrors.date = "Pick a date.";
    else if (date > today) nextErrors.date = "A date in the future cannot be recorded.";

    if (Object.keys(nextErrors).length > 0) {
      setErrors(nextErrors);
      return;
    }

    setSaving(true);
    try {
      // The amount is sent exactly as typed — no float rounding in between.
      const payload = {
        category: Number(categoryId),
        amount: trimmed,
        date,
        note: note.trim(),
      };
      const saved = initial
        ? await api.updateExpense(initial.id, payload)
        : await api.createExpense(payload);
      onSaved(saved);
    } catch (caught) {
      if (caught instanceof ApiError) {
        setFormError(caught.message);
        setErrors(caught.fields);
      } else {
        setFormError("Could not save the expense.");
      }
      setSaving(false);
    }
  }

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-ink-950/80 p-4 backdrop-blur-sm"
      role="dialog"
      aria-modal="true"
      aria-labelledby="expense-form-title"
      onClick={saving ? undefined : onClose}
    >
      <div
        className="w-full max-w-md rounded-2xl border border-white/10 bg-ink-900 p-6 shadow-[0_0_80px_-30px_rgba(34,211,238,0.7)]"
        onClick={(event) => event.stopPropagation()}
      >
        <h2 id="expense-form-title" className="text-lg font-semibold text-slate-100">
          {initial ? "Edit expense" : "New expense"}
        </h2>
        <p className="mt-1 text-sm text-slate-400">
          {initial ? "Change any field, then save." : "How much, on what, and when."}
        </p>

        <form onSubmit={handleSubmit} className="mt-5 space-y-4" noValidate>
          <div>
            <label
              htmlFor="expense-amount"
              className="mb-1.5 block text-sm font-medium text-slate-300"
            >
              Amount ({CURRENCY})
            </label>
            <input
              id="expense-amount"
              name="amount"
              inputMode="decimal"
              placeholder="0.00"
              autoFocus
              value={amount}
              onChange={(event) => setAmount(event.target.value)}
              aria-invalid={errors.amount ? true : undefined}
              aria-describedby={errors.amount ? "expense-amount-error" : undefined}
              className={`${controlClass} ${errors.amount ? "border-rose-400/60" : ""}`}
            />
            {errors.amount ? (
              <span
                id="expense-amount-error"
                className="mt-1.5 block text-xs text-rose-300"
              >
                {errors.amount}
              </span>
            ) : null}
          </div>

          <div>
            <label
              htmlFor="expense-category"
              className="mb-1.5 block text-sm font-medium text-slate-300"
            >
              Category
            </label>
            <select
              id="expense-category"
              name="category"
              value={categoryId}
              onChange={(event) => setCategoryId(event.target.value)}
              aria-invalid={errors.category ? true : undefined}
              aria-describedby={errors.category ? "expense-category-error" : undefined}
              className={`${controlClass} ${errors.category ? "border-rose-400/60" : ""}`}
            >
              {categories.map((category) => (
                <option key={category.id} value={category.id}>
                  {category.icon} {category.name}
                </option>
              ))}
            </select>
            {errors.category ? (
              <span
                id="expense-category-error"
                className="mt-1.5 block text-xs text-rose-300"
              >
                {errors.category}
              </span>
            ) : null}
          </div>

          <div>
            <label
              htmlFor="expense-date"
              className="mb-1.5 block text-sm font-medium text-slate-300"
            >
              Date
            </label>
            <input
              id="expense-date"
              name="date"
              type="date"
              max={today}
              value={date}
              onChange={(event) => setDate(event.target.value)}
              aria-invalid={errors.date ? true : undefined}
              aria-describedby={errors.date ? "expense-date-error" : undefined}
              className={`${controlClass} ${errors.date ? "border-rose-400/60" : ""}`}
            />
            {errors.date ? (
              <span id="expense-date-error" className="mt-1.5 block text-xs text-rose-300">
                {errors.date}
              </span>
            ) : null}
          </div>

          <div>
            <label
              htmlFor="expense-note"
              className="mb-1.5 block text-sm font-medium text-slate-300"
            >
              Note (optional)
            </label>
            <input
              id="expense-note"
              name="note"
              placeholder="lunch with the team"
              maxLength={200}
              value={note}
              onChange={(event) => setNote(event.target.value)}
              className={`${controlClass} ${errors.note ? "border-rose-400/60" : ""}`}
            />
            {errors.note ? (
              <span className="mt-1.5 block text-xs text-rose-300">{errors.note}</span>
            ) : null}
          </div>

          {formError ? (
            <p
              role="alert"
              className="rounded-xl border border-rose-400/30 bg-rose-500/10 px-3 py-2 text-sm text-rose-200"
            >
              {formError}
            </p>
          ) : null}

          <div className="flex justify-end gap-2 pt-1">
            <button
              type="button"
              onClick={onClose}
              disabled={saving}
              className="rounded-lg border border-white/15 px-3 py-2 text-sm font-medium text-slate-300 transition hover:bg-white/5 disabled:opacity-50"
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={saving}
              className="rounded-lg bg-neon-cyan px-4 py-2 text-sm font-semibold text-ink-950 shadow-[0_0_30px_-10px_rgba(34,211,238,0.9)] transition hover:bg-cyan-300 disabled:bg-neon-cyan/20 disabled:text-neon-cyan/70 disabled:shadow-none"
            >
              {saving ? "Saving…" : initial ? "Save changes" : "Add expense"}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
