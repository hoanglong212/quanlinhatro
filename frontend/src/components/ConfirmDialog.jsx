import { AlertTriangleIcon } from "./Icons";
import { Button } from "./ui/button";

export function ConfirmDialog({
  confirmLabel = "Xóa",
  description,
  isOpen,
  isSubmitting,
  onClose,
  onConfirm,
  title,
}) {
  if (!isOpen) {
    return null;
  }

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/35 px-4 backdrop-blur-sm">
      <div className="w-full max-w-md rounded-2xl border border-slate-200 bg-white p-6 shadow-2xl shadow-slate-950/20">
        <div className="flex items-start gap-3">
          <span className="flex h-10 w-10 shrink-0 items-center justify-center rounded-2xl bg-red-50 text-red-600">
            <AlertTriangleIcon />
          </span>
          <div>
            <h2 className="text-lg font-semibold text-slate-950">{title}</h2>
            <p className="mt-2 text-sm leading-6 text-slate-500">{description}</p>
          </div>
        </div>
        <div className="mt-6 flex justify-end gap-3">
          <Button disabled={isSubmitting} onClick={onClose} variant="secondary">
            Hủy
          </Button>
          <Button disabled={isSubmitting} onClick={onConfirm} variant="danger">
            {isSubmitting ? "Đang xử lý..." : confirmLabel}
          </Button>
        </div>
      </div>
    </div>
  );
}
