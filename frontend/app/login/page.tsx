"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState, type FormEvent } from "react";

import AuthLayout from "@/components/AuthLayout";
import FormField from "@/components/FormField";
import { ApiError, api } from "@/lib/api";
import { getToken, setToken } from "@/lib/token";

export default function LoginPage() {
  const router = useRouter();
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [fieldErrors, setFieldErrors] = useState<Record<string, string>>({});
  const [submitting, setSubmitting] = useState(false);

  // Already signed in? Skip the form.
  useEffect(() => {
    if (getToken()) router.replace("/dashboard");
  }, [router]);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError(null);
    setFieldErrors({});
    setSubmitting(true);

    try {
      const { token } = await api.login(username.trim(), password);
      setToken(token);
      router.replace("/dashboard");
    } catch (caught) {
      if (caught instanceof ApiError) {
        // DRF answers 400 for bad credentials; do not echo the raw error, it
        // distinguishes "no such user" from "wrong password".
        setError(
          caught.status === 400 ? "Wrong username or password." : caught.message,
        );
        setFieldErrors(caught.fields);
      } else {
        setError("Something went wrong. Please try again.");
      }
      setSubmitting(false);
    }
  }

  return (
    <AuthLayout
      title="Welcome back"
      subtitle="Sign in to see your spending."
      footer={
        <>
          No account yet?{" "}
          <Link href="/register" className="font-medium text-neon-cyan hover:text-cyan-200">
            Create one
          </Link>
        </>
      }
    >
      <form onSubmit={handleSubmit} className="space-y-4" noValidate>
        <FormField
          label="Username"
          name="username"
          autoComplete="username"
          placeholder="demo"
          required
          value={username}
          error={fieldErrors.username}
          onChange={(event) => setUsername(event.target.value)}
        />
        <FormField
          label="Password"
          name="password"
          type="password"
          autoComplete="current-password"
          placeholder="••••••••"
          required
          value={password}
          error={fieldErrors.password}
          onChange={(event) => setPassword(event.target.value)}
        />

        {error ? (
          <p
            className="rounded-xl border border-rose-400/30 bg-rose-500/10 px-3 py-2 text-sm text-rose-200"
            role="alert"
          >
            {error}
          </p>
        ) : null}

        <button
          type="submit"
          disabled={submitting || !username || !password}
          className="w-full rounded-xl bg-neon-cyan px-4 py-2.5 text-sm font-semibold text-ink-950 shadow-[0_0_35px_-10px_rgba(34,211,238,0.9)] transition hover:bg-cyan-300 disabled:bg-neon-cyan/20 disabled:text-neon-cyan/70 disabled:shadow-none"
        >
          {submitting ? "Signing in…" : "Sign in"}
        </button>
      </form>

      <p className="mt-5 rounded-xl border border-dashed border-white/10 bg-white/[0.03] px-3 py-2 text-xs leading-relaxed text-slate-400">
        Demo account:{" "}
        <code className="font-mono text-neon-cyan">demo</code> /{" "}
        <code className="font-mono text-neon-cyan">demo12345</code>
        <br />
        (create it with{" "}
        <code className="font-mono text-neon-cyan">manage.py seed_demo</code>)
      </p>
    </AuthLayout>
  );
}
