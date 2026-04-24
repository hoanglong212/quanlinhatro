export function LoadingSkeleton({ rows = 5 }) {
  return (
    <div className="grid gap-3">
      {Array.from({ length: rows }).map((_, index) => (
        <div className="h-14 animate-pulse rounded-2xl bg-slate-100" key={index} />
      ))}
    </div>
  );
}
