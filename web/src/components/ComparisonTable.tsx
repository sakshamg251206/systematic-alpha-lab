import Link from "next/link";

import { cn } from "@/lib/cn";
import { growth, multiple, pct, ratio } from "@/lib/format";
import { colorFor } from "@/lib/palette";
import type { Benchmark, Strategy } from "@/lib/types";

import { TableScroll } from "./ui";
import { VerdictBadge } from "./VerdictBadge";

const TH = "px-3 py-2.5 text-right text-xs font-medium text-ink-faint first:pl-0 first:text-left";
const TD = "tabular px-3 py-3 text-right first:pl-0 first:text-left";

export default function ComparisonTable({
  strategies,
  benchmarks,
}: {
  strategies: Strategy[];
  benchmarks: Benchmark[];
}) {
  const rows = [
    ...strategies.map((s) => ({ kind: "strategy" as const, key: s.key, name: s.name, slug: s.slug, verdict: s.verdict.status, m: s.metrics })),
    ...benchmarks.map((b) => ({ kind: "benchmark" as const, key: b.key, name: b.name, slug: null, verdict: null, m: b.metrics })),
  ];

  return (
    <TableScroll label="Performance comparison table">
      <table className="w-full min-w-[760px] text-sm">
        <caption className="sr-only">
          Performance after costs for each strategy and passive benchmark over the full evaluation period.
        </caption>
        <thead className="border-b border-line">
          <tr>
            <th scope="col" className={TH}>Portfolio</th>
            <th scope="col" className={TH}>Return / yr</th>
            <th scope="col" className={TH}>Volatility</th>
            <th scope="col" className={TH}>Sharpe</th>
            <th scope="col" className={TH}>Worst drop</th>
            <th scope="col" className={TH}>Money grew</th>
            <th scope="col" className={TH}>Trading / yr</th>
            <th scope="col" className={TH}>Verdict</th>
          </tr>
        </thead>
        <tbody className="divide-y divide-line/70">
          {rows.map((r) => (
            <tr key={r.key} className={cn(r.kind === "benchmark" && "text-ink-muted")}>
              <th scope="row" className={cn(TD, "font-medium")}>
                <span className="flex items-center gap-2.5">
                  <span
                    aria-hidden
                    className="inline-block h-0.5 w-4 shrink-0 rounded"
                    style={{
                      background: r.kind === "benchmark" ? "transparent" : colorFor(r.key),
                      borderTop: r.kind === "benchmark" ? `2px dashed ${colorFor(r.key)}` : undefined,
                    }}
                  />
                  {r.slug ? (
                    <Link href={`/signals/${r.slug}`} className="text-white hover:text-accent">
                      {r.name}
                    </Link>
                  ) : (
                    <span>
                      {r.name} <span className="text-xs font-normal text-ink-faint">benchmark</span>
                    </span>
                  )}
                </span>
              </th>
              <td className={TD}>{pct(r.m.cagr)}</td>
              <td className={TD}>{pct(r.m.volatility)}</td>
              <td className={TD}>{ratio(r.m.sharpe)}</td>
              <td className={cn(TD, "text-rejected/90")}>{pct(r.m.max_drawdown)}</td>
              <td className={TD}>{growth(r.m.total_return)}</td>
              <td className={TD}>{multiple(r.m.turnover)}</td>
              <td className={TD}>{r.verdict ? <VerdictBadge status={r.verdict} /> : <span className="text-ink-faint">&mdash;</span>}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </TableScroll>
  );
}
