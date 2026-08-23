import fs from "fs";
import path from "path";
import Link from "next/link";
import { notFound } from "next/navigation";
import {
  ArrowLeft,
  CheckCircle2,
  AlertTriangle,
  XCircle,
  BarChart2
} from "lucide-react";
import EquityCurve from "@/components/EquityCurve";
import RegimeBreakdown from "@/components/RegimeBreakdown";
import CrisisWindows from "@/components/CrisisWindows";

interface PageProps {
  params: Promise<{ signal: string }>;
}

const SIGNAL_SLUGS = ["momentum_ts", "momentum_cs", "reversal_st", "momentum_vol", "ensemble"];

export async function generateStaticParams() {
  return SIGNAL_SLUGS.map((slug) => ({
    signal: slug,
  }));
}

async function getSignalData(signalSlug: string) {
  try {
    const dataDir = path.join(process.cwd(), "public", "research-data");
    const valDir = path.join(process.cwd(), "..", "research", "outputs", "validation");

    const verdictsStr = fs.readFileSync(path.join(dataDir, "verdicts.json"), "utf8");
    const equityStr = fs.readFileSync(path.join(dataDir, "equity-curves.json"), "utf8");

    const verdicts = JSON.parse(verdictsStr);
    const equity = JSON.parse(equityStr);

    const sigKey = Object.keys(verdicts).find(
      (k) => k.toLowerCase() === signalSlug.toLowerCase()
    );

    if (!sigKey) return null;

    let regimes: any[] = [];
    let crisis: any[] = [];

    const regFile = path.join(valDir, `regimes_${sigKey}.csv`);
    const crisisFile = path.join(valDir, `crisis_${sigKey}.csv`);

    if (fs.existsSync(regFile)) {
      const regCsv = fs.readFileSync(regFile, "utf8").trim().split("\n");
      regimes = regCsv.slice(1).map((row) => {
        const cols = row.split(",");
        return {
          regime: cols[0],
          trading_days: parseInt(cols[1]),
          sharpe_ratio: parseFloat(cols[2]),
          ann_return_pct: parseFloat(cols[3]),
          ann_volatility_pct: parseFloat(cols[4]),
        };
      });
    }

    if (fs.existsSync(crisisFile)) {
      const crisisCsv = fs.readFileSync(crisisFile, "utf8").trim().split("\n");
      crisis = crisisCsv.slice(1).map((row) => {
        const cols = row.split(",");
        return {
          crisis_event: cols[0],
          start_date: cols[1],
          end_date: cols[2],
          total_return_pct: parseFloat(cols[3]),
          max_drawdown_pct: parseFloat(cols[4]),
          recovery_days: parseInt(cols[5]),
        };
      });
    }

    return {
      sigKey,
      verdictData: verdicts[sigKey],
      equity,
      regimes,
      crisis,
    };
  } catch (e) {
    console.error("Error loading signal deep dive data:", e);
    return null;
  }
}

export default async function SignalPage({ params }: PageProps) {
  const { signal } = await params;
  const data = await getSignalData(signal);

  if (!data) {
    notFound();
  }

  const { sigKey, verdictData, equity, regimes, crisis } = data;
  const ev = verdictData.evidence;

  const hypotheses: Record<string, string> = {
    Momentum_TS: "Medium-term trend persistence driven by market underreaction, slow information diffusion, and institutional trend-following capital flows.",
    Momentum_CS: "Capital rotation across asset classes where top quintile winners continue outperforming lagging bottom quintile assets.",
    Reversal_ST: "Mean-reversion bounce bet buying bottom quintile 5-day losers after temporary liquidity panics and forced liquidation shocks.",
    Momentum_Vol: "Equalizes risk contribution by scaling positive 12-month momentum positions inversely by 20-day realized volatility.",
    Ensemble: "Combines 4 non-correlated factor allocation signals into an equal-weighted ensemble portfolio to dampen single-factor drawdowns."
  };

  const getVerdictBadge = () => {
    switch (verdictData.verdict) {
      case "SURVIVED":
        return (
          <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-sm font-extrabold bg-emerald-500/10 text-emerald-400 border border-emerald-500/30">
            <CheckCircle2 className="w-4 h-4" /> SURVIVED
          </span>
        );
      case "CONDITIONAL":
        return (
          <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-sm font-extrabold bg-amber-500/10 text-amber-400 border border-amber-500/30">
            <AlertTriangle className="w-4 h-4" /> CONDITIONAL
          </span>
        );
      case "REJECTED":
        return (
          <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-sm font-extrabold bg-rose-500/10 text-rose-400 border border-rose-500/30">
            <XCircle className="w-4 h-4" /> REJECTED
          </span>
        );
    }
  };

  return (
    <div className="space-y-8">
      {/* Back Link */}
      <Link
        href="/"
        className="inline-flex items-center gap-2 text-xs font-semibold text-slate-400 hover:text-blue-400 transition-colors"
      >
        <ArrowLeft className="w-3.5 h-3.5" /> Back to Research Lab Overview
      </Link>

      {/* HEADER SECTION */}
      <div className="rounded-2xl border border-slate-800 bg-slate-900/60 p-6 sm:p-8 backdrop-blur-md space-y-4">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div>
            <span className="text-xs font-mono font-bold text-blue-400 uppercase tracking-widest block mb-1">
              SIGNAL DEEP DIVE
            </span>
            <h1 className="text-3xl font-black text-white">{sigKey.replace("_", " ")}</h1>
          </div>
          <div>{getVerdictBadge()}</div>
        </div>

        <div className="bg-slate-950/80 p-4 rounded-xl border border-slate-800 text-sm text-slate-300">
          <strong className="text-blue-400 block text-xs font-bold uppercase tracking-wider mb-1">
            Economic Hypothesis & Rationale
          </strong>
          {hypotheses[sigKey] || "Quantitative signal strategy evaluated across 15 ETF universe."}
        </div>

        {/* REASONING LIST */}
        <div className="space-y-2">
          <strong className="text-xs font-bold text-slate-400 uppercase tracking-wider block">
            Classification Evidence & Reasoning
          </strong>
          <ul className="grid grid-cols-1 sm:grid-cols-2 gap-2 text-xs">
            {verdictData.reasoning.map((r: string, i: number) => (
              <li key={i} className="flex items-center gap-2 bg-slate-950/40 p-2.5 rounded-lg border border-slate-800/60 text-slate-300">
                <span className="w-1.5 h-1.5 rounded-full bg-blue-400 flex-shrink-0" />
                {r}
              </li>
            ))}
          </ul>
        </div>
      </div>

      {/* METRICS GRID */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
        <div className="p-4 rounded-xl border border-slate-800 bg-slate-900/60 backdrop-blur-md">
          <span className="text-xs text-slate-500 uppercase font-semibold block">Net Sharpe</span>
          <span className="text-2xl font-black text-emerald-400">{ev.net_sharpe.toFixed(3)}</span>
        </div>
        <div className="p-4 rounded-xl border border-slate-800 bg-slate-900/60 backdrop-blur-md">
          <span className="text-xs text-slate-500 uppercase font-semibold block">Net CAGR</span>
          <span className="text-2xl font-black text-slate-100">
            {ev.net_cagr_pct >= 0 ? `+${ev.net_cagr_pct.toFixed(2)}%` : `${ev.net_cagr_pct.toFixed(2)}%`}
          </span>
        </div>
        <div className="p-4 rounded-xl border border-slate-800 bg-slate-900/60 backdrop-blur-md">
          <span className="text-xs text-slate-500 uppercase font-semibold block">Max Drawdown</span>
          <span className="text-2xl font-black text-rose-400">{ev.max_drawdown_pct.toFixed(2)}%</span>
        </div>
        <div className="p-4 rounded-xl border border-slate-800 bg-slate-900/60 backdrop-blur-md">
          <span className="text-xs text-slate-500 uppercase font-semibold block">OOS Sharpe (2017+)</span>
          <span className="text-2xl font-black text-blue-400">{ev.oos_sharpe.toFixed(3)}</span>
        </div>
      </div>

      {/* EQUITY CURVE */}
      <div className="rounded-2xl border border-slate-800 bg-slate-900/40 p-6 space-y-4">
        <h3 className="text-lg font-bold text-white flex items-center gap-2">
          <BarChart2 className="w-5 h-5 text-blue-400" /> Cumulative Equity Growth vs Benchmarks
        </h3>
        <EquityCurve dates={equity.dates} curves={equity.curves} highlightSignal={sigKey} />
      </div>

      {/* REGIME BREAKDOWN */}
      {regimes.length > 0 && <RegimeBreakdown regimesData={regimes} />}

      {/* CRISIS WINDOWS */}
      {crisis.length > 0 && <CrisisWindows crisisData={crisis} />}
    </div>
  );
}
