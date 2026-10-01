import { cn } from "@/lib/cn";
import { longDate, multiple, pct, ratio, usd } from "@/lib/format";
import type { CostScenario, CrisisRow, Metrics, RegimeRow, RobustnessRow } from "@/lib/types";

import { Empty, TableScroll } from "./ui";

const TH = "px-3 py-2.5 text-right text-xs font-medium text-ink-faint first:pl-0 first:text-left";
const TD = "tabular px-3 py-2.5 text-right first:pl-0 first:text-left";

function signed(x: number) {
  return <span className={x < 0 ? "text-rejected" : "text-survived"}>{pct(x, 1, true)}</span>;
}

export function SplitTable({
  inSample,
  outOfSample,
  trainEnd,
  testStart,
}: {
  inSample: Metrics;
  outOfSample: Metrics;
  trainEnd: string;
  testStart: string;
}) {
  const rows: [string, (m: Metrics) => string][] = [
    ["Return / yr", (m) => pct(m.cagr)],
    ["Sharpe ratio", (m) => ratio(m.sharpe)],
    ["Volatility", (m) => pct(m.volatility)],
    ["Worst drop", (m) => pct(m.max_drawdown)],
  ];
  return (
    <table className="w-full text-sm">
      <caption className="sr-only">In-sample versus out-of-sample performance</caption>
      <thead className="border-b border-line">
        <tr>
          <th scope="col" className={TH}>Metric</th>
          <th scope="col" className={TH}>
            In-sample
            <span className="block font-normal">{inSample.start.slice(0, 4)}&ndash;{trainEnd.slice(0, 4)}</span>
          </th>
          <th scope="col" className={TH}>
            After (out-of-sample)
            <span className="block font-normal">{testStart.slice(0, 4)}&ndash;{outOfSample.end.slice(0, 4)}</span>
          </th>
        </tr>
      </thead>
      <tbody className="divide-y divide-line/70">
        {rows.map(([label, fmt]) => (
          <tr key={label}>
            <th scope="row" className={cn(TD, "font-normal text-ink-muted")}>{label}</th>
            <td className={TD}>{fmt(inSample)}</td>
            <td className={cn(TD, "font-medium text-white")}>{fmt(outOfSample)}</td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}

export function RegimeTable({ rows }: { rows: RegimeRow[] }) {
  if (!rows.length) return <Empty>No regime data available.</Empty>;
  return (
    <TableScroll label="Performance by market regime">
      <table className="w-full min-w-[520px] text-sm">
        <caption className="sr-only">Performance by market regime</caption>
        <thead className="border-b border-line">
          <tr>
            <th scope="col" className={TH}>Market condition</th>
            <th scope="col" className={TH}>Share of days</th>
            <th scope="col" className={TH}>Avg. return / yr</th>
            <th scope="col" className={TH}>Sharpe</th>
          </tr>
        </thead>
        <tbody className="divide-y divide-line/70">
          {rows.map((r) => (
            <tr key={r.key}>
              <th scope="row" className={cn(TD, "font-normal")}>
                <span className="text-white">{r.label}</span>
                <span className="block text-xs text-ink-faint">{r.description}</span>
              </th>
              <td className={TD}>{pct(r.share_of_days, 0)}</td>
              <td className={TD}>{signed(r.annualized_return)}</td>
              <td className={TD}>{ratio(r.sharpe)}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </TableScroll>
  );
}

export function CrisisTable({ rows }: { rows: CrisisRow[] }) {
  if (!rows.length) return <Empty>No crisis windows fall inside the evaluation period.</Empty>;
  return (
    <TableScroll label="Performance during market crises">
      <table className="w-full min-w-[560px] text-sm">
        <caption className="sr-only">Performance during historical market crises</caption>
        <thead className="border-b border-line">
          <tr>
            <th scope="col" className={TH}>Crisis</th>
            <th scope="col" className={TH}>Return</th>
            <th scope="col" className={TH}>Worst drop</th>
            <th scope="col" className={TH}>Back to prior high</th>
          </tr>
        </thead>
        <tbody className="divide-y divide-line/70">
          {rows.map((r) => (
            <tr key={r.name}>
              <th scope="row" className={cn(TD, "font-normal")}>
                <span className="text-white">{r.name}</span>
                <span className="block text-xs text-ink-faint">
                  {longDate(r.start)} &ndash; {longDate(r.end)}
                </span>
              </th>
              <td className={TD}>{signed(r.total_return)}</td>
              <td className={cn(TD, "text-rejected/90")}>{pct(r.max_drawdown)}</td>
              <td className={TD}>
                {r.recovery_days === null ? (
                  <span className="text-conditional">Not yet</span>
                ) : r.recovery_days === 0 ? (
                  <span className="text-ink-muted">No loss</span>
                ) : (
                  `${r.recovery_days} trading days`
                )}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </TableScroll>
  );
}

export function CostTable({ rows, baselineBps }: { rows: CostScenario[]; baselineBps: number }) {
  return (
    <table className="w-full text-sm">
      <caption className="sr-only">Results at different trading-cost assumptions</caption>
      <thead className="border-b border-line">
        <tr>
          <th scope="col" className={TH}>Cost per trade</th>
          <th scope="col" className={TH}>Return / yr</th>
          <th scope="col" className={TH}>Sharpe</th>
          <th scope="col" className={TH}>Final value</th>
        </tr>
      </thead>
      <tbody className="divide-y divide-line/70">
        {rows.map((r) => (
          <tr key={r.cost_bps} className={cn(r.cost_bps === baselineBps && "bg-accent/5")}>
            <th scope="row" className={cn(TD, "font-normal")}>
              {r.cost_bps} bps{r.cost_bps === baselineBps && <span className="ml-2 text-xs text-accent">used</span>}
            </th>
            <td className={TD}>{pct(r.cagr)}</td>
            <td className={TD}>{ratio(r.sharpe)}</td>
            <td className={TD}>{usd(r.final_value)}</td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}

/** Heat-map table of Sharpe ratios across lookback x rebalance frequency. */
export function RobustnessGrid({
  rows,
  title,
  passSharpe,
  rejectSharpe,
}: {
  rows: RobustnessRow[];
  title: string;
  passSharpe: number;
  rejectSharpe: number;
}) {
  const lookbacks = [...new Set(rows.map((r) => r.lookback_days))].sort((a, b) => a - b);
  const freqs = (["monthly", "quarterly", "annual"] as const).filter((f) => rows.some((r) => r.rebalance === f));
  const cell = (lb: number, f: string) => rows.find((r) => r.lookback_days === lb && r.rebalance === f);

  const tone = (s: number) =>
    s >= passSharpe
      ? "bg-survived/20 text-survived"
      : s >= rejectSharpe
        ? "bg-conditional/15 text-conditional"
        : "bg-rejected/10 text-rejected";

  return (
    <div>
      <p className="mb-2 text-sm font-medium text-white">{title}</p>
      <table className="w-full table-fixed text-sm">
        <caption className="sr-only">Sharpe ratio of {title} for each lookback and rebalance frequency</caption>
        <thead>
          <tr>
            <th scope="col" className="pb-2 text-left text-xs font-medium text-ink-faint">Lookback</th>
            {freqs.map((f) => (
              <th key={f} scope="col" className="pb-2 text-center text-xs font-medium capitalize text-ink-faint">
                {f}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {lookbacks.map((lb) => (
            <tr key={lb}>
              <th scope="row" className="py-1 pr-2 text-left text-xs font-normal text-ink-muted">
                {Math.round(lb / 21)} months
              </th>
              {freqs.map((f) => {
                const r = cell(lb, f);
                return (
                  <td key={f} className="p-1">
                    {r ? (
                      <div
                        className={cn(
                          "tabular rounded-md py-2 text-center text-sm font-semibold",
                          tone(r.sharpe),
                          r.is_baseline && "ring-2 ring-accent",
                        )}
                        title={`Return ${pct(r.cagr)} / yr, worst drop ${pct(r.max_drawdown)}, trading ${multiple(r.turnover)} / yr`}
                      >
                        {ratio(r.sharpe)}
                      </div>
                    ) : (
                      <div className="py-2 text-center text-ink-faint">&mdash;</div>
                    )}
                  </td>
                );
              })}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
