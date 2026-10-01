import { describe, expect, it } from "vitest";

import { bps, checkValue, growth, longDate, monthYear, multiple, pct, ratio, thresholdLabel, usd } from "./format";

const MINUS = "−";

describe("pct", () => {
  it("formats decimals as percentages", () => {
    expect(pct(0.0523)).toBe("5.2%");
    expect(pct(0.0523, 2)).toBe("5.23%");
  });

  it("uses a true minus sign and optional plus sign", () => {
    expect(pct(-0.287)).toBe(`${MINUS}28.7%`);
    expect(pct(0.1, 0, true)).toBe("+10%");
    expect(pct(0, 1, true)).toBe("0.0%");
  });

  it("does not print negative zero after rounding", () => {
    expect(pct(-0.00001)).toBe("0.0%");
  });

  it("renders a dash for missing values", () => {
    expect(pct(null)).toBe("—");
    expect(pct(Number.NaN)).toBe("—");
  });
});

describe("ratio and multiple", () => {
  it("formats ratios", () => {
    expect(ratio(0.5123)).toBe("0.51");
    expect(ratio(-0.1)).toBe(`${MINUS}0.10`);
  });

  it("formats turnover multiples", () => {
    expect(multiple(3.27)).toBe("3.3×");
    expect(growth(1.85)).toBe("2.9×");
  });
});

describe("usd", () => {
  it("formats full and compact amounts", () => {
    expect(usd(123456.7)).toBe("$123,457");
    expect(usd(100000, true)).toBe("$100k");
    expect(usd(1_250_000, true)).toBe("$1.3M");
    expect(usd(25_000_000, true)).toBe("$25M");
  });
});

describe("dates", () => {
  it("formats ISO dates without timezone shifts", () => {
    expect(monthYear("2007-02-01")).toBe("Feb 2007");
    expect(longDate("2026-08-21")).toBe("21 Aug 2026");
  });

  it("returns unparseable input unchanged", () => {
    expect(monthYear("soon")).toBe("soon");
  });
});

describe("verdict helpers", () => {
  it("formats thresholds by unit", () => {
    expect(thresholdLabel(">=", 0.5, "ratio")).toBe("≥ 0.50");
    expect(thresholdLabel("<", 0.25, "percent")).toBe("< 25%");
    expect(thresholdLabel("<", 8, "multiple")).toBe("< 8×");
    expect(checkValue(0.221, "percent")).toBe("22.1%");
    expect(bps(15)).toBe("15 bps");
  });
});
