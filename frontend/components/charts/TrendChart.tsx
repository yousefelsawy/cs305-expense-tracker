"use client";

import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import { compactMoney, monthLabel, shortMonth } from "@/lib/format";
import type { SummaryTrend } from "@/lib/types";
import MoneyTooltip from "./MoneyTooltip";

/**
 * Six-month trend. The selected month is highlighted in cyan so the bar chart
 * always answers "where does this month sit?".
 */
// 🎬 7:00 · point at: the selected month is the cyan bar
export default function TrendChart({
  data,
  selectedMonth,
}: {
  data: SummaryTrend[];
  selectedMonth: string;
}) {
  return (
    <div className="h-full min-h-56 w-full">
      <ResponsiveContainer width="100%" height="100%">
        <BarChart data={data} margin={{ top: 8, right: 4, bottom: 0, left: 4 }}>
          <CartesianGrid stroke="rgba(255,255,255,0.06)" vertical={false} />
          <XAxis
            dataKey="month"
            tickLine={false}
            axisLine={false}
            tick={{ fill: "#94a3b8", fontSize: 11 }}
            tickFormatter={(value: unknown) => shortMonth(String(value))}
          />
          <YAxis
            width={38}
            tickLine={false}
            axisLine={false}
            tick={{ fill: "#64748b", fontSize: 10 }}
            tickFormatter={(value: unknown) => compactMoney(Number(value))}
          />
          <Tooltip
            cursor={{ fill: "rgba(255,255,255,0.04)" }}
            content={
              <MoneyTooltip
                labelFormatter={(label) => monthLabel(String(label))}
              />
            }
          />
          <Bar
            dataKey="total"
            name="Spent"
            radius={[6, 6, 0, 0]}
            maxBarSize={44}
            isAnimationActive={false}
          >
            {data.map((entry) => (
              <Cell
                key={entry.month}
                fill={
                  entry.month === selectedMonth
                    ? "#22d3ee"
                    : "rgba(148, 163, 184, 0.22)"
                }
              />
            ))}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
