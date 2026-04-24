import { XIcon } from "./Icons";
import { Button } from "./ui/button";

export function ModalForm({
  children,
  error,
  isOpen,
  isSubmitting,
  onClose,
  onSubmit,
  submitLabel = "Lưu",
  title,
}) {
  if (!isOpen) {
    return null;
  }

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/35 px-4 py-6 backdrop-blur-sm">
      <form
        className="max-h-[92vh] w-full max-w-2xl overflow-y-auto rounded-2xl border border-slate-200 bg-white p-6 shadow-2xl shadow-slate-950/20"
        onSubmit={onSubmit}
      >
        <div className="flex items-start justify-between gap-4">
          <div>
            <h2 className="text-xl font-semibold tracking-tight text-slate-950">{title}</h2>
            <p className="mt-1 text-sm text-slate-500">Các trường có dấu * là bắt buộc.</p>
          </div>
          <button
            className="rounded-xl p-2 text-slate-400 transition hover:bg-slate-100 hover:text-slate-700"
            onClick={onClose}
            title="Đóng"
            type="button"
          >
            <span className="sr-only">Đóng</span>
            <XIcon className="h-5 w-5" />
          </button>
        </div>

        {error ? (
          <div className="mt-5 rounded-2xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">
            {error}
          </div>
        ) : null}

        <div className="mt-6 grid gap-4">{children}</div>

        <div className="mt-6 flex justify-end gap-3">
          <Button disabled={isSubmitting} onClick={onClose} type="button" variant="secondary">
            Hủy
          </Button>
          <Button disabled={isSubmitting} type="submit">
            {isSubmitting ? "Đang lưu..." : submitLabel}
          </Button>
        </div>
      </form>
    </div>
  );
}
