export function AuthLayout({ eyebrow, title, description, children, footer }) {
  return (
    <div className="flex min-h-screen items-center justify-center bg-gray-50 px-4 py-10 [background-image:linear-gradient(to_right,rgba(148,163,184,0.14)_1px,transparent_1px),linear-gradient(to_bottom,rgba(148,163,184,0.14)_1px,transparent_1px)] [background-size:48px_48px]">
      <div className="w-full max-w-md rounded-2xl border border-slate-200 bg-white/95 p-8 shadow-xl shadow-slate-200/70 backdrop-blur">
        <div className="mb-8 flex items-center gap-3">
          <div className="flex h-11 w-11 items-center justify-center rounded-2xl bg-blue-600 text-sm font-bold text-white shadow-sm shadow-blue-600/30">
            TL
          </div>
          <div>
            <p className="text-sm font-semibold text-slate-950">TroLy</p>
            <p className="text-xs text-slate-500">Quản lý nhà trọ</p>
          </div>
        </div>
        <div>
          <p className="text-sm font-medium text-blue-600">{eyebrow}</p>
          <h1 className="mt-2 text-3xl font-semibold tracking-tight text-slate-950">{title}</h1>
          <p className="mt-3 text-sm leading-6 text-slate-500">{description}</p>
        </div>
        <div className="mt-7">{children}</div>
        <div className="mt-6">{footer}</div>
      </div>
    </div>
  );
}
