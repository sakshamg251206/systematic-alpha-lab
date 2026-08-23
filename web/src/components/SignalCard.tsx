"use client";

import Link from "next/link";
import { CheckCircle2, AlertTriangle, XCircle, ArrowRight } from "lucide-react";

interface SignalCardProps {
  signalKey: string;
  name: string;
  verdict: "SURVIVED" | "CONDITIONAL" | "REJECTED";
  sharpe: number;
  cagr: number;
  maxDD: number;
  description: string;
}

export default function SignalCard({
  signalKey,
  name,
  verdict,
  sharpe,
  cagr,
  maxDD,
  description,
}: SignalCardProps) {
  const getBadge = () => {
    switch (verdict) {
      case "SURVIVED":
        return (
          <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-bold bg-emerald-500/10 text-emerald-400 border border-emerald-500/30">
            <CheckCircle2 className="w-3 h-3" /> Survived
          </span>
        );
      case "CONDITIONAL":
        return (
          <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-bold bg-amber-500/10 text-amber-400 border border-amber-500/30">
            <AlertTriangle className="w-3 h-3" /> Conditional
          </span>
        );
      case "REJECTED":
        return (
          <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-bold bg-rose-500/10 text-rose-400 border border-rose-500/30">
            <XCircle className="w-3 h-3" /> Rejected
          </span>
        );
    }
  };

  return (
    <div className="group relative rounded-xl border border-slate-800 bg-slate-900/60 p-6 backdrop-blur-md hover:border-blue-500/40 hover:bg-slate-900/90 transition-all flex flex-col justify-between">
      <div>
        <div className="flex items-center justify-between gap-2 mb-3">
          <h3 className="text-lg font-bold text-white group-hover:text-blue-400 transition-colors">
            {name}
          </h3>
          {getBadge()}
        </div>
        <p className="text-xs text-slate-400 leading-relaxed mb-5">
          {description}
        </p>
      </div>

      <div>
        <div className="grid grid-cols-3 gap-2 py-3 border-t border-slate-800/80 mb-4 text-center">
          <div>
            <span className="text-[10px] uppercase tracking-wider text-slate-500 block font-semibold">Sharpe</span>
            <span className="text-sm font-extrabold text-emerald-400">{sharpe.toFixed(2)}</span>
          </div>
          <div>
            <span className="text-[10px] uppercase tracking-wider text-slate-500 block font-semibold">CAGR</span>
            <span className="text-sm font-extrabold text-slate-200">{cagr >= 0 ? `+${cagr.toFixed(1)}%` : `${cagr.toFixed(1)}%`}</span>
          </div>
          <div>
            <span className="text-[10px] uppercase tracking-wider text-slate-500 block font-semibold">Max DD</span>
            <span className="text-sm font-extrabold text-rose-400">{maxDD.toFixed(1)}%</span>
          </div>
        </div>

        <Link
          href={`/signals/${signalKey.toLowerCase()}`}
          className="flex items-center justify-center gap-2 text-xs font-semibold text-blue-400 hover:text-white bg-blue-500/10 hover:bg-blue-600 py-2 rounded-lg transition-all"
        >
          Explore Signal Deep Dive <ArrowRight className="w-3.5 h-3.5" />
        </Link>
      </div>
    </div>
  );
}
