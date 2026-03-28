import { clsx } from "clsx";
import type { Severity, AlertStatus } from "../../types";

interface StatusBadgeProps {
  value: Severity | AlertStatus | string;
  type?: "severity" | "status";
}

const severityStyles: Record<string, string> = {
  low: "bg-blue-500/20 text-blue-400",
  medium: "bg-yellow-500/20 text-yellow-400",
  high: "bg-orange-500/20 text-orange-400",
  critical: "bg-red-500/20 text-red-400",
};

const statusStyles: Record<string, string> = {
  open: "bg-red-500/20 text-red-400",
  acknowledged: "bg-yellow-500/20 text-yellow-400",
  dismissed: "bg-gray-500/20 text-gray-400",
  escalated: "bg-purple-500/20 text-purple-400",
  resolved: "bg-green-500/20 text-green-400",
};

export default function StatusBadge({ value, type = "severity" }: StatusBadgeProps) {
  const styles = type === "status" ? statusStyles : severityStyles;
  return (
    <span
      className={clsx(
        "px-2 py-0.5 rounded-full text-xs font-medium uppercase tracking-wide",
        styles[value] ?? "bg-gray-500/20 text-gray-400"
      )}
    >
      {value}
    </span>
  );
}
