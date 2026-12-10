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
    <div className="min-h-screen bg-slate-50">
      <header className="border-b border-slate-200 bg-white">
        <div className="mx-auto flex max-w-5xl items-center justify-between px-4 py-3">
          <div className="flex items-center gap-2">
            <span aria-hidden className="text-lg">
              💰
            </span>
            <span className="font-semibold text-slate-900">Expense Tracker</span>
          </div>

          <div className="flex items-center gap-3 text-sm">
            <span className="hidden text-slate-500 sm:inline">
              Signed in as{" "}
              <strong className="font-medium text-slate-700">{user.username}</strong>
            </span>
            <button
              type="button"
              onClick={handleSignOut}
              disabled={signingOut}
              className="rounded-lg border border-slate-300 px-3 py-1.5 font-medium text-slate-700 transition hover:bg-slate-100 disabled:cursor-not-allowed disabled:opacity-60"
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
