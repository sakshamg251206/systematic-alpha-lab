import { Check, X } from "lucide-react";

import { cn } from "@/lib/cn";
import { checkValue, thresholdLabel } from "@/lib/format";
import type { Strategy } from "@/lib/types";

const EXPLAIN: Record<string, string> = {
  sharpe: "Return earned per unit of risk, after costs. Higher is better.",
  cagr: "Average yearly growth must beat what T-bills roughly pay.",
  drawdown: "The largest fall from a previous high. Smaller is better.",
  turnover: "How much of the portfolio is traded each year. More trading means more costs.",
  oos_sharpe: "Risk-adjusted return in the years after the rules were fixed.",
};

export default function VerdictChecklist({ strategy }: { strategy: Strategy }) {
  const { verdict } = strategy;
  return (
    <div className="space-y-4">
      <ul className="divide-y divide-line/70">
        {verdict.checks.map((c) => (
          <li key={c.id} className="flex items-start gap-3 py-3 first:pt-0 last:pb-0">
            <span
              className={cn(
                "mt-0.5 grid size-5 shrink-0 place-items-center rounded-full",
                c.passed ? "bg-survived/15 text-survived" : "bg-rejected/15 text-rejected",
              )}
            >
              {c.passed ? <Check aria-hidden className="size-3.5" /> : <X aria-hidden className="size-3.5" />}
              <span className="sr-only">{c.passed ? "Passed" : "Failed"}</span>
            </span>
            <div className="min-w-0 flex-1">
              <div className="flex flex-wrap items-baseline justify-between gap-x-3">
                <p className="text-sm font-medium text-white">{c.label}</p>
                <p className="tabular text-sm">
                  <span className={c.passed ? "text-white" : "text-rejected"}>{checkValue(c.value, c.unit)}</span>
                  <span className="text-ink-faint"> &nbsp;needs {thresholdLabel(c.comparator, c.threshold, c.unit)}</span>
                </p>
              </div>
              <p className="mt-0.5 text-xs text-ink-faint">{EXPLAIN[c.id]}</p>
            </div>
          </li>
        ))}
      </ul>
      {verdict.status === "REJECTED" && (
        <div className="rounded-xl border border-rejected/25 bg-rejected/5 px-4 py-3 text-sm">
          <p className="font-medium text-white">Why it was rejected</p>
          <ul className="mt-1 list-disc space-y-0.5 pl-5 text-ink-muted">
            {verdict.reasons.map((r) => (
              <li key={r}>{r}</li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}
