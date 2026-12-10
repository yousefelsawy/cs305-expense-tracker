"use client";

import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import { formatDayLabel } from "@/lib/format";
import type { SummaryDay } from "@/lib/types";
import MoneyTooltip from "./MoneyTooltip";

/**
 * Spending per day of the selected month.
 *
 * Bars, not a line: days with no spending have no row, and a line would draw
 * a slope through them as if money had been spent in between.
 */
// 🎬 7:10 · point at: bars, not a line — empty days have no row
export default function DailyChart({ data }: { data: SummaryDay[] }) {
  return (
    <div className="h-48 w-full">
      <ResponsiveContainer width="100%" height="100%">
        <BarChart data={data} margin={{ top: 8, right: 4, bottom: 0, left: 4 }}>
          <CartesianGrid stroke="rgba(255,255,255,0.06)" vertical={false} />
          <XAxis
            dataKey="date"
            tickLine={false}
            axisLine={false}
            interval="preserveStartEnd"
            tick={{ fill: "#94a3b8", fontSize: 11 }}
            // "2026-12-05" -> "5"
            tickFormatter={(value: unknown) =>
              String(Number(String(value).slice(8, 10)))
            }
          />
          <YAxis hide />
          <Tooltip
            cursor={{ fill: "rgba(255,255,255,0.04)" }}
            content={
              <MoneyTooltip
                labelFormatter={(label) => formatDayLabel(String(label))}
              />
            }
          />
          <Bar
            dataKey="total"
            name="Spent"
            fill="#22d3ee"
            radius={[4, 4, 0, 0]}
            maxBarSize={18}
            isAnimationActive={false}
          />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
