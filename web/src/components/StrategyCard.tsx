import { ArrowRight } from "lucide-react";
import Link from "next/link";

import { pct, ratio } from "@/lib/format";
import { colorFor } from "@/lib/palette";
import type { Strategy } from "@/lib/types";

import { VerdictBadge } from "./VerdictBadge";

export default function StrategyCard({ strategy }: { strategy: Strategy }) {
  const { metrics: m } = strategy;
  const failed = strategy.verdict.checks.filter((c) => !c.passed).length;
  return (
    <Link
      href={`/signals/${strategy.slug}`}
      className="group flex h-full flex-col rounded-2xl border border-line bg-surface/80 p-5 transition hover:border-line-strong hover:bg-surface-raised/70"
    >
      <div className="flex items-start justify-between gap-3">
        <div>
          <p className="flex items-center gap-2 text-xs font-medium text-ink-faint">
            <span aria-hidden className="size-2 rounded-full" style={{ background: colorFor(strategy.key) }} />
            {strategy.family}
          </p>
          <h3 className="mt-1 font-semibold leading-snug text-white">{strategy.name}</h3>
        </div>
        <VerdictBadge status={strategy.verdict.status} />
      </div>

      <p className="mt-3 flex-1 text-sm leading-relaxed text-ink-muted">{strategy.summary}</p>

      <dl className="tabular mt-5 grid grid-cols-3 gap-2 border-t border-line pt-4 text-center">
        <div>
          <dt className="text-[11px] text-ink-faint">Return / yr</dt>
          <dd className="mt-0.5 font-semibold text-white">{pct(m.cagr)}</dd>
        </div>
        <div>
          <dt className="text-[11px] text-ink-faint">Sharpe</dt>
          <dd className="mt-0.5 font-semibold text-white">{ratio(m.sharpe)}</dd>
        </div>
        <div>
          <dt className="text-[11px] text-ink-faint">Worst drop</dt>
          <dd className="mt-0.5 font-semibold text-rejected">{pct(m.max_drawdown, 0)}</dd>
        </div>
      </dl>

      <p className="mt-4 flex items-center justify-between text-xs">
        <span className="text-ink-faint">
          {failed === 0 ? "Passed 5 of 5 tests" : `Passed ${5 - failed} of 5 tests`}
        </span>
        <span className="flex items-center gap-1 font-medium text-accent">
          Details <ArrowRight aria-hidden className="size-3.5 transition-transform group-hover:translate-x-0.5" />
        </span>
      </p>
    </Link>
  );
}
