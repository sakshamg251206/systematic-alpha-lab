export default function Footer() {
  return (
    <footer className="border-t border-slate-800 bg-slate-950 py-8 mt-16 text-slate-400 text-sm">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 flex flex-col md:flex-row justify-between items-center gap-4">
        <div>
          <p className="font-semibold text-slate-300">Systematic Alpha Research Lab</p>
          <p className="text-xs text-slate-500 mt-1">Evaluating 5 Quantitative Alpha Trading Signals across 15 ETFs (2006–2026)</p>
        </div>
        <div className="text-xs text-slate-500">
          Strict 1-Day Execution Lag • 10 bps Transaction Fee Model • Real Yahoo Finance Data
        </div>
      </div>
    </footer>
  );
}
