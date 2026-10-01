import type { ReactNode } from "react";

import { cn } from "@/lib/cn";

export function Card({
  children,
  className,
  as: Tag = "div",
}: {
  children: ReactNode;
  className?: string;
  as?: "div" | "section" | "article";
}) {
  return <Tag className={cn("rounded-2xl border border-line bg-surface/80 p-5 sm:p-6", className)}>{children}</Tag>;
}

export function SectionHeader({
  id,
  eyebrow,
  title,
  description,
  action,
}: {
  id?: string;
  eyebrow?: string;
  title: string;
  description?: ReactNode;
  action?: ReactNode;
}) {
  return (
    <div className="mb-5 flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
      <div className="max-w-3xl">
        {eyebrow && (
          <p className="mb-1.5 text-xs font-semibold uppercase tracking-[0.14em] text-accent">{eyebrow}</p>
        )}
        <h2 id={id} className="text-xl font-semibold tracking-tight text-white sm:text-2xl">
          {title}
        </h2>
        {description && <p className="mt-2 text-sm leading-relaxed text-ink-muted">{description}</p>}
      </div>
      {action && <div className="shrink-0">{action}</div>}
    </div>
  );
}

export function Stat({
  label,
  value,
  hint,
  tone = "default",
}: {
  label: string;
  value: ReactNode;
  hint?: ReactNode;
  tone?: "default" | "positive" | "negative";
}) {
  const toneClass = tone === "positive" ? "text-survived" : tone === "negative" ? "text-rejected" : "text-white";
  return (
    <div className="rounded-xl border border-line bg-surface-raised/60 px-4 py-3">
      <dt className="text-xs font-medium text-ink-faint">{label}</dt>
      <dd className={cn("tabular mt-1 text-xl font-semibold tracking-tight sm:text-2xl", toneClass)}>{value}</dd>
      {hint && <dd className="mt-0.5 text-xs text-ink-faint">{hint}</dd>}
    </div>
  );
}

export function Callout({
  children,
  tone = "info",
  title,
}: {
  children: ReactNode;
  tone?: "info" | "warning";
  title?: string;
}) {
  const styles =
    tone === "warning"
      ? "border-conditional/30 bg-conditional/5 text-amber-100"
      : "border-accent/25 bg-accent/5 text-sky-100";
  return (
    <div className={cn("rounded-xl border px-4 py-3 text-sm leading-relaxed", styles)}>
      {title && <p className="mb-1 font-semibold text-white">{title}</p>}
      {children}
    </div>
  );
}

export function Pill({ children }: { children: ReactNode }) {
  return (
    <span className="inline-flex items-center rounded-full border border-line-strong/70 bg-surface-raised px-2.5 py-0.5 text-xs font-medium text-ink-muted">
      {children}
    </span>
  );
}

/** Wraps wide tables so they scroll horizontally on small screens. */
export function TableScroll({ children, label }: { children: ReactNode; label: string }) {
  return (
    <div
      className="-mx-5 overflow-x-auto px-5 sm:mx-0 sm:px-0"
      role="region"
      aria-label={label}
      tabIndex={0}
    >
      {children}
    </div>
  );
}

export function Empty({ children }: { children: ReactNode }) {
  return (
    <p className="rounded-xl border border-dashed border-line-strong px-4 py-6 text-center text-sm text-ink-faint">
      {children}
    </p>
  );
}
