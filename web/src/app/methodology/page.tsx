import type { Metadata } from "next";
import Link from "next/link";

import { Callout, Card, Pill, SectionHeader, TableScroll } from "@/components/ui";
import { VerdictBadge } from "@/components/VerdictBadge";
import { DATA_URL, REPO_URL } from "@/lib/constants";
import { getLabResults } from "@/lib/data";
import { longDate, monthYear, multiple, pct, ratio } from "@/lib/format";

export const metadata: Metadata = {
  title: "Methodology",
  description: "Data, strategy rules, simulation assumptions, validation tests and verdict criteria.",
};

const SECTIONS = [
  ["data", "Data"],
  ["strategies", "Strategies"],
  ["simulation", "Simulation"],
  ["validation", "Validation"],
  ["verdicts", "Verdict rules"],
  ["limitations", "Limitations"],
] as const;

export default function MethodologyPage() {
  const { meta, universe, strategies, verdict_rules: rules, data_warnings } = getLabResults();
  const s = rules.survive;
  const r = rules.reject;
  const lagDays = `${meta.execution_lag_days} trading day${meta.execution_lag_days === 1 ? "" : "s"}`;

  return (
    <div className="grid gap-10 lg:grid-cols-[12rem_1fr]">
      <aside className="hidden lg:block">
        <nav aria-label="On this page" className="sticky top-24 space-y-1 text-sm">
          <p className="mb-2 text-xs font-semibold uppercase tracking-wider text-ink-faint">On this page</p>
          {SECTIONS.map(([id, label]) => (
            <a key={id} href={`#${id}`} className="block rounded-md px-2 py-1 text-ink-muted hover:bg-surface hover:text-white">
              {label}
            </a>
          ))}
        </nav>
      </aside>

      <div className="min-w-0 space-y-16">
        <header className="max-w-3xl">
          <p className="text-xs font-semibold uppercase tracking-[0.16em] text-accent">Methodology</p>
          <h1 className="mt-3 text-3xl font-semibold tracking-tight text-white sm:text-4xl">How every strategy is tested</h1>
          <p className="mt-4 text-lg leading-relaxed text-ink-muted">
            The goal is a fair fight: the same data, the same costs, the same timing rules and the same pass/fail
            criteria for every strategy. Everything below is generated from the configuration in the{" "}
            <a href={REPO_URL} className="text-white underline underline-offset-2 hover:text-accent">
              source repository
            </a>
            .
          </p>
        </header>

        {/* ------------------------------------------------------------ Data */}
        <section aria-labelledby="data" className="scroll-mt-24">
          <SectionHeader
            id="data"
            eyebrow="1 · Data"
            title={`${universe.length} ETFs, ${monthYear(meta.data_start)} to ${monthYear(meta.data_end)}`}
            description={
              <>
                Daily closing prices from {meta.source}, adjusted for dividends and splits. Results are measured from{" "}
                {longDate(meta.evaluation_start)}; the year before is used only to warm up signals that look back 12
                months. Funds that launched later (for example HYG and BIL in 2007) join on their first trading day and
                are never back-filled. Every raw file is fingerprinted with a SHA-256 hash, which the pipeline checks
                before each run.
              </>
            }
          />
          <Card>
            <TableScroll label="ETF universe">
              <table className="w-full min-w-[640px] text-sm">
                <caption className="sr-only">The ETF universe</caption>
                <thead className="border-b border-line text-left text-xs text-ink-faint">
                  <tr>
                    <th scope="col" className="py-2.5 pr-3 font-medium">Ticker</th>
                    <th scope="col" className="px-3 py-2.5 font-medium">Fund</th>
                    <th scope="col" className="px-3 py-2.5 font-medium">Asset class</th>
                    <th scope="col" className="px-3 py-2.5 font-medium">Role</th>
                    <th scope="col" className="px-3 py-2.5 font-medium">First price used</th>
                    <th scope="col" className="py-2.5 pl-3 font-medium">SHA-256</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-line/70">
                  {universe.map((a) => (
                    <tr key={a.ticker}>
                      <th scope="row" className="py-2.5 pr-3 text-left font-mono font-medium text-white">{a.ticker}</th>
                      <td className="px-3 py-2.5 text-ink-muted">{a.name}</td>
                      <td className="px-3 py-2.5 text-ink-muted">
                        {a.asset_class}
                        <span className="block text-xs text-ink-faint">{a.sub_category}</span>
                      </td>
                      <td className="px-3 py-2.5">
                        <Pill>{a.role === "cash" ? "Cash" : "Tradable"}</Pill>
                      </td>
                      <td className="tabular px-3 py-2.5 text-ink-muted">{a.inception}</td>
                      <td className="py-2.5 pl-3 font-mono text-xs text-ink-faint" title={a.sha256 ?? undefined}>
                        {a.sha256 ? `${a.sha256.slice(0, 10)}…` : "—"}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </TableScroll>
          </Card>
        </section>

        {/* ------------------------------------------------------ Strategies */}
        <section aria-labelledby="strategies" className="scroll-mt-24">
          <SectionHeader
            id="strategies"
            eyebrow="2 · Strategies"
            title="Five rules, all long-only"
            description="No strategy borrows money or bets on prices falling. Signals choose only among the tradable ETFs; cash ETFs simply hold whatever a strategy leaves uninvested."
          />
          <div className="grid gap-4 md:grid-cols-2">
            {strategies.map((st) => (
              <Card key={st.key} as="article">
                <div className="flex items-start justify-between gap-3">
                  <h3 className="font-semibold text-white">
                    <Link href={`/signals/${st.slug}`} className="hover:text-accent">
                      {st.name}
                    </Link>
                  </h3>
                  <VerdictBadge status={st.verdict.status} />
                </div>
                <p className="mt-2 text-sm leading-relaxed text-ink">{st.rule}</p>
                <p className="mt-2 text-sm leading-relaxed text-ink-muted">{st.hypothesis}</p>
              </Card>
            ))}
          </div>
        </section>

        {/* ------------------------------------------------------ Simulation */}
        <section aria-labelledby="simulation" className="scroll-mt-24">
          <SectionHeader
            id="simulation"
            eyebrow="3 · Simulation"
            title="Replaying history without hindsight"
          />
          <div className="grid gap-4 md:grid-cols-2">
            <Card>
              <h3 className="font-semibold text-white">Timing</h3>
              <ol className="mt-3 space-y-3 text-sm text-ink-muted">
                <li>
                  <span className="font-medium text-white">Close of the last trading day of the month:</span> the signal is
                  computed using prices up to that close only.
                </li>
                <li>
                  <span className="font-medium text-white">{lagDays} later:</span> the trade happens at that day&rsquo;s
                  closing price.
                </li>
                <li>
                  <span className="font-medium text-white">From the next day on:</span> the new holdings earn (or lose)
                  money. A signal can never profit from the price move that created it.
                </li>
              </ol>
            </Card>
            <Card>
              <h3 className="font-semibold text-white">Costs, cash and drift</h3>
              <ul className="mt-3 space-y-3 text-sm text-ink-muted">
                <li>
                  <span className="font-medium text-white">{meta.total_cost_bps} bps per trade</span> ({meta.commission_bps}{" "}
                  commission + {meta.slippage_bps} slippage), charged on the value bought and sold.
                </li>
                <li>
                  <span className="font-medium text-white">Uninvested money</span> sits in{" "}
                  {meta.cash_preference.join(" (or ")}{meta.cash_preference.length > 1 ? ")" : ""}, a T-bill ETF, rather
                  than earning nothing.
                </li>
                <li>
                  <span className="font-medium text-white">Holdings drift</span> with prices between rebalances, as a real
                  portfolio would; trading back to target is what costs money.
                </li>
                <li>
                  <span className="font-medium text-white">Sharpe ratios</span> are measured against a{" "}
                  {pct(meta.risk_free_rate, 0)} annual risk-free rate.
                </li>
              </ul>
            </Card>
          </div>
        </section>

        {/* ------------------------------------------------------ Validation */}
        <section aria-labelledby="validation" className="scroll-mt-24">
          <SectionHeader id="validation" eyebrow="4 · Validation" title="Checks beyond the headline number" />
          <Card>
            <dl className="grid gap-6 text-sm sm:grid-cols-2">
              <div>
                <dt className="font-semibold text-white">Out-of-sample split</dt>
                <dd className="mt-1 leading-relaxed text-ink-muted">
                  Performance is reported separately before {meta.train_end.slice(0, 4)} and from{" "}
                  {longDate(meta.test_start)} on. Nothing is fitted, so this asks a simple question: did the idea keep
                  working after it became widely known?
                </dd>
              </div>
              <div>
                <dt className="font-semibold text-white">Crisis windows</dt>
                <dd className="mt-1 leading-relaxed text-ink-muted">
                  Return, worst fall and recovery time through six episodes from the 2008 financial crisis to the 2022
                  rate shock.
                </dd>
              </div>
              <div>
                <dt className="font-semibold text-white">Market regimes</dt>
                <dd className="mt-1 leading-relaxed text-ink-muted">
                  Results grouped by calm vs. volatile markets, rising vs. falling bond yields, and NBER recessions vs.
                  expansions. Descriptive only: regimes never drive trading.
                </dd>
              </div>
              <div>
                <dt className="font-semibold text-white">Cost and parameter sensitivity</dt>
                <dd className="mt-1 leading-relaxed text-ink-muted">
                  Each strategy is re-run from 0 to 50 bps per trade, and the momentum strategies across 6/12/18-month
                  lookbacks and monthly/quarterly/annual rebalancing.
                </dd>
              </div>
            </dl>
          </Card>
        </section>

        {/* -------------------------------------------------------- Verdicts */}
        <section aria-labelledby="verdicts" className="scroll-mt-24">
          <SectionHeader
            id="verdicts"
            eyebrow="5 · Verdict rules"
            title="Decided in advance, applied mechanically"
            description="Thresholds come from the configuration file and are identical for every strategy. A strategy is checked for hard failures first."
          />
          <div className="grid gap-4 md:grid-cols-3">
            <Card>
              <VerdictBadge status="REJECTED" />
              <p className="mt-3 text-sm text-ink-muted">Any one of:</p>
              <ul className="mt-2 space-y-1.5 text-sm text-ink">
                <li>Sharpe ratio below {ratio(r.min_sharpe)}</li>
                <li>Trading more than {multiple(r.max_turnover, 0)} per year</li>
                <li>Out-of-sample Sharpe below {ratio(r.min_oos_sharpe)}</li>
              </ul>
            </Card>
            <Card>
              <VerdictBadge status="SURVIVED" />
              <p className="mt-3 text-sm text-ink-muted">All five of:</p>
              <ul className="mt-2 space-y-1.5 text-sm text-ink">
                <li>Sharpe ratio of at least {ratio(s.min_sharpe)}</li>
                <li>Return above {pct(s.min_cagr, 0)} a year (cash hurdle)</li>
                <li>Worst drop smaller than {pct(s.max_drawdown, 0)}</li>
                <li>Trading less than {multiple(s.max_turnover, 0)} per year</li>
                <li>Out-of-sample Sharpe of at least {ratio(s.min_oos_sharpe)}</li>
              </ul>
            </Card>
            <Card>
              <VerdictBadge status="CONDITIONAL" />
              <p className="mt-3 text-sm leading-relaxed text-ink-muted">
                Everything in between: no hard failure, but at least one survival test missed. The strategy page lists
                exactly which.
              </p>
            </Card>
          </div>
        </section>

        {/* ----------------------------------------------------- Limitations */}
        <section aria-labelledby="limitations" className="scroll-mt-24">
          <SectionHeader id="limitations" eyebrow="6 · Limitations" title="What this study cannot tell you" />
          <Card>
            <ul className="list-disc space-y-2 pl-5 text-sm leading-relaxed text-ink-muted">
              <li>It is one historical path. Different periods, assets or costs could produce different verdicts.</li>
              <li>
                Costs are a flat estimate. Real bid-ask spreads widen in stressed markets, which would hurt
                high-turnover strategies most.
              </li>
              <li>
                Five strategies were tested on the same data. The more ideas are tried, the more likely the best one
                looks good by chance.
              </li>
              <li>Taxes are ignored. Fund expense ratios are already reflected in ETF prices.</li>
              <li>
                The universe is small ({universe.filter((a) => a.role === "risky").length} tradable ETFs), so
                cross-sectional strategies hold only a few funds at a time.
              </li>
            </ul>
          </Card>
          {data_warnings.length > 0 && (
            <div className="mt-4">
              <Callout tone="warning" title="Data warnings from the latest run">
                <ul className="list-disc pl-5">
                  {data_warnings.map((w) => (
                    <li key={w}>{w}</li>
                  ))}
                </ul>
              </Callout>
            </div>
          )}
          <p className="mt-6 text-sm text-ink-faint">
            Want the raw numbers?{" "}
            <a href={DATA_URL} download className="text-white underline underline-offset-2 hover:text-accent">
              Download the full results as JSON
            </a>
            .
          </p>
        </section>
      </div>
    </div>
  );
}
