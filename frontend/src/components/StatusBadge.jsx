import { formatStatus } from "../lib/formatters";
import { cn } from "../lib/utils";

const statusStyles = {
  active: "border-blue-200 bg-blue-50 text-blue-700",
  cancelled: "border-slate-200 bg-slate-50 text-slate-600",
  ended: "border-slate-200 bg-slate-50 text-slate-600",
  paid: "border-green-200 bg-green-50 text-green-700",
  pending_confirmation: "border-yellow-200 bg-yellow-50 text-yellow-800",
  unpaid: "border-red-200 bg-red-50 text-red-700",
};

const dotStyles = {
  active: "bg-blue-500",
  cancelled: "bg-slate-400",
  ended: "bg-slate-400",
  paid: "bg-green-500",
  pending_confirmation: "bg-yellow-400",
  unpaid: "bg-red-500",
};

export function StatusBadge({ status }) {
  return (
    <span
      className={cn(
        "inline-flex items-center gap-1.5 rounded-full border px-2.5 py-1 text-xs font-semibold",
        statusStyles[status] ?? "border-slate-200 bg-slate-50 text-slate-600",
      )}
    >
      <span className={cn("h-1.5 w-1.5 rounded-full", dotStyles[status] ?? "bg-slate-400")} />
      {formatStatus(status)}
    </span>
  );
}
