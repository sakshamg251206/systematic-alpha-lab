"use client";

import { Activity, ArrowUpRight, ArrowDownRight } from "lucide-react";

interface RegimeProps {
  regimesData: Array<{
    regime: string;
    trading_days: number;
    sharpe_ratio: number;
    ann_return_pct: number;
    ann_volatility_pct: number;
  }>;
}

export default function RegimeBreakdown({ regimesData }: RegimeProps) {
  const regimeLabels: Record<string, string> = {
    high_vol: "High Volatility (VIX > 20)",
    low_vol: "Low Volatility (VIX ≤ 20)",
    rising_rates: "Rising Interest Rates (Yields ↑)",
    falling_rates: "Falling Interest Rates (Yields ↓)",
    recession: "NBER Economic Recession",
    expansion: "Economic Growth Expansion"
  };

  return (
    <div className="overflow-x-auto rounded-xl border border-slate-800 bg-slate-900/60 p-4">
      <h4 className="text-sm font-bold text-white mb-3 flex items-center gap-2">
        <Activity className="w-4 h-4 text-blue-400" /> Performance Across 6 Market Regimes
      </h4>
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
        {regimesData.map((item) => {
          const isPositive = item.sharpe_ratio >= 0;
          return (
            <div
              key={item.regime}
              className={`p-3.5 rounded-lg border flex flex-col justify-between ${
                isPositive
                  ? "bg-slate-900/80 border-slate-800"
                  : "bg-rose-950/20 border-rose-900/30"
              }`}
            >
              <div>
                <span className="text-[11px] font-semibold text-slate-400 block mb-1">
                  {regimeLabels[item.regime] || item.regime}
                </span>
                <div className="flex items-baseline justify-between mt-1">
                  <span className="text-xs text-slate-500">{item.trading_days} days</span>
                  <span
                    className={`text-sm font-extrabold flex items-center gap-0.5 ${
                      isPositive ? "text-emerald-400" : "text-rose-400"
                    }`}
                  >
                    {isPositive ? <ArrowUpRight className="w-3.5 h-3.5" /> : <ArrowDownRight className="w-3.5 h-3.5" />}
                    Sharpe: {item.sharpe_ratio.toFixed(2)}
                  </span>
                </div>
              </div>
              <div className="flex justify-between text-xs text-slate-400 pt-2.5 mt-2 border-t border-slate-800/60">
                <span>Ann. Return: <strong className="text-slate-200">{item.ann_return_pct > 0 ? `+${item.ann_return_pct}%` : `${item.ann_return_pct}%`}</strong></span>
                <span>Vol: <strong className="text-slate-200">{item.ann_volatility_pct}%</strong></span>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
