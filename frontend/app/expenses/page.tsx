"use client";

import { useEffect, useState, type FormEvent } from "react";

import AppShell from "@/components/AppShell";
import ConfirmDialog from "@/components/ConfirmDialog";
import ExpenseForm from "@/components/ExpenseForm";
import MonthSelector from "@/components/MonthSelector";
import RequireAuth from "@/components/RequireAuth";
import { ApiError, api } from "@/lib/api";
import {
  currentMonth,
  formatDayLabel,
  formatMoneyWithCurrency,
  monthLabel,
} from "@/lib/format";
import type { Category, Expense, Paginated } from "@/lib/types";

/** Mirrors PAGE_SIZE in backend/config/settings.py. */
const PAGE_SIZE = 20;

const filterControl =
  "rounded-xl border border-white/10 bg-ink-950/70 px-3 py-1.5 text-sm text-slate-200 outline-none transition focus:border-neon-cyan/60 focus:ring-2 focus:ring-neon-cyan/15";

function ExpensesScreen() {
  const [maxMonth] = useState(currentMonth);
  const [month, setMonth] = useState(currentMonth);
  const [categoryId, setCategoryId] = useState("");
  const [searchInput, setSearchInput] = useState("");
  const [search, setSearch] = useState("");
  const [page, setPage] = useState(1);
  // Bumped after a create/edit/delete to force a refetch.
  const [refresh, setRefresh] = useState(0);

  const [categories, setCategories] = useState<Category[]>([]);
  const [categoriesError, setCategoriesError] = useState<string | null>(null);

  // Result is keyed by the request it belongs to, so `loading` is derived and
  // the effect never calls setState synchronously.
  const requestKey = `${month}|${categoryId}|${search}|${page}|${refresh}`;
  const [result, setResult] = useState<{
    key: string;
    data: Paginated<Expense> | null;
    error: string | null;
  }>({ key: "", data: null, error: null });

  const [formFor, setFormFor] = useState<{ initial: Expense | null } | null>(null);
  const [deleteTarget, setDeleteTarget] = useState<Expense | null>(null);
  const [deleting, setDeleting] = useState(false);
  const [deleteError, setDeleteError] = useState<string | null>(null);

  useEffect(() => {
    api
      .allCategories()
      .then((list) => setCategories(list))
      .catch((caught) => {
        setCategoriesError(
          caught instanceof ApiError
            ? `Could not load your categories: ${caught.message}`
            : "Could not load your categories.",
        );
      });
  }, []);

  useEffect(() => {
    let active = true;

    api
      .expenses({
        month,
        page,
        category: categoryId ? Number(categoryId) : undefined,
        search: search || undefined,
      })
      .then((data) => {
        if (active) setResult({ key: requestKey, data, error: null });
      })
      .catch((caught) => {
        if (!active) return;
        setResult({
          key: requestKey,
          data: null,
          error:
            caught instanceof ApiError
              ? caught.message
              : "Could not load your expenses.",
        });
      });

    return () => {
      active = false;
    };
  }, [requestKey, month, page, categoryId, search]);

  const isCurrent = result.key === requestKey;
  const data = isCurrent ? result.data : null;
  const error = isCurrent ? result.error : null;
  const loading = !data && !error;

  function applyFilter(update: () => void) {
    update();
    setPage(1);
  }

  async function handleDelete() {
    if (!deleteTarget) return;
    setDeleting(true);
    setDeleteError(null);
    try {
      await api.deleteExpense(deleteTarget.id);
      setDeleteTarget(null);
      // Removing the only row of the last page would request a page that
      // no longer exists (DRF answers 404 "Invalid page"), so step back.
      if (data?.results.length === 1 && page > 1) setPage((value) => value - 1);
      setRefresh((value) => value + 1);
    } catch (caught) {
      setDeleteError(
        caught instanceof ApiError ? caught.message : "Could not delete the expense.",
      );
    } finally {
      setDeleting(false);
    }
  }

  const totalPages = data ? Math.max(1, Math.ceil(data.count / PAGE_SIZE)) : 1;

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-end justify-between gap-3">
        <div>
          <h1 className="text-2xl font-semibold tracking-tight text-slate-50">
            Expenses
          </h1>
          <p className="mt-1 text-sm text-slate-400">
            {monthLabel(month)}
            {data ? ` · ${data.count} ${data.count === 1 ? "entry" : "entries"}` : ""}
          </p>
        </div>

        <button
          type="button"
          onClick={() => setFormFor({ initial: null })}
          disabled={categories.length === 0}
          className="rounded-xl bg-neon-cyan px-4 py-2 text-sm font-semibold text-ink-950 shadow-[0_0_30px_-10px_rgba(34,211,238,0.9)] transition hover:bg-cyan-300 disabled:bg-neon-cyan/20 disabled:text-neon-cyan/70 disabled:shadow-none"
        >
          + Add expense
        </button>
      </div>

      {/* Filters: month, category, text search. */}
      <div className="flex flex-wrap items-center gap-3">
        <MonthSelector
          month={month}
          maxMonth={maxMonth}
          onChange={(next) => applyFilter(() => setMonth(next))}
        />

        <select
          value={categoryId}
          onChange={(event) => applyFilter(() => setCategoryId(event.target.value))}
          className={filterControl}
          aria-label="Filter by category"
        >
          <option value="">All categories</option>
          {categories.map((category) => (
            <option key={category.id} value={category.id}>
              {category.icon} {category.name}
            </option>
          ))}
        </select>

        <form
          onSubmit={(event: FormEvent<HTMLFormElement>) => {
            event.preventDefault();
            applyFilter(() => setSearch(searchInput.trim()));
          }}
          className="flex items-center gap-2"
        >
          <input
            value={searchInput}
            onChange={(event) => setSearchInput(event.target.value)}
            placeholder="Search notes or category…"
            className={`${filterControl} w-52`}
            aria-label="Search expenses"
          />
          <button
            type="submit"
            className="rounded-xl border border-white/15 px-3 py-1.5 text-sm font-medium text-slate-300 transition hover:border-neon-cyan/40 hover:text-neon-cyan"
          >
            Search
          </button>
          {search ? (
            <button
              type="button"
              onClick={() =>
                applyFilter(() => {
                  setSearch("");
                  setSearchInput("");
                })
              }
              className="text-xs text-slate-400 hover:text-slate-200"
            >
              Clear
            </button>
          ) : null}
        </form>
      </div>

      {categoriesError ? (
        <div
          role="alert"
          className="rounded-2xl border border-amber-400/30 bg-amber-500/10 px-4 py-3 text-sm text-amber-200"
        >
          {categoriesError}
        </div>
      ) : null}

      {error ? (
        <div
          role="alert"
          className="rounded-2xl border border-rose-400/30 bg-rose-500/10 px-4 py-3 text-sm text-rose-200"
        >
          {error}
        </div>
      ) : null}

      <div className="overflow-hidden rounded-2xl border border-white/10 bg-ink-900/60 backdrop-blur-sm">
        {loading ? (
          <div className="space-y-2 p-4">
            {[0, 1, 2, 3, 4].map((index) => (
              <div key={index} className="h-10 animate-pulse rounded-lg bg-white/[0.04]" />
            ))}
          </div>
        ) : data && data.results.length > 0 ? (
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead className="border-b border-white/10 text-left text-[11px] uppercase tracking-wider text-slate-400">
                <tr>
                  <th scope="col" className="px-4 py-3 font-medium">Date</th>
                  <th scope="col" className="px-4 py-3 font-medium">Category</th>
                  <th scope="col" className="px-4 py-3 font-medium">Note</th>
                  <th scope="col" className="px-4 py-3 text-right font-medium">Amount</th>
                  <th scope="col" className="px-4 py-3 text-right font-medium">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-white/5">
                {data.results.map((expense) => (
                  <tr key={expense.id} className="transition hover:bg-white/[0.03]">
                    <td className="whitespace-nowrap px-4 py-3 text-slate-400">
                      {formatDayLabel(expense.date)}
                    </td>
                    <td className="whitespace-nowrap px-4 py-3">
                      <span
                        className="inline-flex items-center gap-1.5 rounded-full border px-2 py-0.5 text-xs text-slate-300"
                        style={{ borderColor: `${expense.category_color}55` }}
                      >
                        <span
                          aria-hidden
                          className="h-1.5 w-1.5 rounded-full"
                          style={{ backgroundColor: expense.category_color }}
                        />
                        {expense.category_name}
                      </span>
                    </td>
                    <td className="px-4 py-3 text-slate-300">
                      {expense.note || <span className="text-slate-500">—</span>}
                    </td>
                    <td className="whitespace-nowrap px-4 py-3 text-right font-medium tabular-nums text-slate-100">
                      {formatMoneyWithCurrency(Number(expense.amount))}
                    </td>
                    <td className="whitespace-nowrap px-4 py-3 text-right">
                      <button
                        type="button"
                        aria-label={`Edit ${expense.category_name} expense of ${expense.amount} on ${expense.date}`}
                        onClick={() => setFormFor({ initial: expense })}
                        className="rounded-lg px-2 py-1 text-xs font-medium text-slate-300 transition hover:bg-white/10 hover:text-neon-cyan"
                      >
                        Edit
                      </button>
                      <button
                        type="button"
                        aria-label={`Delete ${expense.category_name} expense of ${expense.amount} on ${expense.date}`}
                        onClick={() => {
                          setDeleteError(null);
                          setDeleteTarget(expense);
                        }}
                        className="rounded-lg px-2 py-1 text-xs font-medium text-slate-400 transition hover:bg-rose-500/10 hover:text-rose-300"
                      >
                        Delete
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : data ? (
          <div className="px-4 py-12 text-center">
            <p className="text-sm font-medium text-slate-200">
              {search || categoryId
                ? "No expenses match these filters."
                : `Nothing recorded in ${monthLabel(month)}.`}
            </p>
            <p className="mt-1 text-sm text-slate-400">
              {search || categoryId
                ? "Try clearing the filters or picking another month."
                : "Add your first expense to see it here."}
            </p>
            <button
              type="button"
              onClick={() => setFormFor({ initial: null })}
              disabled={categories.length === 0}
              className="mt-4 rounded-xl bg-neon-cyan px-4 py-2 text-sm font-semibold text-ink-950 transition hover:bg-cyan-300 disabled:bg-neon-cyan/20 disabled:text-neon-cyan/70"
            >
              + Add expense
            </button>
          </div>
        ) : null}

        {data && data.results.length > 0 ? (
          <div className="flex flex-wrap items-center justify-between gap-2 border-t border-white/10 px-4 py-3 text-xs text-slate-400">
            <span>
              Page {page} of {totalPages}
            </span>
            <div className="flex gap-2">
              <button
                type="button"
                disabled={!data.previous}
                onClick={() => setPage((value) => Math.max(1, value - 1))}
                className="rounded-lg border border-white/10 px-3 py-1 font-medium text-slate-300 transition hover:border-neon-cyan/40 hover:text-neon-cyan disabled:cursor-not-allowed disabled:opacity-30"
              >
                Previous
              </button>
              <button
                type="button"
                disabled={!data.next}
                onClick={() => setPage((value) => value + 1)}
                className="rounded-lg border border-white/10 px-3 py-1 font-medium text-slate-300 transition hover:border-neon-cyan/40 hover:text-neon-cyan disabled:cursor-not-allowed disabled:opacity-30"
              >
                Next
              </button>
            </div>
          </div>
        ) : null}
      </div>

      {formFor ? (
        <ExpenseForm
          categories={categories}
          initial={formFor.initial}
          onClose={() => setFormFor(null)}
          onSaved={(saved) => {
            setFormFor(null);
            // Follow the expense to its month and clear the filters, so a
            // back-dated entry cannot stay hidden behind them.
            setMonth(saved.date.slice(0, 7));
            setCategoryId("");
            setSearch("");
            setSearchInput("");
            setPage(1);
            setRefresh((value) => value + 1);
          }}
        />
      ) : null}

      {deleteTarget ? (
        <ConfirmDialog
          title="Delete this expense?"
          message={`${formatMoneyWithCurrency(Number(deleteTarget.amount))} · ${
            deleteTarget.category_name
          }${deleteTarget.note ? ` · ${deleteTarget.note}` : ""}`}
          busy={deleting}
          error={deleteError}
          onConfirm={handleDelete}
          onCancel={() => setDeleteTarget(null)}
        />
      ) : null}
    </div>
  );
}

export default function ExpensesPage() {
  return (
    <RequireAuth>
      <AppShell>
        <ExpensesScreen />
      </AppShell>
    </RequireAuth>
  );
}
