"use client";

import { useEffect, useState } from "react";

import AppShell from "@/components/AppShell";
import RequireAuth, { useUser } from "@/components/RequireAuth";
import { ApiError, api } from "@/lib/api";
import { currentMonth, formatMoneyWithCurrency, monthLabel } from "@/lib/format";
import type { Summary } from "@/lib/types";

function StatCard({
  label,
  value,
  hint,
  accent = "cyan",
}: {
  label: string;
  value: string;
  hint?: string;
  accent?: "cyan" | "violet" | "mint";
}) {
  const ring = {
    cyan: "before:bg-neon-cyan/60",
    violet: "before:bg-neon-violet/60",
    mint: "before:bg-neon-mint/60",
  }[accent];

  return (
    <div
      className={`relative overflow-hidden rounded-2xl border border-white/10 bg-ink-900/60 p-5 backdrop-blur-sm before:absolute before:inset-x-0 before:top-0 before:h-px before:content-[''] ${ring}`}
    >
      <p className="text-sm text-slate-400">{label}</p>
      <p className="mt-1.5 text-2xl font-semibold tabular-nums tracking-tight text-slate-50">
        {value}
      </p>
      {hint ? <p className="mt-1.5 text-xs text-slate-500">{hint}</p> : null}
    </div>
  );
}

function Dashboard() {
  const user = useUser();
  // Month switching arrives with the charts; for now this is always "today".
  const [month] = useState(currentMonth);

  // One state object keyed by month, so "loading" is derived instead of being
  // set inside the effect (React's lint rules forbid setState in an effect
  // body). Whenever the selected month changes, `state.month !== month` makes
  // the screen show the skeleton until the matching response arrives.
  const [state, setState] = useState<{
    month: string;
    summary: Summary | null;
    error: string | null;
  }>({ month: "", summary: null, error: null });

  useEffect(() => {
    let active = true;

    api
      .summary(month)
      .then((data) => {
        if (active) setState({ month, summary: data, error: null });
      })
      .catch((caught) => {
        if (!active) return;
        setState({
          month,
          summary: null,
          error:
            caught instanceof ApiError
              ? caught.message
              : "Could not load your summary.",
        });
      });

    return () => {
      active = false;
    };
  }, [month]);

  const isCurrent = state.month === month;
  const loading = !isCurrent;
  const summary = isCurrent ? state.summary : null;
  const error = isCurrent ? state.error : null;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold tracking-tight text-slate-50">
          Hi,{" "}
          <span className="bg-gradient-to-r from-neon-cyan via-sky-300 to-neon-violet bg-clip-text text-transparent">
            {user.username}
          </span>
        </h1>
        <p className="mt-1 text-sm text-slate-400">
          Here is {monthLabel(month)} at a glance.
        </p>
      </div>

      {error ? (
        <div
          role="alert"
          className="rounded-2xl border border-rose-400/30 bg-rose-500/10 px-4 py-3 text-sm text-rose-200"
        >
          {error}
        </div>
      ) : null}

      {loading ? (
        <div className="grid gap-4 sm:grid-cols-3">
          {[0, 1, 2].map((index) => (
            <div
              key={index}
              className="h-24 animate-pulse rounded-2xl border border-white/5 bg-white/[0.04]"
            />
          ))}
        </div>
      ) : summary ? (
        <>
          <div className="grid gap-4 sm:grid-cols-3">
            <StatCard
              label="Spent this month"
              value={formatMoneyWithCurrency(summary.total)}
              accent="cyan"
            />
            <StatCard
              label="Expenses recorded"
              value={String(summary.count)}
              hint={summary.count === 1 ? "1 entry" : `${summary.count} entries`}
              accent="violet"
            />
            <StatCard
              label="Average expense"
              value={formatMoneyWithCurrency(summary.average)}
              accent="mint"
            />
          </div>

          {summary.count === 0 ? (
            <div className="rounded-2xl border border-dashed border-white/15 bg-ink-900/40 px-4 py-10 text-center">
              <p className="text-sm font-medium text-slate-200">
                Nothing recorded in {monthLabel(month)} yet.
              </p>
              <p className="mt-1 text-sm text-slate-400">
                The expense form arrives with the next change.
              </p>
            </div>
          ) : (
            <div className="rounded-2xl border border-white/10 bg-ink-900/60 p-5 backdrop-blur-sm">
              <h2 className="text-sm font-medium text-slate-200">
                Spending by category
              </h2>
              <ul className="mt-4 space-y-3">
                {summary.by_category.map((category) => (
                  <li key={category.id} className="flex items-center gap-3 text-sm">
                    <span aria-hidden className="text-base">
                      {category.icon}
                    </span>
                    <span className="w-28 shrink-0 truncate text-slate-400">
                      {category.name}
                    </span>
                    <span className="h-2 flex-1 overflow-hidden rounded-full bg-white/[0.06]">
                      <span
                        className="block h-full rounded-full"
                        style={{
                          width: `${category.share}%`,
                          backgroundColor: category.color,
                          boxShadow: `0 0 14px ${category.color}99`,
                        }}
                      />
                    </span>
                    <span className="w-28 text-right font-medium tabular-nums text-slate-200">
                      {formatMoneyWithCurrency(category.total)}
                    </span>
                  </li>
                ))}
              </ul>
            </div>
          )}
        </>
      ) : null}

      <p className="text-xs text-slate-500">
        Next up: month switching, the six-month trend chart and the expense table.
      </p>
    </div>
  );
}

export default function DashboardPage() {
  return (
    <RequireAuth>
      <AppShell>
        <Dashboard />
      </AppShell>
    </RequireAuth>
  );
}
