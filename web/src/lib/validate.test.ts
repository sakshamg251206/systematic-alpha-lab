import fs from "node:fs";
import path from "node:path";

import { describe, expect, it } from "vitest";

import { SUPPORTED_SCHEMA_VERSION } from "./types";
import { LabDataError, validateLabResults } from "./validate";

const DATA_FILE = path.join(process.cwd(), "public", "research-data", "lab-results.json");
const load = () => JSON.parse(fs.readFileSync(DATA_FILE, "utf8"));

describe("validateLabResults", () => {
  it("accepts the committed research data", () => {
    const data = validateLabResults(load());
    expect(data.schema_version).toBe(SUPPORTED_SCHEMA_VERSION);
    expect(data.strategies.length).toBeGreaterThan(0);
    for (const s of data.strategies) {
      expect(s.verdict.checks).toHaveLength(5);
      expect(s.series.nav).toHaveLength(data.dates.length);
    }
  });

  it("rejects an unexpected schema version with a helpful message", () => {
    const data = { ...load(), schema_version: 999 };
    expect(() => validateLabResults(data)).toThrow(LabDataError);
    expect(() => validateLabResults(data)).toThrow(/alpha-lab run/);
  });

  it("rejects missing sections", () => {
    const data = load();
    delete data.strategies;
    expect(() => validateLabResults(data)).toThrow(/strategies/);
  });

  it("rejects series that do not line up with the dates", () => {
    const data = load();
    data.strategies[0].series.nav.pop();
    expect(() => validateLabResults(data)).toThrow(/do not match/);
  });

  it("rejects non-objects", () => {
    expect(() => validateLabResults(null)).toThrow(LabDataError);
    expect(() => validateLabResults([])).toThrow(LabDataError);
  });
});
