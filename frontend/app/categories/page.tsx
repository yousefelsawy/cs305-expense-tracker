"use client";

import { useEffect, useState } from "react";

import AppShell from "@/components/AppShell";
import CategoryForm from "@/components/CategoryForm";
import ConfirmDialog from "@/components/ConfirmDialog";
import RequireAuth from "@/components/RequireAuth";
import { ApiError, api } from "@/lib/api";
import type { Category } from "@/lib/types";


function CategoriesScreen() {
  const [categories, setCategories] = useState<Category[] | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [refresh, setRefresh] = useState(0);

  const [formFor, setFormFor] = useState<{ initial: Category | null } | null>(null);
  const [deleteTarget, setDeleteTarget] = useState<Category | null>(null);
  const [deleting, setDeleting] = useState(false);
  const [deleteError, setDeleteError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;

    api.allCategories()
      .then((list) => {
        if (active) {
          setCategories(list);
          setError(null);
        }
      })
      .catch((caught) => {
        if (!active) return;
        setError(
          caught instanceof ApiError
            ? caught.message
            : "Could not load your categories.",
        );
      });

    return () => {
      active = false;
    };
  }, [refresh]);

  async function handleDelete() {
    if (!deleteTarget) return;
    setDeleting(true);
    setDeleteError(null);
    try {
      await api.deleteCategory(deleteTarget.id);
      setDeleteTarget(null);
      setRefresh((value) => value + 1);
    } catch (caught) {
      // The API refuses to delete a category that still has expenses (PROTECT).
      setDeleteError(
        caught instanceof ApiError
          ? caught.message
          : "Could not delete the category.",
      );
      // The count in the dialog can be stale if expenses were added elsewhere.
      setRefresh((value) => value + 1);
    } finally {
      setDeleting(false);
    }
  }

  const loading = categories === null && !error;

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-end justify-between gap-3">
        <div>
          <h1 className="text-2xl font-semibold tracking-tight text-slate-50">
            Categories
          </h1>
          <p className="mt-1 text-sm text-slate-400">
            {categories
              ? `${categories.length} ${categories.length === 1 ? "category" : "categories"} · the colour and icon drive the dashboard charts`
              : "Colour and icon drive the dashboard charts"}
          </p>
        </div>

        <button
          type="button"
          onClick={() => setFormFor({ initial: null })}
          className="rounded-xl bg-neon-cyan px-4 py-2 text-sm font-semibold text-ink-950 shadow-[0_0_30px_-10px_rgba(34,211,238,0.9)] transition hover:bg-cyan-300"
        >
          + New category
        </button>
      </div>

      {error ? (
        <div
          role="alert"
          className="rounded-2xl border border-rose-400/30 bg-rose-500/10 px-4 py-3 text-sm text-rose-200"
        >
          {error}
        </div>
      ) : null}

      {loading ? (
        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
          {[0, 1, 2, 3, 4, 5].map((index) => (
            <div
              key={index}
              className="h-20 animate-pulse rounded-2xl border border-white/5 bg-white/[0.04]"
            />
          ))}
        </div>
      ) : categories && categories.length > 0 ? (
        <ul className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
          {categories.map((category) => (
            <li
              key={category.id}
              className="flex items-center justify-between gap-3 rounded-2xl border border-white/10 bg-ink-900/60 p-4 backdrop-blur-sm"
            >
              <div className="flex min-w-0 items-center gap-3">
                <span
                  aria-hidden
                  className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl text-lg"
                  style={{
                    backgroundColor: `${category.color}1f`,
                    border: `1px solid ${category.color}66`,
                  }}
                >
                  {category.icon}
                </span>
                <div className="min-w-0">
                  <p className="truncate font-medium text-slate-100">
                    {category.name}
                  </p>
                  <p className="text-xs text-slate-500">
                    {category.expense_count}{" "}
                    {category.expense_count === 1 ? "expense" : "expenses"}
                  </p>
                </div>
              </div>

              <div className="flex shrink-0 gap-1">
                <button
                  type="button"
                  aria-label={`Edit ${category.name}`}
                  onClick={() => setFormFor({ initial: category })}
                  className="rounded-lg px-2 py-1 text-xs font-medium text-slate-300 transition hover:bg-white/10 hover:text-neon-cyan"
                >
                  Edit
                </button>
                <button
                  type="button"
                  aria-label={`Delete ${category.name}`}
                  onClick={() => {
                    setDeleteError(null);
                    setDeleteTarget(category);
                  }}
                  className="rounded-lg px-2 py-1 text-xs font-medium text-slate-400 transition hover:bg-rose-500/10 hover:text-rose-300"
                >
                  Delete
                </button>
              </div>
            </li>
          ))}
        </ul>
      ) : categories ? (
        <div className="rounded-2xl border border-dashed border-white/15 bg-ink-900/40 px-4 py-12 text-center">
          <p className="text-sm font-medium text-slate-200">No categories yet.</p>
          <p className="mt-1 text-sm text-slate-400">
            Create one to start recording expenses against it.
          </p>
        </div>
      ) : null}

      {formFor ? (
        <CategoryForm
          key={formFor.initial?.id ?? "new"}
          initial={formFor.initial}
          onClose={() => setFormFor(null)}
          onSaved={() => {
            setFormFor(null);
            setRefresh((value) => value + 1);
          }}
        />
      ) : null}

      {deleteTarget ? (
        <ConfirmDialog
          title={`Delete “${deleteTarget.name}”?`}
          message={
            deleteTarget.expense_count > 0
              ? `It still has ${deleteTarget.expense_count} ${
                  deleteTarget.expense_count === 1 ? "expense" : "expenses"
                }. Move or delete those first — the database refuses to drop a category that is in use.`
              : "This category has no expenses, so nothing else is affected."
          }
          confirmDisabled={deleteTarget.expense_count > 0}
          busy={deleting}
          error={deleteError}
          onConfirm={handleDelete}
          onCancel={() => setDeleteTarget(null)}
        />
      ) : null}
    </div>
  );
}

export default function CategoriesPage() {
  return (
    <RequireAuth>
      <AppShell>
        <CategoriesScreen />
      </AppShell>
    </RequireAuth>
  );
}
