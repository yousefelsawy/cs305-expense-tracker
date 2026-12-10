"use client";

import { useState, type ReactNode } from "react";
import { useRouter } from "next/navigation";

import { api } from "@/lib/api";
import { clearToken } from "@/lib/token";
import { useUser } from "./RequireAuth";

/** Header + page frame shared by every signed-in screen. */
export default function AppShell({ children }: { children: ReactNode }) {
  const user = useUser();
  const router = useRouter();
  const [signingOut, setSigningOut] = useState(false);

  async function handleSignOut() {
    setSigningOut(true);
    try {
      // Deletes the token on the server as well, so it cannot be reused.
      await api.logout();
    } catch {
      // Already invalid on the server? Clearing it locally is still correct.
    }
    clearToken();
    router.replace("/login");
  }

  return (
    <div className="min-h-screen">
      <header className="border-b border-white/10 bg-ink-950/70 backdrop-blur">
        <div className="mx-auto flex max-w-5xl items-center justify-between px-4 py-3">
          <div className="flex items-center gap-2.5">
            <span
              aria-hidden
              className="flex h-8 w-8 items-center justify-center rounded-lg border border-neon-cyan/30 bg-neon-cyan/10 text-sm"
            >
              💰
            </span>
            <span className="font-semibold tracking-tight text-slate-100">
              Expense Tracker
            </span>
          </div>

          <div className="flex items-center gap-3 text-sm">
            <span className="hidden text-slate-400 sm:inline">
              Signed in as{" "}
              <strong className="font-medium text-neon-cyan">{user.username}</strong>
            </span>
            <button
              type="button"
              onClick={handleSignOut}
              disabled={signingOut}
              className="rounded-lg border border-white/15 px-3 py-1.5 font-medium text-slate-300 transition hover:border-neon-cyan/40 hover:text-neon-cyan disabled:cursor-not-allowed disabled:opacity-50"
            >
              {signingOut ? "Signing out…" : "Sign out"}
            </button>
          </div>
        </div>
      </header>

      <main className="mx-auto w-full max-w-5xl px-4 py-8">{children}</main>
    </div>
  );
}
