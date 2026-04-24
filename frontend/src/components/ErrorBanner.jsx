import { AlertTriangleIcon, RefreshIcon } from "./Icons";
import { Button } from "./ui/button";

export function ErrorBanner({ action, message, title = "Đã có lỗi xảy ra" }) {
  if (!message) {
    return null;
  }

  return (
    <div className="mb-6 flex flex-col gap-4 rounded-2xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-800 shadow-sm sm:flex-row sm:items-center sm:justify-between">
      <div className="flex gap-3">
        <span className="mt-0.5 flex h-8 w-8 shrink-0 items-center justify-center rounded-xl bg-white text-red-600 shadow-sm">
          <AlertTriangleIcon />
        </span>
        <div>
          <p className="font-semibold text-red-950">{title}</p>
          <p className="mt-1 leading-5 text-red-700">{message}</p>
        </div>
      </div>
      {action ? (
        <Button onClick={action.onClick} size="sm" variant="secondary">
          {action.icon ?? <RefreshIcon />}
          {action.label}
        </Button>
      ) : null}
    </div>
  );
}
