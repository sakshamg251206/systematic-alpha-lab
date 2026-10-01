import { CircleAlert, CircleCheck, CircleX } from "lucide-react";

import { cn } from "@/lib/cn";
import type { VerdictStatus } from "@/lib/types";

const CONFIG = {
  SURVIVED: {
    label: "Survived",
    Icon: CircleCheck,
    className: "border-survived/30 bg-survived/10 text-survived",
  },
  CONDITIONAL: {
    label: "Conditional",
    Icon: CircleAlert,
    className: "border-conditional/30 bg-conditional/10 text-conditional",
  },
  REJECTED: {
    label: "Rejected",
    Icon: CircleX,
    className: "border-rejected/30 bg-rejected/10 text-rejected",
  },
} as const;

export const VERDICT_MEANING: Record<VerdictStatus, string> = {
  SURVIVED: "Passed every test after costs, including the out-of-sample period.",
  CONDITIONAL: "Not rejected, but fails at least one survival test.",
  REJECTED: "Failed a hard limit: too little return for its risk, too much trading, or collapsed out-of-sample.",
};

export function VerdictBadge({ status, size = "sm" }: { status: VerdictStatus; size?: "sm" | "lg" }) {
  const { label, Icon, className } = CONFIG[status];
  return (
    <span
      className={cn(
        "inline-flex shrink-0 items-center gap-1.5 rounded-full border font-semibold",
        size === "lg" ? "px-3.5 py-1.5 text-sm" : "px-2.5 py-0.5 text-xs",
        className,
      )}
    >
      <Icon aria-hidden className={size === "lg" ? "size-4" : "size-3.5"} />
      {label}
    </span>
  );
}
