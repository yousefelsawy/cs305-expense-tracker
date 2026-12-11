"use client";

import { useEffect, useState, type ReactNode } from "react";

import AppShell from "@/components/AppShell";
import MonthSelector from "@/components/MonthSelector";
import RequireAuth, { useUser } from "@/components/RequireAuth";
import DailyChart from "@/components/charts/DailyChart";
import SpendingDonut from "@/components/charts/SpendingDonut";
import TrendChart from "@/components/charts/TrendChart";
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

function Panel({
  title,
  children,
  className = "",
}: {
  title: string;
  children: ReactNode;
  className?: string;
}) {
  return (
    <section
      className={`flex flex-col rounded-2xl border border-white/10 bg-ink-900/60 p-5 backdrop-blur-sm ${className}`}
    >
      <h2 className="text-sm font-medium text-slate-200">{title}</h2>
      <div className="mt-4 flex-1">{children}</div>
    </section>
  );
}

function Dashboard() {
  const user = useUser();

  // "Now" is captured once, so the arrows never navigate into the future.
  const [maxMonth] = useState(currentMonth);
  const [month, setMonth] = useState(currentMonth);

  // One state object keyed by month: `loading` is derived from the mismatch,
  // so the effect below never calls setState synchronously (React lint rule).
  const [state, setState] = useState<{
    month: string;
    summary: Summary | null;
    error: string | null;
  }>({ month: "", summary: null, error: null });

  useEffect(() => {
    let active = true;

    // 🎬 6:20 · point at: one request feeds every chart on this screen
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
  const hasExpenses = (summary?.count ?? 0) > 0;

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-end justify-between gap-4">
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

        <MonthSelector month={month} maxMonth={maxMonth} onChange={setMonth} />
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
        <div className="space-y-4">
          <div className="grid gap-4 sm:grid-cols-3">
            {[0, 1, 2].map((index) => (
              <div
                key={index}
                className="h-24 animate-pulse rounded-2xl border border-white/5 bg-white/[0.04]"
              />
            ))}
          </div>
          <div className="grid gap-4 lg:grid-cols-5">
            <div className="h-64 animate-pulse rounded-2xl border border-white/5 bg-white/[0.04] lg:col-span-2" />
            <div className="h-64 animate-pulse rounded-2xl border border-white/5 bg-white/[0.04] lg:col-span-3" />
          </div>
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
              accent="violet"
            />
            <StatCard
              label="Average expense"
              value={formatMoneyWithCurrency(summary.average)}
              accent="mint"
            />
          </div>

          <div className={`grid gap-4 ${hasExpenses ? "lg:grid-cols-5" : ""}`}>
            {hasExpenses ? (
              <Panel title="Share by category" className="lg:col-span-2">
                {/* 🎬 6:25 · point at: the same summary object feeds the donut, the trend and the daily bars */}
                <SpendingDonut
                  data={summary.by_category}
                  total={summary.total}
                />
              </Panel>
            ) : null}

            <Panel
              title={`Six months to ${monthLabel(month)}`}
              className={hasExpenses ? "lg:col-span-3" : ""}
            >
              {summary.trend.some((row) => row.total > 0) ? (
                <TrendChart data={summary.trend} selectedMonth={month} />
              ) : (
                <p className="py-16 text-center text-sm text-slate-400">
                  No spending in these six months yet.
                </p>
              )}
            </Panel>
          </div>

          {hasExpenses ? (
            <Panel title="Daily spending">
              <DailyChart data={summary.by_day} />
            </Panel>
          ) : (
            <p className="rounded-2xl border border-dashed border-white/15 bg-ink-900/40 px-4 py-8 text-center text-sm text-slate-400">
              Nothing recorded in {monthLabel(month)}. Use the arrows to look at
              another month.
            </p>
          )}
        </>
      ) : null}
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
