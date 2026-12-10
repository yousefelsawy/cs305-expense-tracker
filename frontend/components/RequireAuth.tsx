"use client";

import { createContext, useContext, useEffect, useState, type ReactNode } from "react";
import { useRouter } from "next/navigation";

import { api } from "@/lib/api";
import { clearToken, getToken } from "@/lib/token";
import type { User } from "@/lib/types";

const UserContext = createContext<User | null>(null);

/** The signed-in user. Only valid inside <RequireAuth>. */
export function useUser(): User {
  const user = useContext(UserContext);
  if (!user) throw new Error("useUser() must be used inside <RequireAuth>.");
  return user;
}

/**
 * Route guard + user loader.
 *
 * The token is in localStorage, so only the browser can check it — this is
 * why the guard is a Client Component and not middleware. Flow:
 *   1. no token  -> go to /login (no API call wasted)
 *   2. token     -> ask /api/auth/me/ who it belongs to
 *   3. 401/403   -> the token is stale, clear it and go to /login
 *   4. success   -> render the page with the user available via useUser()
 *
 * While step 2 is in flight we show a loader, so a protected page never
 * flashes its content for a logged-out visitor.
 */
export default function RequireAuth({ children }: { children: ReactNode }) {
  const router = useRouter();
  const [user, setUser] = useState<User | null>(null);

  useEffect(() => {
    let active = true;

    if (!getToken()) {
      router.replace("/login");
      return;
    }

    api
      .me()
      .then((me) => {
        if (active) setUser(me);
      })
      .catch(() => {
        if (!active) return;
        clearToken();
        router.replace("/login");
      });

    return () => {
      active = false;
    };
  }, [router]);

  if (!user) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-slate-50">
        <div className="flex items-center gap-3 text-slate-500">
          <span className="h-4 w-4 animate-spin rounded-full border-2 border-slate-300 border-t-indigo-600" />
          <span className="text-sm">Checking your session…</span>
        </div>
      </div>
    );
  }

  return <UserContext.Provider value={user}>{children}</UserContext.Provider>;
}
