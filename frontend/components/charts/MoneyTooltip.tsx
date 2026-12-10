"use client";

import { formatMoneyWithCurrency } from "@/lib/format";

type TooltipEntry = {
  name?: string | number;
  value?: string | number;
  color?: string;
  payload?: { color?: string };
};

export type MoneyTooltipProps = {
  active?: boolean;
  payload?: TooltipEntry[];
  label?: string | number;
  /** Turns the raw label (a month or a date) into something human. */
  labelFormatter?: (label: string | number) => string;
};

/**
 * One tooltip style for every chart: dark card, coloured dot, money values.
 * Recharts injects `active`/`payload`/`label` when this element is passed to
 * <Tooltip content={...} />.
 */
export default function MoneyTooltip({
  active,
  payload,
  label,
  labelFormatter,
}: MoneyTooltipProps) {
  if (!active || !payload?.length) return null;

  return (
    <div className="rounded-xl border border-white/10 bg-ink-900/95 px-3 py-2 text-xs shadow-[0_10px_40px_-15px_rgba(0,0,0,0.9)] backdrop-blur">
      {label !== undefined ? (
        <p className="mb-1 font-medium text-slate-300">
          {labelFormatter ? labelFormatter(label) : String(label)}
        </p>
      ) : null}
      {payload.map((entry, index) => {
        const colour = entry.color ?? entry.payload?.color ?? "#22d3ee";
        return (
          <p key={index} className="flex items-center gap-2 text-slate-100">
            <span
              aria-hidden
              className="h-2 w-2 rounded-full"
              style={{ backgroundColor: colour }}
            />
            <span className="text-slate-400">{entry.name}</span>
            <span className="ml-auto font-medium tabular-nums">
              {formatMoneyWithCurrency(Number(entry.value ?? 0))}
            </span>
          </p>
        );
      })}
    </div>
  );
}
