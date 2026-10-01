/**
 * Shape of `public/research-data/lab-results.json`.
 *
 * Produced by `research/src/systematic_alpha_lab/reporting/site_data.py`.
 * All rates are decimals (0.05 = 5%); drawdowns are negative.
 */

export const SUPPORTED_SCHEMA_VERSION = 2;

export type VerdictStatus = "SURVIVED" | "CONDITIONAL" | "REJECTED";

export interface Metrics {
  start: string;
  end: string;
  years: number;
  total_return: number;
  cagr: number;
  volatility: number;
  sharpe: number;
  sortino: number;
  max_drawdown: number;
  calmar: number;
  turnover: number;
  cost_drag: number;
}

export interface VerdictCheck {
  id: "sharpe" | "cagr" | "drawdown" | "turnover" | "oos_sharpe";
  label: string;
  value: number;
  threshold: number;
  comparator: ">=" | ">" | "<" | "<=";
  passed: boolean;
  unit: "ratio" | "percent" | "multiple";
}

export interface RegimeRow {
  key: string;
  label: string;
  description: string;
  days: number;
  share_of_days: number;
  annualized_return: number;
  volatility: number;
  sharpe: number;
}

export interface CrisisRow {
  name: string;
  start: string;
  end: string;
  total_return: number;
  max_drawdown: number;
  recovery_days: number | null;
}

export interface CostScenario {
  cost_bps: number;
  cagr: number;
  sharpe: number;
  final_value: number;
}

export interface Series {
  nav: number[];
  drawdown: number[];
}

export interface Strategy {
  key: string;
  slug: string;
  name: string;
  family: string;
  summary: string;
  rule: string;
  hypothesis: string;
  params: Record<string, unknown>;
  verdict: { status: VerdictStatus; reasons: string[]; checks: VerdictCheck[] };
  metrics: Metrics;
  split: { in_sample: Metrics; out_of_sample: Metrics; sharpe_retained: number | null };
  annual_returns: Record<string, number>;
  regimes: RegimeRow[];
  crises: CrisisRow[];
  cost_sensitivity: CostScenario[];
  allocation: { as_of: string; weights: { ticker: string; weight: number }[] };
  series: Series;
}

export interface Benchmark {
  key: string;
  name: string;
  description: string;
  metrics: Metrics;
  annual_returns: Record<string, number>;
  series: Series;
}

export interface UniverseAsset {
  ticker: string;
  name: string;
  asset_class: string;
  sub_category: string;
  role: "risky" | "cash";
  inception: string;
  sha256: string | null;
}

export interface RobustnessRow {
  strategy: string;
  lookback_days: number;
  rebalance: "monthly" | "quarterly" | "annual";
  sharpe: number;
  cagr: number;
  max_drawdown: number;
  turnover: number;
  is_baseline: boolean;
}

export interface LabMeta {
  universe_name: string;
  source: string;
  data_start: string;
  data_end: string;
  evaluation_start: string;
  evaluation_end: string;
  trading_days: number;
  initial_capital: number;
  rebalance_frequency: string;
  execution_lag_days: number;
  commission_bps: number;
  slippage_bps: number;
  total_cost_bps: number;
  risk_free_rate: number;
  cash_fallback: boolean;
  cash_preference: string[];
  train_end: string;
  test_start: string;
  data_retrieved_at: string | null;
}

export interface VerdictRules {
  survive: {
    min_sharpe: number;
    min_cagr: number;
    max_drawdown: number;
    max_turnover: number;
    min_oos_sharpe: number;
  };
  reject: { min_sharpe: number; max_turnover: number; min_oos_sharpe: number };
}

export interface LabResults {
  schema_version: number;
  meta: LabMeta;
  verdict_rules: VerdictRules;
  universe: UniverseAsset[];
  strategies: Strategy[];
  benchmarks: Benchmark[];
  robustness: RobustnessRow[];
  dates: string[];
  data_warnings: string[];
}

/** A strategy or benchmark, normalised for charts and tables. */
export interface Portfolio {
  key: string;
  name: string;
  kind: "strategy" | "benchmark";
  metrics: Metrics;
  series: Series;
  annual_returns: Record<string, number>;
}
