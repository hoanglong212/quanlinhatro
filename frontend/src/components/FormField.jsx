import { cn } from "../lib/utils";

export function FormField({
  as = "input",
  children,
  className,
  label,
  name,
  options = [],
  required,
  ...props
}) {
  const controlClassName = cn(
    "h-11 w-full rounded-xl border border-slate-200 bg-white px-3 text-sm text-slate-900 outline-none transition placeholder:text-slate-400 focus:border-blue-500 focus:ring-4 focus:ring-blue-600/10 disabled:bg-slate-50 disabled:text-slate-400",
    as === "textarea" && "min-h-24 resize-none py-3",
    className,
  );

  return (
    <label className="grid gap-2">
      <span className="text-sm font-medium text-slate-700">
        {label}
        {required ? <span className="text-red-500"> *</span> : null}
      </span>
      {as === "select" ? (
        <select className={controlClassName} name={name} required={required} {...props}>
          {children}
          {options.map((option) => (
            <option key={option.value} value={option.value}>
              {option.label}
            </option>
          ))}
        </select>
      ) : as === "textarea" ? (
        <textarea className={controlClassName} name={name} required={required} {...props} />
      ) : (
        <input className={controlClassName} name={name} required={required} {...props} />
      )}
    </label>
  );
}
