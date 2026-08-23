"use client";

import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from "recharts";

interface EquityCurveProps {
  dates: string[];
  curves: Record<string, number[]>;
  highlightSignal?: string;
}

export default function EquityCurve({
  dates,
  curves,
  highlightSignal,
}: EquityCurveProps) {
  // Transform wide dictionary data into Recharts row structure
  const data = dates.map((date, idx) => {
    const row: Record<string, any> = { date };
    Object.keys(curves).forEach((key) => {
      row[key] = curves[key][idx];
    });
    return row;
  });

  const colors: Record<string, string> = {
    Momentum_TS: "#3b82f6",       // Blue
    Momentum_CS: "#10b981",       // Emerald
    Reversal_ST: "#f59e0b",       // Amber
    Momentum_Vol: "#8b5cf6",     // Purple
    Ensemble: "#06b6d4",         // Cyan
    SPY_Buy_Hold: "#9ca3af",     // Gray
    Portfolio_60_40: "#64748b"
  };

  return (
    <div className="w-full h-[400px]">
      <ResponsiveContainer width="100%" height="100%">
        <LineChart data={data} margin={{ top: 10, right: 30, left: 10, bottom: 0 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
          <XAxis
            dataKey="date"
            stroke="#64748b"
            tick={{ fontSize: 11 }}
            tickFormatter={(val) => val.substring(0, 7)}
            minTickGap={40}
          />
          <YAxis
            stroke="#64748b"
            tick={{ fontSize: 11 }}
            tickFormatter={(val) => `$${(val / 1000).toFixed(0)}k`}
          />
          <Tooltip
            contentStyle={{
              backgroundColor: "#0f172a",
              borderColor: "#334155",
              borderRadius: "8px",
              fontSize: "12px",
              color: "#f8fafc",
            }}
            formatter={(value: any) => [`$${Math.round(value).toLocaleString()}`, "NAV"]}
          />
          <Legend wrapperStyle={{ fontSize: "12px", paddingTop: "10px" }} />
          {Object.keys(curves).map((key) => {
            const isHighlighted = highlightSignal
              ? key.toLowerCase() === highlightSignal.toLowerCase()
              : true;
            return (
              <Line
                key={key}
                type="monotone"
                dataKey={key}
                stroke={colors[key] || "#38bdf8"}
                strokeWidth={isHighlighted ? 2.5 : 1}
                strokeOpacity={isHighlighted ? 1 : 0.25}
                dot={false}
              />
            );
          })}
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}
