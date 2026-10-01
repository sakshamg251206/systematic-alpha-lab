import { ArrowDown, BookOpen, FlaskConical, Gavel, LineChart } from "lucide-react";
import Link from "next/link";

import { RobustnessGrid } from "@/components/AnalysisTables";
import CostSensitivityChart from "@/components/charts/CostSensitivityChart";
import PerformanceChart from "@/components/charts/PerformanceChart";
import ComparisonTable from "@/components/ComparisonTable";
import Glossary from "@/components/Glossary";
import StrategyCard from "@/components/StrategyCard";
import { Callout, Card, SectionHeader } from "@/components/ui";
import { VERDICT_MEANING, VerdictBadge } from "@/components/VerdictBadge";
import { getLabResults, getPortfolios } from "@/lib/data";
import { monthYear, pct, usd } from "@/lib/format";
import { colorFor } from "@/lib/palette";
import type { VerdictStatus } from "@/lib/types";

const STEPS = [
  {
    Icon: FlaskConical,
    title: "1. Write down a rule",
    body: "Each strategy is a plain, mechanical rule such as “buy what went up over the past year”. No discretion, no tweaking after the fact.",
  },
  {
    Icon: LineChart,
    title: "2. Replay history honestly",
    body: "The rule is run day by day on real ETF prices. It only sees data it would have had, trades a day later, and pays a cost on every trade.",
  },
  {
    Icon: Gavel,
    title: "3. Judge it by fixed criteria",
    body: "Every strategy faces the same five pass/fail tests, decided in advance. The verdict is computed, never hand-picked.",
  },
];

export default function HomePage() {
  const data = getLabResults();
  const { meta, strategies, benchmarks, robustness, verdict_rules: rules } = data;
  const portfolios = getPortfolios(data);
  const spy = benchmarks.find((b) => b.key === "SPY_Buy_Hold");

  const counts = strategies.reduce(
    (acc, s) => ({ ...acc, [s.verdict.status]: (acc[s.verdict.status] ?? 0) + 1 }),
    {} as Partial<Record<VerdictStatus, number>>,
  );
  const survivors = strategies.filter((s) => s.verdict.status === "SURVIVED");
  const years = strategies[0].metrics.years;

  const chartSeries = portfolios.map((p, i) => ({
    key: p.key,
    name: p.name,
    color: colorFor(p.key, i),
    benchmark: p.kind === "benchmark",
    nav: p.series.nav,
    drawdown: p.series.drawdown,
  }));

  const robustnessBy = (key: string) => robustness.filter((r) => r.strategy === key);
  const robustnessKeys = [...new Set(robustness.map((r) => r.strategy))];

  return (
    <div className="space-y-20">
      {/* ------------------------------------------------------------ Hero */}
      <section aria-labelledby="hero-title" className="relative">
        <div
          aria-hidden
          className="pointer-events-none absolute -top-24 left-1/2 h-72 w-[42rem] -translate-x-1/2 rounded-full bg-sky-500/10 blur-3xl"
        />
        <div className="relative max-w-3xl">
          <p className="text-xs font-semibold uppercase tracking-[0.16em] text-accent">
            Quantitative research, explained
          </p>
          <h1 id="hero-title" className="mt-3 text-4xl font-semibold tracking-tight text-white sm:text-5xl">
            Do simple trading rules really beat the market?
          </h1>
          <p className="mt-5 text-lg leading-relaxed text-ink-muted">
            This lab tests {strategies.length} well-known strategies on {data.universe.length} exchange-traded funds
            from {monthYear(meta.evaluation_start)} to {monthYear(meta.evaluation_end)}, charges realistic trading
            costs, and judges each one against the same pass/fail rules.{" "}
            <span className="text-white">
              {survivors.length === 0
                ? "None of them survived."
                : `${survivors.length} of ${strategies.length} survived.`}
            </span>
          </p>
          <div className="mt-7 flex flex-wrap gap-3">
            <a
              href="#verdicts"
              className="inline-flex items-center gap-2 rounded-lg bg-white px-4 py-2 text-sm font-semibold text-canvas transition hover:bg-sky-100"
            >
              See the verdicts <ArrowDown aria-hidden className="size-4" />
            </a>
            <Link
              href="/methodology"
              className="inline-flex items-center gap-2 rounded-lg border border-line-strong px-4 py-2 text-sm font-semibold text-white transition hover:bg-surface-raised"
            >
              <BookOpen aria-hidden className="size-4" /> How the tests work
            </Link>
          </div>
        </div>

        <dl className="relative mt-12 grid grid-cols-2 gap-3 sm:grid-cols-4">
          {[
            ["Strategies tested", String(strategies.length)],
            ["ETFs in the universe", String(data.universe.length)],
            ["Years of daily data", years.toFixed(1)],
            ["Cost per trade", `${meta.total_cost_bps} bps`],
          ].map(([label, value]) => (
            <div key={label} className="rounded-xl border border-line bg-surface/70 px-4 py-3">
              <dt className="text-xs text-ink-faint">{label}</dt>
              <dd className="tabular mt-1 text-2xl font-semibold text-white">{value}</dd>
            </div>
          ))}
        </dl>
      </section>

      {/* ---------------------------------------------------- How it works */}
      <section aria-labelledby="how-title">
        <SectionHeader id="how-title" eyebrow="How it works" title="Three steps, applied the same way to every strategy" />
        <div className="grid gap-4 md:grid-cols-3">
          {STEPS.map(({ Icon, title, body }) => (
            <Card key={title}>
              <Icon aria-hidden className="size-5 text-accent" />
              <h3 className="mt-3 font-semibold text-white">{title}</h3>
              <p className="mt-1.5 text-sm leading-relaxed text-ink-muted">{body}</p>
            </Card>
          ))}
        </div>
      </section>

      {/* -------------------------------------------------------- Verdicts */}
      <section aria-labelledby="verdicts" className="scroll-mt-24">
        <SectionHeader
          id="verdicts"
          eyebrow="The verdicts"
          title="Which strategies survived?"
          description="Open any strategy to see exactly which tests it passed or failed, and how it behaved in crises."
        />
        <div className="mb-5 flex flex-wrap gap-x-6 gap-y-2 text-sm text-ink-muted">
          {(["SURVIVED", "CONDITIONAL", "REJECTED"] as const).map((status) => (
            <p key={status} className="flex items-center gap-2">
              <VerdictBadge status={status} />
              <span className="tabular text-white">{counts[status] ?? 0}</span>
              <span className="hidden text-ink-faint lg:inline">&middot; {VERDICT_MEANING[status]}</span>
            </p>
          ))}
        </div>
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {strategies.map((s) => (
            <StrategyCard key={s.key} strategy={s} />
          ))}
        </div>
      </section>

      {/* ----------------------------------------------------- Performance */}
      <section aria-labelledby="growth-title">
        <SectionHeader
          id="growth-title"
          eyebrow="Performance"
          title={`What ${usd(meta.initial_capital)} would have become`}
          description={
            <>
              Every portfolio starts with the same money on {monthYear(meta.evaluation_start)}. Dashed lines are passive
              benchmarks. Switch to <em>Drawdowns</em> to see how far each fell from its previous high.
              {spy && <> Buying and holding the S&amp;P 500 returned {pct(spy.metrics.cagr)} a year, but fell {pct(spy.metrics.max_drawdown, 0)} at its worst.</>}
            </>
          }
        />
        <Card>
          <PerformanceChart
            dates={data.dates}
            series={chartSeries}
            initialCapital={meta.initial_capital}
          />
        </Card>
      </section>

      <section aria-labelledby="table-title">
        <SectionHeader
          id="table-title"
          title="Side-by-side, after costs"
          description="Strategies first, then the passive benchmarks they should be compared against."
        />
        <Card>
          <ComparisonTable strategies={strategies} benchmarks={benchmarks} />
        </Card>
      </section>

      {/* ------------------------------------------------------ Robustness */}
      <section aria-labelledby="stress-title" className="grid gap-6 lg:grid-cols-5 [&>*]:min-w-0">
        <div className="lg:col-span-3">
          <SectionHeader
            id="stress-title"
            eyebrow="Stress tests"
            title="What if trading costs more?"
            description={
              <>
                Each line re-runs a strategy with a different cost per trade. The dashed vertical line marks the{" "}
                {meta.total_cost_bps} bps used for the verdicts. Strategies that trade a lot fall fastest.
              </>
            }
          />
          <Card>
            <CostSensitivityChart
              baselineBps={meta.total_cost_bps}
              lines={strategies.map((s, i) => ({
                key: s.key,
                name: s.name,
                color: colorFor(s.key, i),
                points: s.cost_sensitivity,
              }))}
            />
          </Card>
        </div>
        <div className="lg:col-span-2">
          <SectionHeader
            title="Do the settings matter?"
            description="Sharpe ratio when the lookback window and rebalancing frequency change. The outlined cell is the setting used in the main test. A robust idea should not hinge on one lucky choice."
          />
          <Card className="space-y-6">
            {robustnessKeys.map((key) => (
              <RobustnessGrid
                key={key}
                title={strategies.find((s) => s.key === key)?.name ?? key}
                rows={robustnessBy(key)}
                passSharpe={rules.survive.min_sharpe}
                rejectSharpe={rules.reject.min_sharpe}
              />
            ))}
          </Card>
        </div>
      </section>

      {/* -------------------------------------------------------- Glossary */}
      <section aria-labelledby="glossary-title">
        <SectionHeader
          id="glossary-title"
          eyebrow="Reading the numbers"
          title="A short glossary"
          description="Every metric on this site is calculated after trading costs."
        />
        <Card>
          <Glossary riskFreeRate={meta.risk_free_rate} costBps={meta.total_cost_bps} />
        </Card>
        <div className="mt-6">
          <Callout title="This is research, not advice">
            Results are a simulation of the past on {data.universe.length} ETFs. They depend on the assumptions
            described in the <Link href="/methodology" className="underline underline-offset-2 hover:text-white">methodology</Link>{" "}
            and say nothing certain about the future.
          </Callout>
        </div>
      </section>
    </div>
  );
}
