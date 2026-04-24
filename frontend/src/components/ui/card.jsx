import { cn } from "../../lib/utils";

export function Card({ children, className, ...props }) {
  return (
    <section
      className={cn("rounded-2xl border border-slate-200/80 bg-white shadow-sm", className)}
      {...props}
    >
      {children}
    </section>
  );
}

export function CardHeader({ children, className, ...props }) {
  return (
    <div className={cn("flex items-start justify-between gap-4 p-6 pb-0", className)} {...props}>
      {children}
    </div>
  );
}

export function CardTitle({ children, className, ...props }) {
  return (
    <h2 className={cn("text-base font-semibold text-slate-950", className)} {...props}>
      {children}
    </h2>
  );
}

export function CardDescription({ children, className, ...props }) {
  return (
    <p className={cn("mt-1 text-sm text-slate-500", className)} {...props}>
      {children}
    </p>
  );
}

export function CardContent({ children, className, ...props }) {
  return (
    <div className={cn("p-6", className)} {...props}>
      {children}
    </div>
  );
}
