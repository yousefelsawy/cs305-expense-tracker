"use client";

import { Cell, Pie, PieChart, ResponsiveContainer, Tooltip } from "recharts";

import { CURRENCY, formatMoney, formatMoneyWithCurrency } from "@/lib/format";
import type { SummaryCategory } from "@/lib/types";
import MoneyTooltip from "./MoneyTooltip";

/**
 * Share of the month's spending per category: a donut with the total in the
 * middle, plus a legend that carries the exact numbers. The legend matters —
 * a chart alone never tells you "620.00".
 */
export default function SpendingDonut({
  data,
  total,
}: {
  data: SummaryCategory[];
  total: number;
}) {
  return (
    <div className="flex flex-col gap-5">
      <div className="relative mx-auto h-52 w-52">
        <ResponsiveContainer width="100%" height="100%">
          <PieChart>
            <Pie
              data={data}
              dataKey="total"
              nameKey="name"
              innerRadius={62}
              outerRadius={88}
              paddingAngle={2}
              stroke="none"
              startAngle={90}
              endAngle={-270}
              isAnimationActive={false}
            >
              {data.map((category) => (
                <Cell key={category.id} fill={category.color} />
              ))}
            </Pie>
            <Tooltip content={<MoneyTooltip />} />
          </PieChart>
        </ResponsiveContainer>

        <div className="pointer-events-none absolute inset-0 flex flex-col items-center justify-center">
          <span className="text-[10px] uppercase tracking-[0.18em] text-slate-400">
            Total
          </span>
          <span className="text-lg font-semibold tabular-nums text-slate-50">
            {formatMoney(total)}
          </span>
          <span className="text-[10px] text-slate-400">{CURRENCY}</span>
        </div>
      </div>

      <ul className="space-y-2">
        {data.map((category) => (
          <li key={category.id} className="flex items-center gap-2 text-sm">
            {/* The colour key: without this the slices are impossible to map
                back to a category. */}
            <span
              aria-hidden
              className="h-2.5 w-2.5 shrink-0 rounded-full"
              style={{
                backgroundColor: category.color,
                boxShadow: `0 0 8px ${category.color}80`,
              }}
            />
            <span aria-hidden>{category.icon}</span>
            <span className="flex-1 truncate text-slate-300">{category.name}</span>
            <span className="w-12 text-right text-xs tabular-nums text-slate-400">
              {category.share}%
            </span>
            <span className="w-28 text-right text-xs font-medium tabular-nums text-slate-200">
              {formatMoneyWithCurrency(category.total)}
            </span>
          </li>
        ))}
      </ul>
    </div>
  );
}
