import { ArrowLeft, ArrowRight } from "lucide-react";
import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";

import { CostTable, CrisisTable, RegimeTable, SplitTable } from "@/components/AnalysisTables";
import AnnualReturnsChart from "@/components/charts/AnnualReturnsChart";
import PerformanceChart from "@/components/charts/PerformanceChart";
import { Card, SectionHeader, Stat } from "@/components/ui";
import { VERDICT_MEANING, VerdictBadge } from "@/components/VerdictBadge";
import VerdictChecklist from "@/components/VerdictChecklist";
import { getLabResults, getStrategy } from "@/lib/data";
import { longDate, monthYear, multiple, pct, ratio, usd } from "@/lib/format";
import { colorFor } from "@/lib/palette";

interface Props {
  params: Promise<{ slug: string }>;
}

export const dynamicParams = false;

export function generateStaticParams() {
  return getLabResults().strategies.map((s) => ({ slug: s.slug }));
}

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const strategy = getStrategy((await params).slug);
  if (!strategy) return {};
  return {
    title: `${strategy.name} (${strategy.verdict.status.toLowerCase()})`,
    description: `${strategy.summary} ${VERDICT_MEANING[strategy.verdict.status]}`,
  };
}

export default async function StrategyPage({ params }: Props) {
  const { slug } = await params;
  const strategy = getStrategy(slug);
  if (!strategy) notFound();

  const data = getLabResults();
  const { meta, benchmarks, strategies } = data;
  const m = strategy.metrics;
  const spy = benchmarks.find((b) => b.key === "SPY_Buy_Hold");
  const sixtyForty = benchmarks.find((b) => b.key === "Portfolio_60_40");

  const index = strategies.findIndex((s) => s.key === strategy.key);
  const prev = strategies[(index - 1 + strategies.length) % strategies.length];
  const next = strategies[(index + 1) % strategies.length];

  const chartSeries = [
    { ...strategy, benchmark: false },
    ...benchmarks.map((b) => ({ ...b, benchmark: true })),
  ].map((p, i) => ({
    key: p.key,
    name: p.name,
    color: colorFor(p.key, i),
    benchmark: p.benchmark,
    nav: p.series.nav,
    drawdown: p.series.drawdown,
  }));

  const annualSeries = [
    { key: strategy.key, name: strategy.name, color: colorFor(strategy.key), returns: strategy.annual_returns },
    ...(spy ? [{ key: spy.key, name: spy.name, color: "#64748b", returns: spy.annual_returns }] : []),
  ];

  const finalValue = meta.initial_capital * (1 + m.total_return);
  const vs = sixtyForty ?? spy;

  return (
    <article className="space-y-14">
      <nav aria-label="Breadcrumb" className="text-sm">
        <Link href="/#verdicts" className="inline-flex items-center gap-1.5 text-ink-muted hover:text-white">
          <ArrowLeft aria-hidden className="size-4" /> All strategies
        </Link>
      </nav>

      {/* ------------------------------------------------------------ Header */}
      <header className="space-y-5">
        <div className="flex flex-wrap items-center gap-3">
          <p className="flex items-center gap-2 text-sm text-ink-faint">
            <span aria-hidden className="size-2.5 rounded-full" style={{ background: colorFor(strategy.key) }} />
            {strategy.family}
          </p>
          <VerdictBadge status={strategy.verdict.status} size="lg" />
        </div>
        <h1 className="text-3xl font-semibold tracking-tight text-white sm:text-4xl">{strategy.name}</h1>
        <p className="max-w-3xl text-lg leading-relaxed text-ink-muted">{strategy.summary}</p>
        <p className="max-w-3xl text-sm text-ink-faint">{VERDICT_MEANING[strategy.verdict.status]}</p>
      </header>

      <dl className="grid grid-cols-2 gap-3 md:grid-cols-3 lg:grid-cols-6">
        <Stat label="Return / yr" value={pct(m.cagr)} hint={vs ? `${vs.name}: ${pct(vs.metrics.cagr)}` : undefined} />
        <Stat label="Sharpe ratio" value={ratio(m.sharpe)} hint={vs ? `${vs.name}: ${ratio(vs.metrics.sharpe)}` : undefined} />
        <Stat label="Worst drop" value={pct(m.max_drawdown)} tone="negative" hint={vs ? `${vs.name}: ${pct(vs.metrics.max_drawdown)}` : undefined} />
        <Stat label="Volatility" value={pct(m.volatility)} hint="annualised" />
        <Stat label="Trading / yr" value={multiple(m.turnover)} hint={`costs ${pct(m.cost_drag, 2)} / yr`} />
        <Stat label={`${usd(meta.initial_capital, true)} became`} value={usd(finalValue, true)} hint={`by ${monthYear(m.end)}`} />
      </dl>

      {/* -------------------------------------------------- Rule + verdict */}
      <section className="grid gap-6 lg:grid-cols-2 [&>*]:min-w-0" aria-label="Rule and verdict">
        <Card className="space-y-5">
          <div>
            <h2 className="text-sm font-semibold uppercase tracking-wider text-accent">The rule</h2>
            <p className="mt-2 leading-relaxed text-ink">{strategy.rule}</p>
          </div>
          <div>
            <h2 className="text-sm font-semibold uppercase tracking-wider text-accent">Why it might work</h2>
            <p className="mt-2 leading-relaxed text-ink-muted">{strategy.hypothesis}</p>
          </div>
          <div>
            <h2 className="text-sm font-semibold uppercase tracking-wider text-accent">Applied with</h2>
            <p className="mt-2 text-sm leading-relaxed text-ink-muted">
              {meta.rebalance_frequency[0].toUpperCase() + meta.rebalance_frequency.slice(1)} rebalancing, trades executed{" "}
              {meta.execution_lag_days} trading day{meta.execution_lag_days === 1 ? "" : "s"} after the signal, {meta.total_cost_bps} bps cost per trade, and any
              uninvested money held in a T-bill ETF.
            </p>
          </div>
        </Card>
        <Card>
          <h2 className="mb-4 text-sm font-semibold uppercase tracking-wider text-accent">The five tests</h2>
          <VerdictChecklist strategy={strategy} />
        </Card>
      </section>

      {/* ----------------------------------------------------- Performance */}
      <section aria-labelledby="perf-title">
        <SectionHeader
          id="perf-title"
          title="Growth and drawdowns versus benchmarks"
          description="The highlighted line is this strategy; dashed lines are passive benchmarks. Toggle lines below the chart."
        />
        <Card>
          <PerformanceChart
            dates={data.dates}
            series={chartSeries}
            initialCapital={meta.initial_capital}
            highlight={strategy.key}
          />
        </Card>
      </section>

      <section aria-labelledby="annual-title">
        <SectionHeader
          id="annual-title"
          title="Year by year"
          description={`Calendar-year returns. ${meta.evaluation_start.slice(0, 4)} and ${meta.evaluation_end.slice(0, 4)} are partial years.`}
        />
        <Card>
          <AnnualReturnsChart series={annualSeries} />
        </Card>
      </section>

      {/* ------------------------------------------------------ Validation */}
      <section className="grid gap-6 lg:grid-cols-2 [&>*]:min-w-0" aria-label="Validation">
        <div>
          <SectionHeader
            title="Did it hold up after it was designed?"
            description={
              strategy.split.sharpe_retained === null
                ? "The strategy had no positive risk-adjusted return before the split, so there was nothing to hold on to."
                : `After ${meta.test_start.slice(0, 4)} it kept ${pct(strategy.split.sharpe_retained, 0)} of its earlier Sharpe ratio.`
            }
          />
          <Card>
            <SplitTable
              inSample={strategy.split.in_sample}
              outOfSample={strategy.split.out_of_sample}
              trainEnd={meta.train_end}
              testStart={meta.test_start}
            />
          </Card>
        </div>
        <div>
          <SectionHeader
            title="Sensitivity to trading costs"
            description="The same strategy re-run at different costs per trade."
          />
          <Card>
            <CostTable rows={strategy.cost_sensitivity} baselineBps={meta.total_cost_bps} />
          </Card>
        </div>
      </section>

      <section aria-labelledby="crisis-title">
        <SectionHeader
          id="crisis-title"
          title="Through the crises"
          description="Return over each episode, the worst fall inside it, and how long the strategy took to regain its pre-crisis high."
        />
        <Card>
          <CrisisTable rows={strategy.crises} />
        </Card>
      </section>

      <section className="grid gap-6 lg:grid-cols-5 [&>*]:min-w-0" aria-label="Regimes and allocation">
        <div className="lg:col-span-3">
          <SectionHeader
            title="In different market conditions"
            description="Average yearly return and Sharpe ratio on days that fell into each condition."
          />
          <Card>
            <RegimeTable rows={strategy.regimes} />
          </Card>
        </div>
        <div className="lg:col-span-2">
          <SectionHeader
            title="What it holds now"
            description={`Portfolio weights at the close on ${longDate(strategy.allocation.as_of)}.`}
          />
          <Card>
            <ul className="space-y-3">
              {strategy.allocation.weights.map((w) => {
                const asset = data.universe.find((u) => u.ticker === w.ticker);
                return (
                  <li key={w.ticker}>
                    <div className="flex items-baseline justify-between gap-3 text-sm">
                      <span>
                        <span className="font-mono font-medium text-white">{w.ticker}</span>{" "}
                        <span className="text-ink-faint">{asset?.sub_category}</span>
                      </span>
                      <span className="tabular text-ink">{pct(w.weight)}</span>
                    </div>
                    <div className="mt-1 h-1.5 overflow-hidden rounded-full bg-line" aria-hidden>
                      <div
                        className="h-full rounded-full"
                        style={{ width: `${Math.max(w.weight * 100, 1)}%`, background: colorFor(strategy.key) }}
                      />
                    </div>
                  </li>
                );
              })}
            </ul>
          </Card>
        </div>
      </section>

      <nav aria-label="Other strategies" className="grid gap-3 border-t border-line pt-8 sm:grid-cols-2">
        <Link href={`/signals/${prev.slug}`} className="group rounded-xl border border-line p-4 hover:border-line-strong">
          <span className="flex items-center gap-1 text-xs text-ink-faint">
            <ArrowLeft aria-hidden className="size-3.5" /> Previous
          </span>
          <span className="mt-1 block font-medium text-white group-hover:text-accent">{prev.name}</span>
        </Link>
        <Link href={`/signals/${next.slug}`} className="group rounded-xl border border-line p-4 text-right hover:border-line-strong">
          <span className="flex items-center justify-end gap-1 text-xs text-ink-faint">
            Next <ArrowRight aria-hidden className="size-3.5" />
          </span>
          <span className="mt-1 block font-medium text-white group-hover:text-accent">{next.name}</span>
        </Link>
      </nav>
    </article>
  );
}
