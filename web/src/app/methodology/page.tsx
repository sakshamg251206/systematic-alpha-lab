import { BookOpen, Database, ShieldCheck, Layers, Cpu, Scale } from "lucide-react";

export default function MethodologyPage() {
  return (
    <div className="space-y-10 max-w-5xl mx-auto">
      {/* HEADER */}
      <div className="border-b border-slate-800 pb-6 space-y-2">
        <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full text-xs font-semibold bg-blue-500/10 text-blue-400 border border-blue-500/20">
          <BookOpen className="w-3.5 h-3.5" /> Quantitative Methodology & Protocol Specification
        </div>
        <h1 className="text-3xl font-black text-white">Systematic Research Methodology</h1>
        <p className="text-sm text-slate-400">
          Complete mathematical formulation, data lineage rules, transaction cost modeling, and verdict criteria.
        </p>
      </div>

      {/* 1. DATA SOURCES & UNIVERSE */}
      <section className="space-y-4 rounded-xl border border-slate-800 bg-slate-900/60 p-6 backdrop-blur-md">
        <h2 className="text-xl font-bold text-white flex items-center gap-2">
          <Database className="w-5 h-5 text-blue-400" /> 1. Data Sources & 15-ETF Universe Specs
        </h2>
        <p className="text-xs text-slate-400 leading-relaxed">
          Historical data is downloaded directly from Yahoo Finance utilizing dividend and stock-split adjusted prices (<code className="text-blue-300">auto_adjust=True</code>). Raw CSV responses are cached to <code className="text-blue-300">research/data/raw/</code> and verified using cryptographic **SHA256 checksums** for 100% offline backtest reproducibility.
        </p>

        <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-4 gap-3 text-xs pt-2">
          <div className="p-3 rounded-lg bg-slate-950/60 border border-slate-800">
            <strong className="text-blue-400 block mb-1">Equities</strong>
            <span className="text-slate-400">SPY (S&P 500), QQQ (Nasdaq 100), IWM (Russell 2000), EFA (Dev Intl), EEM (Emerging)</span>
          </div>
          <div className="p-3 rounded-lg bg-slate-950/60 border border-slate-800">
            <strong className="text-emerald-400 block mb-1">Fixed Income</strong>
            <span className="text-slate-400">SHY (1-3Y), IEF (7-10Y), TLT (20+Y), TIP (TIPS), LQD (IG Corp), HYG (High Yield)</span>
          </div>
          <div className="p-3 rounded-lg bg-slate-950/60 border border-slate-800">
            <strong className="text-amber-400 block mb-1">Commodities</strong>
            <span className="text-slate-400">DBC (Broad Commodity Index), GLD (SPDR Gold Shares)</span>
          </div>
          <div className="p-3 rounded-lg bg-slate-950/60 border border-slate-800">
            <strong className="text-purple-400 block mb-1">Cash Equivalents</strong>
            <span className="text-slate-400">BIL (1-3M T-Bill), SHV (Short Duration Treasury)</span>
          </div>
        </div>

        <div className="p-3.5 rounded-lg bg-amber-500/10 border border-amber-500/20 text-xs text-amber-300">
          <strong>Universe Inception Rule:</strong> The master trading calendar starts on <strong>2006-01-03</strong>. Assets established after 2006 (e.g. HYG in Apr 2007, BIL in May 2007) enter dynamically on their official inception dates. Dates prior to inception remain <code className="bg-slate-900 px-1 py-0.5 rounded text-amber-200">NaN</code> (uninvestable) to prevent lookahead or survivorship bias.
        </div>
      </section>

      {/* 2. SIGNAL FORMULATIONS */}
      <section className="space-y-4 rounded-xl border border-slate-800 bg-slate-900/60 p-6 backdrop-blur-md">
        <h2 className="text-xl font-bold text-white flex items-center gap-2">
          <Layers className="w-5 h-5 text-purple-400" /> 2. Signal Construction Rules
        </h2>
        <div className="space-y-3 text-xs text-slate-300">
          <div className="p-3.5 rounded-lg bg-slate-950/60 border border-slate-800">
            <strong className="text-white block text-sm mb-1">Time-Series Momentum (TSM)</strong>
            Evaluates trailing 12-month return (<code className="text-blue-300">P_t / P_{`t-252`} - 1</code>). Holds assets with 12m return &gt; 0 with 1-month skip to eliminate short-term reversal noise.
          </div>
          <div className="p-3.5 rounded-lg bg-slate-950/60 border border-slate-800">
            <strong className="text-white block text-sm mb-1">Cross-Sectional Momentum (CSM)</strong>
            Ranks all active ETFs on date t by 12-month momentum and allocates equal weights to the top quintile (strongest 20%).
          </div>
          <div className="p-3.5 rounded-lg bg-slate-950/60 border border-slate-800">
            <strong className="text-white block text-sm mb-1">Short-Term Reversal (STR)</strong>
            Buys the bottom quintile (weakest 20% by 5-day return) betting on mean-reversion liquidity recovery.
          </div>
          <div className="p-3.5 rounded-lg bg-slate-950/60 border border-slate-800">
            <strong className="text-white block text-sm mb-1">Volatility-Scaled Momentum (VSM)</strong>
            Scales positive 12-month momentum positions inversely by 20-day realized volatility (<code className="text-blue-300">1 / σ_20d</code>), normalizing portfolio weights to 1.0.
          </div>
          <div className="p-3.5 rounded-lg bg-slate-950/60 border border-slate-800">
            <strong className="text-white block text-sm mb-1">Equal-Weight Ensemble (ENS)</strong>
            Averages allocation weights from all 4 base strategies to dampen factor-specific drawdowns.
          </div>
        </div>
      </section>

      {/* 3. BACKTEST METHODOLOGY */}
      <section className="space-y-4 rounded-xl border border-slate-800 bg-slate-900/60 p-6 backdrop-blur-md">
        <h2 className="text-xl font-bold text-white flex items-center gap-2">
          <Cpu className="w-5 h-5 text-emerald-400" /> 3. Backtest Engine & Cost Model
        </h2>
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 text-xs">
          <div className="p-4 rounded-lg bg-slate-950/60 border border-slate-800">
            <strong className="text-emerald-400 block mb-1">Execution Lag</strong>
            <span>1 trading day lag (<code className="text-slate-200">t+1</code> execution). Positions decided on date t take effect at market close on t+1 to eliminate lookahead bias.</span>
          </div>
          <div className="p-4 rounded-lg bg-slate-950/60 border border-slate-800">
            <strong className="text-emerald-400 block mb-1">Transaction Costs</strong>
            <span>10 bps transaction fee + 5 bps estimated slippage (15 bps total cost per dollar of turnover: <code className="text-slate-200">cost = turnover × 0.0015</code>).</span>
          </div>
          <div className="p-4 rounded-lg bg-slate-950/60 border border-slate-800">
            <strong className="text-emerald-400 block mb-1">Cash Fallback</strong>
            <span>Unallocated portfolio weight is automatically assigned to ultra-short T-bills (<code className="text-slate-200">BIL</code> / <code className="text-slate-200">SHV</code>), preventing cash drag.</span>
          </div>
        </div>
      </section>

      {/* 4. VERDICT CRITERIA */}
      <section className="space-y-4 rounded-xl border border-slate-800 bg-slate-900/60 p-6 backdrop-blur-md">
        <h2 className="text-xl font-bold text-white flex items-center gap-2">
          <Scale className="w-5 h-5 text-amber-400" /> 4. Verdict Classification Thresholds
        </h2>
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 text-xs">
          <div className="p-4 rounded-lg bg-emerald-500/10 border border-emerald-500/20 text-emerald-300">
            <strong className="text-emerald-400 block text-sm mb-2">✅ SURVIVED</strong>
            <ul className="space-y-1.5 list-disc list-inside">
              <li>Net Sharpe Ratio ≥ 0.50</li>
              <li>Net CAGR &gt; Cash (2.0%)</li>
              <li>Max Drawdown &lt; 25.0%</li>
              <li>Turnover &lt; 8.0x</li>
              <li>OOS Sharpe (2017+) ≥ 0.30</li>
            </ul>
          </div>
          <div className="p-4 rounded-lg bg-amber-500/10 border border-amber-500/20 text-amber-300">
            <strong className="text-amber-400 block text-sm mb-2">⚠️ CONDITIONAL</strong>
            <ul className="space-y-1.5 list-disc list-inside">
              <li>Net Sharpe in [0.40, 0.50)</li>
              <li>OR Max DD &gt; 25.0%</li>
              <li>OR alpha generated only in specific market regimes</li>
            </ul>
          </div>
          <div className="p-4 rounded-lg bg-rose-500/10 border border-rose-500/20 text-rose-300">
            <strong className="text-rose-400 block text-sm mb-2">❌ REJECTED</strong>
            <ul className="space-y-1.5 list-disc list-inside">
              <li>Net Sharpe Ratio &lt; 0.40</li>
              <li>OR Turnover &gt; 10.0x</li>
              <li>OR OOS Sharpe (2017+) &lt; 0.20</li>
            </ul>
          </div>
        </div>
      </section>
    </div>
  );
}
