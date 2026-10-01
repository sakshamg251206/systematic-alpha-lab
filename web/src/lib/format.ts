/** Display formatting. All inputs are decimals unless noted. */

const DASH = "—";
const MINUS = "−";

function isNum(x: number | null | undefined): x is number {
  return typeof x === "number" && Number.isFinite(x);
}

function withSign(text: string, value: number, signed: boolean): string {
  if (value < 0) return MINUS + text.replace("-", "");
  return signed && value > 0 ? `+${text}` : text;
}

/** 0.0523 -> "5.2%"; signed adds "+" to positives. Uses a true minus sign. */
export function pct(x: number | null | undefined, digits = 1, signed = false): string {
  if (!isNum(x)) return DASH;
  const rounded = Number((x * 100).toFixed(digits));
  return withSign(`${Math.abs(rounded).toFixed(digits)}%`, rounded, signed);
}

/** Sharpe-style ratio: 0.512 -> "0.51". */
export function ratio(x: number | null | undefined, digits = 2): string {
  if (!isNum(x)) return DASH;
  const rounded = Number(x.toFixed(digits));
  return withSign(Math.abs(rounded).toFixed(digits), rounded, false);
}

/** Turnover multiple: 3.27 -> "3.3x". */
export function multiple(x: number | null | undefined, digits = 1): string {
  return isNum(x) ? `${x.toFixed(digits)}×` : DASH;
}

/** 123456.7 -> "$123,457"; compact -> "$123k" / "$1.2M". */
export function usd(x: number | null | undefined, compact = false): string {
  if (!isNum(x)) return DASH;
  if (compact) {
    const abs = Math.abs(x);
    if (abs >= 1_000_000) return `$${(x / 1_000_000).toFixed(abs >= 10_000_000 ? 0 : 1)}M`;
    if (abs >= 1_000) return `$${Math.round(x / 1_000)}k`;
  }
  return `$${Math.round(x).toLocaleString("en-US")}`;
}

/** Growth multiple of the starting capital: 2.85 -> "2.9x". */
export function growth(totalReturn: number | null | undefined): string {
  return isNum(totalReturn) ? multiple(1 + totalReturn) : DASH;
}

const MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];

/** "2007-02-01" -> "Feb 2007" (no timezone conversion). */
export function monthYear(iso: string): string {
  const [y, m] = iso.split("-");
  const idx = Number(m) - 1;
  return idx >= 0 && idx < 12 && y ? `${MONTHS[idx]} ${y}` : iso;
}

/** "2007-02-01" -> "1 Feb 2007". */
export function longDate(iso: string): string {
  const [y, m, d] = iso.split("-");
  const idx = Number(m) - 1;
  return idx >= 0 && idx < 12 && d ? `${Number(d)} ${MONTHS[idx]} ${y}` : iso;
}

export function years(x: number): string {
  return `${x.toFixed(1)} years`;
}

export function bps(x: number): string {
  return `${Number.isInteger(x) ? x : x.toFixed(1)} bps`;
}

export function thresholdLabel(comparator: string, value: number, unit: "ratio" | "percent" | "multiple"): string {
  const sym: Record<string, string> = { ">=": "≥", ">": ">", "<": "<", "<=": "≤" };
  const v = unit === "percent" ? pct(value, 0) : unit === "multiple" ? multiple(value, 0) : ratio(value);
  return `${sym[comparator] ?? comparator} ${v}`;
}

export function checkValue(value: number, unit: "ratio" | "percent" | "multiple"): string {
  return unit === "percent" ? pct(value) : unit === "multiple" ? multiple(value) : ratio(value);
}
