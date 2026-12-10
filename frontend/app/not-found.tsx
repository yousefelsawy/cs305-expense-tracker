import Link from "next/link";

/** 404 for any URL that is not a screen of this app. */
export default function NotFound() {
  return (
    <div className="flex min-h-screen items-center justify-center bg-ink-950 px-4">
      <div className="text-center">
        <p className="text-sm font-medium tracking-[0.2em] text-neon-cyan">
          404
        </p>
        <h1 className="mt-2 text-2xl font-semibold text-slate-100">
          That page does not exist
        </h1>
        <p className="mt-2 text-sm text-slate-400">
          The link may be old, or the address may have a typo.
        </p>
        <Link
          href="/dashboard"
          className="mt-6 inline-block rounded-xl bg-neon-cyan px-4 py-2 text-sm font-semibold text-ink-950 transition hover:bg-cyan-300"
        >
          Back to the dashboard
        </Link>
      </div>
    </div>
  );
}
