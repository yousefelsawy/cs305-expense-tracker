"use client";

/**
 * Route-level error boundary. Without it, a render error shows Next's white
 * "Application error" screen — very visible on a dark app during a demo.
 */
export default function ErrorPage({
  error,
  reset,
}: {
  error: Error & { digest?: string };
  reset: () => void;
}) {
  return (
    <div className="flex min-h-screen items-center justify-center bg-ink-950 px-4">
      <div className="w-full max-w-md rounded-2xl border border-rose-400/30 bg-rose-500/10 p-6 text-center">
        <h1 className="text-lg font-semibold text-slate-100">
          Something went wrong
        </h1>
        <p className="mt-2 text-sm text-slate-300">
          {error.message || "An unexpected error happened on this screen."}
        </p>
        {error.digest ? (
          <p className="mt-1 font-mono text-xs text-slate-500">
            {error.digest}
          </p>
        ) : null}
        <button
          type="button"
          onClick={reset}
          className="mt-5 rounded-xl bg-neon-cyan px-4 py-2 text-sm font-semibold text-ink-950 transition hover:bg-cyan-300"
        >
          Try again
        </button>
      </div>
    </div>
  );
}
