"use client";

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

import { bps, pct } from "@/lib/format";

import { TooltipCard } from "./ChartTooltip";

export interface CostLine {
  key: string;
  name: string;
  color: string;
  points: { cost_bps: number; cagr: number }[];
}

export default function CostSensitivityChart({
  lines,
  baselineBps,
  height = 320,
}: {
  lines: CostLine[];
  baselineBps: number;
  height?: number;
}) {
  const levels = lines[0]?.points.map((p) => p.cost_bps) ?? [];
  const rows = levels.map((level, i) => {
    const row: Record<string, number> = { cost_bps: level };
    for (const l of lines) row[l.key] = l.points[i].cagr;
    return row;
  });
  const byKey = new Map(lines.map((l) => [l.key, l]));

  const renderTooltip = ({ active, payload, label }: TooltipContentProps<TooltipValueType, string | number>) => {
    if (!active || !payload?.length) return null;
    return (
      <TooltipCard
        title={`${bps(Number(label))} per trade`}
        format={(v) => `${pct(v)} / yr`}
        rows={payload.map((p) => {
          const l = byKey.get(String(p.dataKey))!;
          return { key: l.key, name: l.name, color: l.color, value: Number(p.value) };
        })}
      />
    );
  };

  const worst = [...lines].sort(
    (a, b) => b.points[0].cagr - b.points.at(-1)!.cagr - (a.points[0].cagr - a.points.at(-1)!.cagr),
  )[0];

  return (
    <figure>
      <div style={{ height }} className="w-full">
        <ResponsiveContainer width="100%" height="100%" initialDimension={{ width: 800, height }}>
          <LineChart data={rows} margin={{ top: 8, right: 16, bottom: 4, left: 0 }}>
            <CartesianGrid stroke="#1e293b" vertical={false} />
            <XAxis
              dataKey="cost_bps"
              type="number"
              domain={[0, "dataMax"]}
              ticks={levels}
              stroke="#475569"
              fontSize={11}
              tickLine={false}
              tickFormatter={(v: number) => `${v}`}
              label={{ value: "Cost per trade (bps)", position: "insideBottom", offset: -2, fill: "#64748b", fontSize: 11 }}
              height={36}
            />
            <YAxis
              stroke="#475569"
              fontSize={11}
              tickLine={false}
              axisLine={false}
              width={48}
              tickFormatter={(v: number) => pct(v, 0)}
            />
            <ReferenceLine x={baselineBps} stroke="#38bdf8" strokeDasharray="3 3" />
            <ReferenceLine y={0} stroke="#334155" />
            <Tooltip content={renderTooltip} cursor={{ stroke: "#475569" }} />
            {lines.map((l) => (
              <Line
                key={l.key}
                dataKey={l.key}
                stroke={l.color}
                strokeWidth={2}
                dot={{ r: 3, strokeWidth: 0, fill: l.color }}
                isAnimationActive={false}
              />
            ))}
          </LineChart>
        </ResponsiveContainer>
      </div>
      <figcaption className="sr-only">
        Annual return of each strategy as trading costs rise from {bps(levels[0] ?? 0)} to{" "}
        {bps(levels.at(-1) ?? 0)}. {worst ? `${worst.name} is the most sensitive to costs.` : ""}
      </figcaption>
    </figure>
  );
}
