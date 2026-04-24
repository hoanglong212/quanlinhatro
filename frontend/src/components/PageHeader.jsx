import { cn } from "../lib/utils";
import { Button } from "./ui/button";

export function PageHeader({ action, children, className, description, eyebrow, title }) {
  return (
    <div
      className={cn(
        "mb-8 flex flex-col gap-5 border-b border-slate-200/70 pb-6 sm:flex-row sm:items-end sm:justify-between",
        className,
      )}
    >
      <div>
        {eyebrow ? (
          <p className="inline-flex rounded-full bg-blue-50 px-2.5 py-1 text-xs font-semibold text-blue-700">
            {eyebrow}
          </p>
        ) : null}
        <h1 className="mt-2 text-3xl font-semibold tracking-tight text-slate-950 sm:text-4xl">{title}</h1>
        {description ? <p className="mt-2 max-w-2xl text-sm leading-6 text-slate-500">{description}</p> : null}
        {children}
      </div>
      {action ? (
        <Button onClick={action.onClick} variant={action.variant ?? "primary"}>
          {action.icon}
          {action.label}
        </Button>
      ) : null}
    </div>
  );
}
