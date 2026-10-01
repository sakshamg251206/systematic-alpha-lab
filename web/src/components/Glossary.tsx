import { pct } from "@/lib/format";

const terms = (riskFreeRate: number, costBps: number): { term: string; plain: string }[] => [
  {
    term: "Return / yr (CAGR)",
    plain: "The steady yearly growth rate that would turn the starting money into the ending money.",
  },
  {
    term: "Sharpe ratio",
    plain:
      `Return above a ${pct(riskFreeRate, 0)} risk-free rate, divided by how bumpy the ride was. Around 0.5 is typical for stocks; higher means more reward per unit of risk.`,
  },
  {
    term: "Worst drop (max drawdown)",
    plain: "The biggest fall from a previous high before recovering. It is the pain an investor would have lived through.",
  },
  {
    term: "Trading / yr (turnover)",
    plain: "How much of the portfolio is bought and sold each year. 2× means trading twice the portfolio's value. Every trade costs money.",
  },
  {
    term: "Out-of-sample",
    plain:
      "Years after the rules were fixed. A rule that only worked in the period it was designed on is probably luck.",
  },
  {
    term: "bps (basis points)",
    plain: `One hundredth of a percent. A ${costBps} bps cost means paying $${(costBps / 10).toFixed(2)} for every $1,000 traded.`,
  },
];

export default function Glossary({ riskFreeRate, costBps }: { riskFreeRate: number; costBps: number }) {
  return (
    <dl className="grid gap-x-8 gap-y-5 sm:grid-cols-2 lg:grid-cols-3">
      {terms(riskFreeRate, costBps).map(({ term, plain }) => (
        <div key={term}>
          <dt className="text-sm font-semibold text-white">{term}</dt>
          <dd className="mt-1 text-sm leading-relaxed text-ink-muted">{plain}</dd>
        </div>
      ))}
    </dl>
  );
}
