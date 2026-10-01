import fs from "node:fs";
import path from "node:path";

import type { LabResults, Portfolio, Strategy } from "./types";
import { LabDataError, validateLabResults } from "./validate";

const DATA_FILE = path.join(process.cwd(), "public", "research-data", "lab-results.json");

let cache: LabResults | null = null;

/** Load the research results at build time (server components only). */
export function getLabResults(): LabResults {
  if (cache) return cache;
  let text: string;
  try {
    text = fs.readFileSync(DATA_FILE, "utf8");
  } catch {
    throw new LabDataError(`Could not read ${path.relative(process.cwd(), DATA_FILE)}.`);
  }
  let parsed: unknown;
  try {
    parsed = JSON.parse(text);
  } catch {
    throw new LabDataError("lab-results.json is not valid JSON.");
  }
  cache = validateLabResults(parsed);
  return cache;
}

export function getStrategy(slug: string): Strategy | undefined {
  return getLabResults().strategies.find((s) => s.slug === slug);
}

export function getPortfolios(data: LabResults = getLabResults()): Portfolio[] {
  return [
    ...data.strategies.map((s) => ({
      key: s.key,
      name: s.name,
      kind: "strategy" as const,
      metrics: s.metrics,
      series: s.series,
      annual_returns: s.annual_returns,
    })),
    ...data.benchmarks.map((b) => ({
      key: b.key,
      name: b.name,
      kind: "benchmark" as const,
      metrics: b.metrics,
      series: b.series,
      annual_returns: b.annual_returns,
    })),
  ];
}
