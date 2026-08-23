import fs from "fs";
import path from "path";
import Link from "next/link";
import { ShieldCheck, BarChart3, Layers, Sparkles, Database } from "lucide-react";
import VerdictTable from "@/components/VerdictTable";
import SignalCard from "@/components/SignalCard";
import EquityCurve from "@/components/EquityCurve";
import CostSensitivityChart from "@/components/CostSensitivityChart";

async function getLabData() {
  try {
    const dataDir = path.join(process.cwd(), "public", "research-data");
    
    const summaryStr = fs.readFileSync(path.join(dataDir, "summary.json"), "utf8");
    const equityStr = fs.readFileSync(path.join(dataDir, "equity-curves.json"), "utf8");
    const verdictsStr = fs.readFileSync(path.join(dataDir, "verdicts.json"), "utf8");
    const costsStr = fs.readFileSync(path.join(dataDir, "cost-sensitivity.json"), "utf8");

    return {
      summary: JSON.parse(summaryStr),
      equity: JSON.parse(equityStr),
      verdicts: JSON.parse(verdictsStr),
      costs: JSON.parse(costsStr),
    };
  } catch (e) {
    console.error("Error reading research data:", e);
    return null;
  }
}

export default async function HomePage() {
  const data = await getLabData();

  if (!data) {
    return (
      <div className="p-8 text-center text-rose-400">
        Failed to load research data from public/research-data/
      </div>
    );
  }

  const signalDescriptions: Record<string, string> = {
    Momentum_TS: "Holds assets where 12-month total return > 0. Eliminates short-term noise with 1-month skip window.",
    Momentum_CS: "Ranks 15 ETFs cross-sectionally by 12m momentum and holds equal-weighted top quintile winners.",
    Reversal_ST: "Mean-reversion bounce bet buying bottom quintile 5-day losers after extreme sell-offs.",
    Momentum_Vol: "Filters positive 12m momentum, scaling weights inversely by 20-day realized volatility.",
    Ensemble: "Equal-weighted multi-factor ensemble combining all 4 base strategy allocation signals."
  };

  const verdictEntries = Object.entries(data.verdicts) as [string, any][];

  return (
    <div className="space-y-12">
      {/* HERO SECTION */}
      <section className="relative rounded-2xl border border-slate-800 bg-gradient-to-b from-slate-900 via-slate-950 to-slate-950 p-8 sm:p-12 overflow-hidden shadow-2xl">
        <div className="absolute top-0 right-0 -mt-12 -mr-12 w-96 h-96 bg-blue-600/10 rounded-full blur-3xl pointer-events-none" />
        <div className="relative z-10 max-w-3xl space-y-4">
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full text-xs font-semibold bg-blue-500/10 text-blue-400 border border-blue-500/20">
            <Sparkles className="w-3.5 h-3.5" /> 20-Year Quantitative Alpha Research Lab
          </div>
          <h1 className="text-3xl sm:text-5xl font-black text-white tracking-tight leading-tight">
            Systematic Alpha Research Lab
          </h1>
          <p className="text-lg sm:text-xl font-medium text-blue-300">
            Does this trading signal survive reality?
          </p>
          <p className="text-sm text-slate-400 leading-relaxed max-w-2xl">
            We systematically test 5 quantitative trading signals across 15 ETFs over 20 years of adjusted Yahoo Finance market data (2006–2026). Every signal strictly enforces <strong className="text-slate-200">1-day execution lag</strong>, <strong className="text-slate-200">15 bps transaction fees & slippage</strong>, and <strong className="text-slate-200">100% cash fallback</strong>.
          </p>

          <div className="pt-4 flex flex-wrap gap-4 text-xs text-slate-400">
            <div className="flex items-center gap-1.5 bg-slate-900/80 px-3 py-1.5 rounded-lg border border-slate-800">
              <Database className="w-4 h-4 text-blue-400" />
              <span>15 ETFs (Equities, Bonds, Commodities, Cash)</span>
            </div>
            <div className="flex items-center gap-1.5 bg-slate-900/80 px-3 py-1.5 rounded-lg border border-slate-800">
              <BarChart3 className="w-4 h-4 text-emerald-400" />
              <span>5,191 Daily Bars (Jan 2006 – Aug 2026)</span>
            </div>
          </div>
        </div>
      </section>

      {/* VERDICT SUMMARY TABLE */}
      <section className="space-y-4">
        <div className="flex items-center justify-between">
          <h2 className="text-xl font-bold text-white flex items-center gap-2">
            <ShieldCheck className="w-5 h-5 text-blue-400" /> Quantitative Signal Verdicts
          </h2>
          <span className="text-xs text-slate-500">
            Automated Evidence-Based Classification
          </span>
        </div>
        <VerdictTable verdicts={data.verdicts} />
      </section>

      {/* EQUITY CURVES CHART */}
      <section className="space-y-4 rounded-2xl border border-slate-800 bg-slate-900/40 p-6">
        <div className="flex items-center justify-between">
          <h2 className="text-xl font-bold text-white flex items-center gap-2">
            <BarChart3 className="w-5 h-5 text-emerald-400" /> 20-Year Cumulative Equity Growth ($100k Base)
          </h2>
          <span className="text-xs text-slate-400 bg-slate-800/80 px-2.5 py-1 rounded">
            Subsampled 5-Day Increments
          </span>
        </div>
        <EquityCurve dates={data.equity.dates} curves={data.equity.curves} />
      </section>

      {/* SIGNAL CARDS GRID */}
      <section className="space-y-4">
        <h2 className="text-xl font-bold text-white flex items-center gap-2">
          <Layers className="w-5 h-5 text-purple-400" /> Signal Deep Dive Overview
        </h2>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {verdictEntries.map(([key, vItem]) => (
            <SignalCard
              key={key}
              signalKey={key}
              name={key.replace("_", " ")}
              verdict={vItem.verdict}
              sharpe={vItem.evidence.net_sharpe}
              cagr={vItem.evidence.net_cagr_pct}
              maxDD={vItem.evidence.max_drawdown_pct}
              description={signalDescriptions[key] || "Quantitative signal strategy"}
            />
          ))}
        </div>
      </section>

      {/* COST SENSITIVITY CHART */}
      <section className="space-y-4 rounded-2xl border border-slate-800 bg-slate-900/40 p-6">
        <h2 className="text-xl font-bold text-white flex items-center gap-2">
          <BarChart3 className="w-5 h-5 text-amber-400" /> Transaction Cost Sensitivity (1, 5, 10, 25 bps)
        </h2>
        <p className="text-xs text-slate-400">
          Measures terminal portfolio value impact across transaction cost assumptions. High-turnover strategies like Short-Term Reversal decay rapidly under realistic fee drag.
        </p>
        <CostSensitivityChart costData={data.costs} />
      </section>
    </div>
  );
}
