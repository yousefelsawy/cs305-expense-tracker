"use client";

import { useEffect, useState, type FormEvent } from "react";

import { ApiError, api } from "@/lib/api";
import type { Category } from "@/lib/types";

// No width here: each field sets its own, otherwise a width inside this string
// would fight `w-16` / `w-28` depending on stylesheet order.
const inputBase =
  "rounded-xl border border-white/10 bg-ink-950/70 px-3 py-2 text-sm text-slate-100 outline-none transition placeholder:text-slate-500 focus:border-neon-cyan/60 focus:ring-2 focus:ring-neon-cyan/15";

/** A few sensible choices — the hex field and picker allow anything else. */
const PALETTE = [
  "#f97316",
  "#22c55e",
  "#0ea5e9",
  "#6366f1",
  "#ec4899",
  "#14b8a6",
  "#eab308",
  "#a78bfa",
];

const ICON_CHOICES = [
  "🍔",
  "🛒",
  "🚗",
  "🏠",
  "🎬",
  "💊",
  "✈️",
  "🎁",
  "📚",
  "💡",
  "☕",
  "🐾",
];

const HEX_PATTERN = /^#[0-9a-fA-F]{6}$/;

/** Create/edit dialog for a category: name, colour, emoji. */
export default function CategoryForm({
  initial,
  onClose,
  onSaved,
}: {
  initial: Category | null;
  onClose: () => void;
  onSaved: (category: Category) => void;
}) {
  const [name, setName] = useState(initial?.name ?? "");
  const [color, setColor] = useState(initial?.color ?? PALETTE[3]);
  const [icon, setIcon] = useState(initial?.icon ?? "💸");
  const [errors, setErrors] = useState<Record<string, string>>({});
  const [formError, setFormError] = useState<string | null>(null);
  const [saving, setSaving] = useState(false);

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

    const trimmedName = name.trim();
    const nextErrors: Record<string, string> = {};
    if (!trimmedName) nextErrors.name = "Give the category a name.";
    if (!HEX_PATTERN.test(color)) nextErrors.color = "Use a hex colour like #22d3ee.";

    if (Object.keys(nextErrors).length > 0) {
      setErrors(nextErrors);
      return;
    }

    setSaving(true);
    try {
      const payload = { name: trimmedName, color, icon: icon.trim() || "💸" };
      const saved = initial
        ? await api.updateCategory(initial.id, payload)
        : await api.createCategory(payload);
      onSaved(saved);
    } catch (caught) {
      if (caught instanceof ApiError) {
        setFormError(caught.message);
        setErrors(caught.fields);
      } else {
        setFormError("Could not save the category.");
      }
      setSaving(false);
    }
  }

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-ink-950/80 p-4 backdrop-blur-sm"
      role="dialog"
      aria-modal="true"
      aria-labelledby="category-form-title"
      onClick={saving ? undefined : onClose}
    >
      <div
        className="w-full max-w-md rounded-2xl border border-white/10 bg-ink-900 p-6 shadow-[0_0_80px_-30px_rgba(34,211,238,0.7)]"
        onClick={(event) => event.stopPropagation()}
      >
        <h2 id="category-form-title" className="text-lg font-semibold text-slate-100">
          {initial ? "Edit category" : "New category"}
        </h2>
        <p className="mt-1 text-sm text-slate-400">
          The colour and icon are what the dashboard charts use.
        </p>

        <form onSubmit={handleSubmit} className="mt-5 space-y-4" noValidate>
          <div>
            <label
              htmlFor="category-name"
              className="mb-1.5 block text-sm font-medium text-slate-300"
            >
              Name
            </label>
            <input
              id="category-name"
              name="name"
              placeholder="Coffee"
              autoFocus
              maxLength={50}
              value={name}
              onChange={(event) => setName(event.target.value)}
              aria-invalid={errors.name ? true : undefined}
              aria-describedby={errors.name ? "category-name-error" : undefined}
              className={`${inputBase} w-full ${errors.name ? "border-rose-400/60" : ""}`}
            />
            {errors.name ? (
              <span id="category-name-error" className="mt-1.5 block text-xs text-rose-300">
                {errors.name}
              </span>
            ) : null}
          </div>

          <fieldset>
            <legend className="mb-1.5 block text-sm font-medium text-slate-300">
              Colour
            </legend>
            <div className="flex flex-wrap items-center gap-2">
              <input
                type="color"
                aria-label="Pick a colour"
                value={HEX_PATTERN.test(color) ? color : "#6366f1"}
                onChange={(event) => setColor(event.target.value)}
                className="h-9 w-12 cursor-pointer rounded-lg border border-white/10 bg-transparent"
              />
              <input
                name="color"
                id="category-color"
                aria-label="Colour hex value"
                aria-invalid={errors.color ? true : undefined}
                aria-describedby={errors.color ? "category-color-error" : undefined}
                value={color}
                onChange={(event) => setColor(event.target.value)}
                className={`${inputBase} w-28 font-mono text-xs ${
                  errors.color ? "border-rose-400/60" : ""
                }`}
              />
            </div>
            <div className="mt-2 flex flex-wrap gap-1.5">
              {PALETTE.map((swatch) => (
                <button
                  key={swatch}
                  type="button"
                  aria-label={`Use ${swatch}`}
                  aria-pressed={color === swatch}
                  onClick={() => setColor(swatch)}
                  className={`h-6 w-6 rounded-full border transition ${
                    color === swatch
                      ? "border-white/80 ring-2 ring-white/30"
                      : "border-white/20 hover:border-white/40"
                  }`}
                  style={{ backgroundColor: swatch }}
                />
              ))}
            </div>
            {errors.color ? (
              <span
                id="category-color-error"
                className="mt-1.5 block text-xs text-rose-300"
              >
                {errors.color}
              </span>
            ) : null}
          </fieldset>

          <div>
            <label
              htmlFor="category-icon"
              className="mb-1.5 block text-sm font-medium text-slate-300"
            >
              Icon
            </label>
            <div className="flex flex-wrap items-center gap-1.5">
              {ICON_CHOICES.map((choice) => (
                <button
                  key={choice}
                  type="button"
                  aria-label={`Use ${choice}`}
                  aria-pressed={icon === choice}
                  onClick={() => setIcon(choice)}
                  className={`h-8 w-8 rounded-lg border text-base transition ${
                    icon === choice
                      ? "border-neon-cyan/60 bg-neon-cyan/10"
                      : "border-white/10 hover:border-white/25"
                  }`}
                >
                  {choice}
                </button>
              ))}
              <input
                id="category-icon"
                name="icon"
                aria-label="Icon"
                maxLength={8}
                value={icon}
                onChange={(event) => setIcon(event.target.value)}
                className={`${inputBase} w-16 text-center`}
              />
            </div>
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
              {saving ? "Saving…" : initial ? "Save changes" : "Create category"}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
