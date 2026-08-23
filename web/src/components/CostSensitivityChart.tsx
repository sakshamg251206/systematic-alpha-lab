"use client";

import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from "recharts";

interface CostSensitivityProps {
  costData: {
    curves: Record<string, Record<string, number[]>>;
  };
}

export default function CostSensitivityChart({ costData }: CostSensitivityProps) {
  const chartData = Object.keys(costData?.curves || {}).map((sigKey) => {
    const bpsCurves = costData.curves[sigKey] || {};
    return {
      strategy: sigKey,
      "1 bps": bpsCurves["1bps"] ? bpsCurves["1bps"][bpsCurves["1bps"].length - 1] : 0,
      "5 bps": bpsCurves["5bps"] ? bpsCurves["5bps"][bpsCurves["5bps"].length - 1] : 0,
      "10 bps": bpsCurves["10bps"] ? bpsCurves["10bps"][bpsCurves["10bps"].length - 1] : 0,
      "25 bps": bpsCurves["25bps"] ? bpsCurves["25bps"][bpsCurves["25bps"].length - 1] : 0,
    };
  });

  return (
    <div className="w-full h-[350px]">
      <ResponsiveContainer width="100%" height="100%">
        <BarChart data={chartData} margin={{ top: 20, right: 30, left: 20, bottom: 5 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
          <XAxis dataKey="strategy" stroke="#64748b" tick={{ fontSize: 11 }} />
          <YAxis stroke="#64748b" tick={{ fontSize: 11 }} tickFormatter={(v) => `$${(v / 1000).toFixed(0)}k`} />
          <Tooltip
            contentStyle={{
              backgroundColor: "#0f172a",
              borderColor: "#334155",
              borderRadius: "8px",
              fontSize: "12px",
            }}
            formatter={(val: any) => [`$${Math.round(val).toLocaleString()}`, "Terminal NAV"]}
          />
          <Legend wrapperStyle={{ fontSize: "12px" }} />
          <Bar dataKey="1 bps" fill="#10b981" />
          <Bar dataKey="5 bps" fill="#3b82f6" />
          <Bar dataKey="10 bps" fill="#f59e0b" />
          <Bar dataKey="25 bps" fill="#ef4444" />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
