"use client";

import type { ReactNode } from "react";

export interface TooltipRow {
  key: string;
  name: string;
  color: string;
  value: number;
  dashed?: boolean;
}

/** Shared tooltip body: title plus rows sorted by value, best first. */
export function TooltipCard({
  title,
  rows,
  format,
}: {
  title: ReactNode;
  rows: TooltipRow[];
  format: (value: number) => string;
}) {
  const sorted = [...rows].sort((a, b) => b.value - a.value);
  return (
    <div className="min-w-48 rounded-xl border border-line-strong bg-surface-raised/95 px-3 py-2.5 text-xs shadow-xl backdrop-blur">
      <p className="mb-1.5 font-semibold text-white">{title}</p>
      <ul className="space-y-1">
        {sorted.map((row) => (
          <li key={row.key} className="flex items-center justify-between gap-4">
            <span className="flex items-center gap-2 text-ink-muted">
              <span
                aria-hidden
                className="inline-block h-0.5 w-3 rounded"
                style={{
                  background: row.dashed ? "transparent" : row.color,
                  borderTop: row.dashed ? `2px dashed ${row.color}` : undefined,
                }}
              />
              {row.name}
            </span>
            <span className="tabular font-medium text-white">{format(row.value)}</span>
          </li>
        ))}
      </ul>
    </div>
  );
}
