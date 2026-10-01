"use client";

import { useMemo, useState } from "react";
import {
  CartesianGrid,
  Line,
  LineChart,
  ReferenceLine,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
  type TooltipContentProps,
  type TooltipValueType,
} from "recharts";

import { cn } from "@/lib/cn";
import { monthYear, pct, usd } from "@/lib/format";

import { TooltipCard } from "./ChartTooltip";

export interface ChartSeries {
  key: string;
  name: string;
  color: string;
  benchmark: boolean;
  nav: number[];
  drawdown: number[];
}

type Mode = "growth" | "drawdown";

const AXIS = { stroke: "#475569", fontSize: 11, tickLine: false } as const;

export default function PerformanceChart({
  dates,
  series,
  initialCapital,
  defaultVisible,
  highlight,
  height = 380,
}: {
  dates: string[];
  series: ChartSeries[];
  initialCapital: number;
  defaultVisible?: string[];
  highlight?: string;
  height?: number;
}) {
  const [mode, setMode] = useState<Mode>("growth");
  const [logScale, setLogScale] = useState(true);
  const [visible, setVisible] = useState<Set<string>>(
    () => new Set(defaultVisible ?? series.map((s) => s.key)),
  );

  const rows = useMemo(
    () =>
      dates.map((date, i) => {
        const row: Record<string, number | string> = { date };
        for (const s of series) row[s.key] = mode === "growth" ? s.nav[i] : s.drawdown[i];
        return row;
      }),
    [dates, series, mode],
  );

  const shown = series.filter((s) => visible.has(s.key));
  const byKey = new Map(series.map((s) => [s.key, s]));
  const format = mode === "growth" ? (v: number) => usd(v) : (v: number) => pct(v);

  const toggle = (key: string) =>
    setVisible((prev) => {
      const next = new Set(prev);
      if (next.has(key) && next.size > 1) next.delete(key);
      else next.add(key);
      return next;
    });

  const renderTooltip = ({ active, payload, label }: TooltipContentProps<TooltipValueType, string | number>) => {
    if (!active || !payload?.length) return null;
    return (
      <TooltipCard
        title={monthYear(String(label))}
        format={format}
        rows={payload.map((p) => {
          const s = byKey.get(String(p.dataKey))!;
          return { key: s.key, name: s.name, color: s.color, dashed: s.benchmark, value: Number(p.value) };
        })}
      />
    );
  };

  const final = shown
    .map((s) => ({ s, v: s.nav[s.nav.length - 1] }))
    .sort((a, b) => b.v - a.v)
    .map(({ s, v }) => `${s.name} ${usd(v)}`)
    .join(", ");
  const summary =
    mode === "growth"
      ? `Line chart of portfolio value from ${usd(initialCapital)} invested in ${monthYear(dates[0])}. Final values: ${final}.`
      : `Line chart of drawdown (percentage below previous peak) over time for ${shown.map((s) => s.name).join(", ")}.`;

  return (
    <figure className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div role="group" aria-label="Chart view" className="inline-flex rounded-lg border border-line bg-canvas p-0.5">
          {(["growth", "drawdown"] as const).map((m) => (
            <button
              key={m}
              type="button"
              onClick={() => setMode(m)}
              aria-pressed={mode === m}
              className={cn(
                "rounded-md px-3 py-1 text-xs font-medium transition-colors",
                mode === m ? "bg-surface-raised text-white shadow" : "text-ink-muted hover:text-white",
              )}
            >
              {m === "growth" ? `Growth of ${usd(initialCapital, true)}` : "Drawdowns"}
            </button>
          ))}
        </div>
        {mode === "growth" && (
          <label className="flex cursor-pointer items-center gap-2 text-xs text-ink-muted select-none">
            <input
              type="checkbox"
              checked={logScale}
              onChange={(e) => setLogScale(e.target.checked)}
              className="size-3.5 accent-sky-400"
            />
            Log scale
          </label>
        )}
      </div>

      <div style={{ height }} className="w-full">
        <ResponsiveContainer width="100%" height="100%" initialDimension={{ width: 800, height }}>
          <LineChart data={rows} margin={{ top: 8, right: 8, bottom: 0, left: 0 }}>
            <CartesianGrid stroke="#1e293b" vertical={false} />
            <XAxis
              dataKey="date"
              {...AXIS}
              tickFormatter={(d: string) => d.slice(0, 4)}
              minTickGap={48}
              axisLine={{ stroke: "#1e293b" }}
            />
            <YAxis
              {...AXIS}
              axisLine={false}
              width={56}
              scale={mode === "growth" && logScale ? "log" : "auto"}
              domain={mode === "growth" ? ["auto", "auto"] : ["auto", 0]}
              allowDataOverflow={false}
              tickFormatter={(v: number) => (mode === "growth" ? usd(v, true) : pct(v, 0))}
            />
            {mode === "growth" && <ReferenceLine y={initialCapital} stroke="#334155" strokeDasharray="2 4" />}
            <Tooltip content={renderTooltip} cursor={{ stroke: "#475569", strokeWidth: 1 }} />
            {shown.map((s) => {
              const dim = highlight !== undefined && s.key !== highlight;
              return (
                <Line
                  key={s.key}
                  dataKey={s.key}
                  name={s.name}
                  type="monotone"
                  stroke={s.color}
                  strokeWidth={s.key === highlight ? 2.5 : 1.75}
                  strokeOpacity={dim ? 0.55 : 1}
                  strokeDasharray={s.benchmark ? "5 4" : undefined}
                  dot={false}
                  activeDot={{ r: 3 }}
                  isAnimationActive={false}
                />
              );
            })}
          </LineChart>
        </ResponsiveContainer>
      </div>

      <figcaption className="sr-only">{summary}</figcaption>

      <div role="group" aria-label="Show or hide lines" className="flex flex-wrap gap-2">
        {series.map((s) => {
          const on = visible.has(s.key);
          return (
            <button
              key={s.key}
              type="button"
              onClick={() => toggle(s.key)}
              aria-pressed={on}
              className={cn(
                "inline-flex items-center gap-2 rounded-full border px-3 py-1 text-xs font-medium transition",
                on ? "border-line-strong bg-surface-raised text-white" : "border-line text-ink-faint hover:text-ink-muted",
              )}
            >
              <span
                aria-hidden
                className="inline-block h-0.5 w-4 rounded"
                style={{
                  background: s.benchmark ? "transparent" : s.color,
                  borderTop: s.benchmark ? `2px dashed ${s.color}` : undefined,
                  opacity: on ? 1 : 0.4,
                }}
              />
              {s.name}
            </button>
          );
        })}
      </div>
    </figure>
  );
}
