"use client";

import {
  createContext,
  useContext,
  useEffect,
  useState,
  type ReactNode,
} from "react";
import { useRouter } from "next/navigation";

import { ApiError, api, setUnauthorizedHandler } from "@/lib/api";
import { clearToken, getToken } from "@/lib/token";
import type { User } from "@/lib/types";

const UserContext = createContext<User | null>(null);

/**
 * One /me request per page load. Navigating between the dashboard, expenses
 * and categories remounts this guard; without the cache each navigation would
 * refetch the user and flash the loader again.
 */
let pendingUser: Promise<User> | null = null;

function loadUser(): Promise<User> {
  if (!pendingUser) {
    pendingUser = api.me().catch((error) => {
      pendingUser = null; // let a retry try again
      throw error;
    });
  }
  return pendingUser;
}

/** Forget the cached user (after sign-out, or after a 401). */
export function forgetUser(): void {
  pendingUser = null;
}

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
 *   3. 401/403   -> the token is stale: clear it and go to /login
 *   4. anything else (API down, timeout, 500) -> show an error with a retry,
 *      because an outage must not silently sign the user out
 */
export default function RequireAuth({ children }: { children: ReactNode }) {
  const router = useRouter();
  const [user, setUser] = useState<User | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [attempt, setAttempt] = useState(0);

  // A 401 anywhere in the app (e.g. the token was revoked in another tab)
  // should return the user to the login screen instead of leaving a dead page.
  useEffect(() => {
    setUnauthorizedHandler(() => {
      forgetUser();
      router.replace("/login");
    });
    return () => setUnauthorizedHandler(null);
  }, [router]);

  useEffect(() => {
    let active = true;

    if (!getToken()) {
      router.replace("/login");
      return;
    }

    loadUser()
      .then((me) => {
        if (active) setUser(me);
      })
      .catch((caught) => {
        if (!active) return;

        // Only a real authentication failure means "you are logged out".
        // 🎬 5:55 · point at: only a real auth error signs the user out
        if (caught instanceof ApiError && caught.isAuthError) {
          forgetUser();
          clearToken();
          router.replace("/login");
          return;
        }

        setError(
          caught instanceof ApiError
            ? caught.message
            : "Could not reach the server.",
        );
      });

    return () => {
      active = false;
    };
  }, [router, attempt]);

  if (error) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-ink-950 px-4">
        <div className="w-full max-w-sm rounded-2xl border border-rose-400/30 bg-rose-500/10 p-6 text-center">
          <h1 className="text-lg font-semibold text-slate-100">
            Can’t reach the server
          </h1>
          <p className="mt-2 text-sm text-slate-300">{error}</p>
          <div className="mt-5 flex justify-center gap-2">
            <button
              type="button"
              onClick={() => {
                setError(null);
                setAttempt((value) => value + 1);
              }}
              className="rounded-xl bg-neon-cyan px-4 py-2 text-sm font-semibold text-ink-950 transition hover:bg-cyan-300"
            >
              Try again
            </button>
            <button
              type="button"
              onClick={() => {
                forgetUser();
                clearToken();
                router.replace("/login");
              }}
              className="rounded-xl border border-white/15 px-4 py-2 text-sm font-medium text-slate-300 transition hover:bg-white/5"
            >
              Sign out
            </button>
          </div>
        </div>
      </div>
    );
  }

  if (!user) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-ink-950">
        <div className="flex items-center gap-3 text-slate-400">
          <span className="h-4 w-4 animate-spin rounded-full border-2 border-white/20 border-t-neon-cyan" />
          <span className="text-sm">Checking your session…</span>
        </div>
      </div>
    );
  }

  return <UserContext.Provider value={user}>{children}</UserContext.Provider>;
}
