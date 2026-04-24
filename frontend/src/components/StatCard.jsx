import { cn } from "../lib/utils";
import { Card } from "./ui/card";

const tones = {
  blue: "bg-blue-50 text-blue-700",
  green: "bg-green-50 text-green-700",
  red: "bg-red-50 text-red-700",
  slate: "bg-slate-100 text-slate-700",
  yellow: "bg-yellow-50 text-yellow-800",
};

export function StatCard({ helper, icon, label, tone = "blue", value }) {
  return (
    <Card className="p-4 transition duration-200 ease-out hover:-translate-y-0.5 hover:shadow-lg hover:shadow-slate-200/70">
      <div className="flex items-start justify-between gap-4">
        <div className="min-w-0">
          <p className="text-sm font-medium text-slate-500">{label}</p>
          <p className="mt-2 truncate text-2xl font-semibold tracking-tight text-slate-950">{value}</p>
          {helper ? <p className="mt-1 text-xs leading-5 text-slate-500">{helper}</p> : null}
        </div>
        {icon ? (
          <span className={cn("flex h-10 w-10 shrink-0 items-center justify-center rounded-2xl", tones[tone])}>
            {icon}
          </span>
        ) : null}
      </div>
    </Card>
  );
}
