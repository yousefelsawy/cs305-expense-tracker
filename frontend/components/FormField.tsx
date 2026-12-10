"use client";

import { useId, type InputHTMLAttributes } from "react";

/**
 * Label + input + inline error, so every form field looks and behaves the
 * same. `error` comes from the API's field validation (see lib/api.ts).
 *
 * The label is linked with htmlFor and the error with aria-describedby, so a
 * screen reader announces "Password, error: Use at least 8 characters"
 * instead of treating the error text as the field's name.
 */
export default function FormField({
  label,
  error,
  ...inputProps
}: { label: string; error?: string } & InputHTMLAttributes<HTMLInputElement>) {
  const id = useId();
  const errorId = `${id}-error`;

  return (
    <div>
      <label
        htmlFor={id}
        className="mb-1.5 block text-sm font-medium text-slate-300"
      >
        {label}
      </label>
      <input
        id={id}
        {...inputProps}
        aria-invalid={error ? true : undefined}
        aria-describedby={error ? errorId : undefined}
        className={`w-full rounded-xl border bg-ink-950/70 px-3 py-2 text-sm text-slate-100 outline-none transition placeholder:text-slate-500 focus:ring-2 ${
          error
            ? "border-rose-400/60 focus:border-rose-400 focus:ring-rose-400/20"
            : "border-white/10 focus:border-neon-cyan/60 focus:ring-neon-cyan/15"
        }`}
      />
      {error ? (
        <span
          id={errorId}
          role="alert"
          className="mt-1.5 block text-xs text-rose-300"
        >
          {error}
        </span>
      ) : null}
    </div>
  );
}
