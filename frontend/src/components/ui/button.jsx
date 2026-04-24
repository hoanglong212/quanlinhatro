import { cn } from "../../lib/utils";

const variants = {
  primary: "bg-blue-600 text-white shadow-sm shadow-blue-600/20 hover:bg-blue-700 active:bg-blue-800",
  danger: "bg-red-600 text-white shadow-sm shadow-red-600/20 hover:bg-red-700 active:bg-red-800",
  dangerGhost: "text-red-600 hover:bg-red-50 hover:text-red-700 active:bg-red-100",
  outline:
    "border border-slate-200 bg-white text-slate-700 shadow-sm hover:border-blue-200 hover:bg-blue-50 hover:text-blue-700 active:bg-blue-100",
  secondary:
    "border border-slate-200 bg-white text-slate-700 shadow-sm hover:border-slate-300 hover:bg-slate-50 active:bg-slate-100",
  soft: "bg-blue-50 text-blue-700 hover:bg-blue-100 active:bg-blue-200",
  success:
    "bg-green-600 text-white shadow-sm shadow-green-600/20 hover:bg-green-700 active:bg-green-800",
  ghost: "text-slate-600 hover:bg-slate-100 hover:text-slate-950 active:bg-slate-200",
};

const sizes = {
  sm: "h-9 px-3 text-sm",
  md: "h-10 px-4 text-sm",
  icon: "h-10 w-10 p-0",
};

export function Button({
  children,
  className,
  size = "md",
  type = "button",
  variant = "primary",
  ...props
}) {
  return (
    <button
      className={cn(
        "inline-flex select-none items-center justify-center gap-2 whitespace-nowrap rounded-xl font-medium transition duration-200 ease-out hover:-translate-y-0.5 active:translate-y-0 active:scale-[0.98] focus:outline-none focus:ring-4 focus:ring-blue-600/15 disabled:pointer-events-none disabled:translate-y-0 disabled:opacity-50",
        variants[variant],
        sizes[size],
        className,
      )}
      type={type}
      {...props}
    >
      {children}
    </button>
  );
}
