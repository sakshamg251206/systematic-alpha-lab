import { SUPPORTED_SCHEMA_VERSION, type LabResults } from "./types";

export class LabDataError extends Error {
  constructor(message: string) {
    super(
      `${message}\n\nRegenerate the website data with:\n  cd research && alpha-lab run\n` +
        "(see README.md > Running the research pipeline).",
    );
    this.name = "LabDataError";
  }
}

function isObject(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null && !Array.isArray(value);
}

/**
 * Structural check of the research JSON. The pipeline is the source of truth
 * for exact values; this guards against stale or truncated files so the build
 * fails loudly instead of rendering a broken page.
 */
export function validateLabResults(raw: unknown): LabResults {
  if (!isObject(raw)) throw new LabDataError("lab-results.json is not a JSON object.");

  if (raw.schema_version !== SUPPORTED_SCHEMA_VERSION) {
    throw new LabDataError(
      `lab-results.json has schema_version ${String(raw.schema_version)}, ` +
        `but the site expects ${SUPPORTED_SCHEMA_VERSION}.`,
    );
  }

  for (const key of ["meta", "verdict_rules"]) {
    if (!isObject(raw[key])) throw new LabDataError(`lab-results.json is missing "${key}".`);
  }
  for (const key of ["universe", "strategies", "benchmarks", "robustness", "dates"]) {
    if (!Array.isArray(raw[key])) throw new LabDataError(`lab-results.json is missing the "${key}" array.`);
  }

  const data = raw as unknown as LabResults;
  if (data.strategies.length === 0) throw new LabDataError("lab-results.json contains no strategies.");

  const points = data.dates.length;
  for (const item of [...data.strategies, ...data.benchmarks]) {
    if (!isObject(item.series) || item.series.nav.length !== points || item.series.drawdown.length !== points) {
      throw new LabDataError(`Series for "${item.key}" do not match the ${points} chart dates.`);
    }
  }

  const slugs = new Set(data.strategies.map((s) => s.slug));
  if (slugs.size !== data.strategies.length) throw new LabDataError("Strategy slugs are not unique.");

  return data;
}
