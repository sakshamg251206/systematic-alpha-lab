"use client";

import {
  Bar,
  BarChart,
  CartesianGrid,
  ReferenceLine,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
  type TooltipContentProps,
  type TooltipValueType,
} from "recharts";

import { pct } from "@/lib/format";

import { TooltipCard } from "./ChartTooltip";

export interface AnnualSeries {
  key: string;
  name: string;
  color: string;
  returns: Record<string, number>;
}

export default function AnnualReturnsChart({ series, height = 300 }: { series: AnnualSeries[]; height?: number }) {
  const years = Object.keys(series[0]?.returns ?? {}).sort();
  const rows = years.map((year) => {
    const row: Record<string, number | string> = { year };
    for (const s of series) row[s.key] = s.returns[year] ?? 0;
    return row;
  });
  const byKey = new Map(series.map((s) => [s.key, s]));
  const wins = years.filter((y) => (series[0].returns[y] ?? 0) > (series[1]?.returns[y] ?? Infinity)).length;

  const renderTooltip = ({ active, payload, label }: TooltipContentProps<TooltipValueType, string | number>) => {
    if (!active || !payload?.length) return null;
    return (
      <TooltipCard
        title={String(label)}
        format={(v) => pct(v, 1, true)}
        rows={payload.map((p) => {
          const s = byKey.get(String(p.dataKey))!;
          return { key: s.key, name: s.name, color: s.color, value: Number(p.value) };
        })}
      />
    );
  };

  return (
    <figure>
      <div style={{ height }} className="w-full">
        <ResponsiveContainer width="100%" height="100%" initialDimension={{ width: 800, height }}>
          <BarChart data={rows} margin={{ top: 8, right: 8, bottom: 0, left: 0 }} barGap={1} barCategoryGap="18%">
            <CartesianGrid stroke="#1e293b" vertical={false} />
            <XAxis dataKey="year" stroke="#475569" fontSize={11} tickLine={false} tickFormatter={(y: string) => `’${y.slice(2)}`} />
            <YAxis
              stroke="#475569"
              fontSize={11}
              tickLine={false}
              axisLine={false}
              width={48}
              tickFormatter={(v: number) => pct(v, 0)}
            />
            <ReferenceLine y={0} stroke="#475569" />
            <Tooltip content={renderTooltip} cursor={{ fill: "#1e293b", opacity: 0.5 }} />
            {series.map((s) => (
              <Bar key={s.key} dataKey={s.key} fill={s.color} radius={[2, 2, 0, 0]} isAnimationActive={false} />
            ))}
          </BarChart>
        </ResponsiveContainer>
      </div>
      <figcaption className="mt-3 flex flex-wrap items-center gap-x-4 gap-y-1 text-xs text-ink-muted">
        {series.map((s) => (
          <span key={s.key} className="inline-flex items-center gap-1.5">
            <span aria-hidden className="size-2.5 rounded-sm" style={{ background: s.color }} />
            {s.name}
          </span>
        ))}
        {series.length > 1 && (
          <span className="text-ink-faint">
            {series[0].name} beat {series[1].name} in {wins} of {years.length} calendar years.
          </span>
        )}
      </figcaption>
    </figure>
  );
}
