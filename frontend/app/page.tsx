"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";

import { getToken } from "@/lib/token";

/**
 * Entry point: send people to the dashboard if they already have a token,
 * otherwise to the login screen. The token lives in localStorage, so this
 * decision can only be made in the browser.
 */
export default function HomePage() {
  const router = useRouter();

  useEffect(() => {
    router.replace(getToken() ? "/dashboard" : "/login");
  }, [router]);

  return (
    <div className="flex min-h-screen items-center justify-center bg-ink-950">
      <div className="flex items-center gap-3 text-slate-400">
        <span className="h-4 w-4 animate-spin rounded-full border-2 border-white/20 border-t-neon-cyan" />
        <span className="text-sm">Loading…</span>
      </div>
    </div>
  );
}
