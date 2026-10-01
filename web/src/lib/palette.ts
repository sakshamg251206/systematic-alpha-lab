/**
 * One colour per portfolio, used consistently across every chart and legend.
 * Strategies use saturated hues; benchmarks use neutral tones and dashed lines.
 */
const COLORS: Record<string, string> = {
  Momentum_TS: "#60a5fa", // blue-400
  Momentum_CS: "#34d399", // emerald-400
  Reversal_ST: "#fbbf24", // amber-400
  Momentum_Vol: "#c084fc", // purple-400
  Ensemble: "#22d3ee", // cyan-400
  SPY_Buy_Hold: "#e2e8f0", // slate-200
  Portfolio_60_40: "#94a3b8", // slate-400
  Equal_Weight_Universe: "#64748b", // slate-500
};

const FALLBACK = ["#f472b6", "#a3e635", "#fb923c", "#2dd4bf"];

export function colorFor(key: string, index = 0): string {
  return COLORS[key] ?? FALLBACK[index % FALLBACK.length];
}
