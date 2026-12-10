import type { ReactNode } from "react";

/** Centred card used by the login and register screens. */
export default function AuthLayout({
  title,
  subtitle,
  children,
  footer,
}: {
  title: string;
  subtitle: string;
  children: ReactNode;
  footer?: ReactNode;
}) {
  return (
    <div className="flex min-h-screen items-center justify-center px-4 py-10">
      <div className="w-full max-w-sm">
        <div className="mb-7 text-center">
          <div
            aria-hidden
            className="mx-auto mb-4 flex h-12 w-12 items-center justify-center rounded-2xl border border-neon-cyan/30 bg-neon-cyan/10 text-2xl shadow-[0_0_35px_-12px_rgba(34,211,238,0.9)]"
          >
            💰
          </div>
          <h1 className="text-2xl font-semibold tracking-tight text-slate-50">
            {title}
          </h1>
          <p className="mt-1.5 text-sm text-slate-400">{subtitle}</p>
        </div>

        <div className="rounded-2xl border border-white/10 bg-ink-900/70 p-6 shadow-[0_0_70px_-30px_rgba(34,211,238,0.55)] backdrop-blur-sm">
          {children}
        </div>

        {footer ? (
          <div className="mt-4 text-center text-sm text-slate-400">{footer}</div>
        ) : null}
      </div>
    </div>
  );
}
