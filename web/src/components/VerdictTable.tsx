"use client";

import Link from "next/link";
import { CheckCircle2, AlertTriangle, XCircle, ArrowUpRight } from "lucide-react";

interface VerdictTableProps {
  verdicts: Record<string, {
    verdict: "SURVIVED" | "CONDITIONAL" | "REJECTED";
    evidence: {
      net_sharpe: number;
      net_cagr_pct: number;
      max_drawdown_pct: number;
      turnover_ann_pct: number;
      is_sharpe: number;
      oos_sharpe: number;
      sharpe_decay: number;
    };
    reasoning: string[];
  }>;
}

export default function VerdictTable({ verdicts }: VerdictTableProps) {
  const getBadge = (verdict: string) => {
    switch (verdict) {
      case "SURVIVED":
        return (
          <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-semibold bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">
            <CheckCircle2 className="w-3.5 h-3.5" /> Survived
          </span>
        );
      case "CONDITIONAL":
        return (
          <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-semibold bg-amber-500/10 text-amber-400 border border-amber-500/20">
            <AlertTriangle className="w-3.5 h-3.5" /> Conditional
          </span>
        );
      case "REJECTED":
        return (
          <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-semibold bg-rose-500/10 text-rose-400 border border-rose-500/20">
            <XCircle className="w-3.5 h-3.5" /> Rejected
          </span>
        );
      default:
        return null;
    }
  };

  return (
    <div className="overflow-x-auto rounded-xl border border-slate-800 bg-slate-900/60 backdrop-blur-md">
      <table className="w-full text-left text-sm text-slate-300">
        <thead className="bg-slate-950/80 text-xs uppercase tracking-wider text-slate-400 border-b border-slate-800">
          <tr>
            <th className="px-5 py-3.5 font-semibold">Signal Name</th>
            <th className="px-5 py-3.5 font-semibold">Verdict</th>
            <th className="px-5 py-3.5 font-semibold">Net Sharpe</th>
            <th className="px-5 py-3.5 font-semibold">Net CAGR</th>
            <th className="px-5 py-3.5 font-semibold">Max DD</th>
            <th className="px-5 py-3.5 font-semibold">Turnover</th>
            <th className="px-5 py-3.5 font-semibold">OOS Sharpe</th>
            <th className="px-5 py-3.5 font-semibold">Evidence / Reasoning</th>
            <th className="px-5 py-3.5 font-semibold text-right">Details</th>
          </tr>
        </thead>
        <tbody className="divide-y divide-slate-800/60">
          {Object.entries(verdicts).map(([signalKey, item]) => {
            const ev = item.evidence;
            return (
              <tr key={signalKey} className="hover:bg-slate-800/40 transition-colors">
                <td className="px-5 py-4 font-bold text-white">
                  <span className="font-mono bg-slate-800/80 px-2 py-1 rounded text-xs text-blue-300">
                    {signalKey}
                  </span>
                </td>
                <td className="px-5 py-4">{getBadge(item.verdict)}</td>
                <td className="px-5 py-4 font-semibold text-emerald-400">
                  {ev.net_sharpe.toFixed(3)}
                </td>
                <td className="px-5 py-4 text-slate-200">
                  {ev.net_cagr_pct >= 0 ? `+${ev.net_cagr_pct.toFixed(2)}%` : `${ev.net_cagr_pct.toFixed(2)}%`}
                </td>
                <td className="px-5 py-4 text-rose-400 font-medium">
                  {ev.max_drawdown_pct.toFixed(2)}%
                </td>
                <td className="px-5 py-4 text-slate-400">
                  {(ev.turnover_ann_pct / 100).toFixed(1)}x
                </td>
                <td className="px-5 py-4 text-blue-400 font-semibold">
                  {ev.oos_sharpe.toFixed(3)}
                </td>
                <td className="px-5 py-4 text-xs text-slate-400 max-w-xs">
                  {item.reasoning.join(", ")}
                </td>
                <td className="px-5 py-4 text-right">
                  <Link
                    href={`/signals/${signalKey.toLowerCase()}`}
                    className="inline-flex items-center gap-1 text-xs text-blue-400 hover:text-blue-300 font-medium hover:underline"
                  >
                    View <ArrowUpRight className="w-3.5 h-3.5" />
                  </Link>
                </td>
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}
