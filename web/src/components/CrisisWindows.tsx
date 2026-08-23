"use client";

import { ShieldAlert, Clock } from "lucide-react";

interface CrisisProps {
  crisisData: Array<{
    crisis_event: string;
    start_date: string;
    end_date: string;
    total_return_pct: number;
    max_drawdown_pct: number;
    recovery_days: number;
  }>;
}

export default function CrisisWindows({ crisisData }: CrisisProps) {
  return (
    <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-4">
      <h4 className="text-sm font-bold text-white mb-3 flex items-center gap-2">
        <ShieldAlert className="w-4 h-4 text-amber-400" /> Historical Crisis Stress Test Performance
      </h4>
      <div className="space-y-2.5">
        {crisisData.map((item) => {
          const retClass = item.total_return_pct >= 0 ? "text-emerald-400" : "text-rose-400";
          return (
            <div
              key={item.crisis_event}
              className="p-3 rounded-lg bg-slate-950/60 border border-slate-800/80 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-2"
            >
              <div>
                <span className="text-xs font-bold text-white block">
                  {item.crisis_event}
                </span>
                <span className="text-[10px] text-slate-500 font-mono">
                  {item.start_date} → {item.end_date}
                </span>
              </div>
              <div className="flex items-center gap-4 text-xs">
                <div>
                  <span className="text-slate-500 block text-[10px]">Total Return</span>
                  <strong className={`font-bold ${retClass}`}>
                    {item.total_return_pct >= 0 ? `+${item.total_return_pct}%` : `${item.total_return_pct}%`}
                  </strong>
                </div>
                <div>
                  <span className="text-slate-500 block text-[10px]">Max Drawdown</span>
                  <strong className="font-bold text-rose-400">{item.max_drawdown_pct}%</strong>
                </div>
                <div>
                  <span className="text-slate-500 block text-[10px] flex items-center gap-1">
                    <Clock className="w-2.5 h-2.5" /> Recovery
                  </span>
                  <strong className="text-slate-200">{item.recovery_days} days</strong>
                </div>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
