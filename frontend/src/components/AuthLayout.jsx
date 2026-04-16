export function AuthLayout({ eyebrow, title, description, children, footer }) {
  return (
    <div className="page-shell">
      <div className="auth-frame">
        <section className="auth-panel">
          <span className="panel-chip">{eyebrow}</span>
          <div className="mt-10 max-w-md space-y-6">
            <p className="text-sm uppercase tracking-[0.25em] text-white/70">TroLy MVP</p>
            <h1 className="font-display text-4xl leading-tight text-white sm:text-5xl">
              One place to launch the first useful version.
            </h1>
            <p className="max-w-sm text-base leading-7 text-white/80">
              Simple auth, a protected frontend, and a FastAPI backend with MySQL behind it.
            </p>
          </div>
          <div className="mt-14 grid gap-4 text-sm text-white/80 sm:grid-cols-2">
            <div className="rounded-2xl border border-white/10 bg-white/5 p-4">
              <p className="text-xs uppercase tracking-[0.2em] text-white/60">Backend</p>
              <p className="mt-2 text-base text-white">FastAPI + SQLAlchemy + JWT</p>
            </div>
            <div className="rounded-2xl border border-white/10 bg-white/5 p-4">
              <p className="text-xs uppercase tracking-[0.2em] text-white/60">Frontend</p>
              <p className="mt-2 text-base text-white">React + Vite + Tailwind</p>
            </div>
          </div>
        </section>

        <section className="auth-card">
          <div>
            <p className="text-sm uppercase tracking-[0.25em] text-teal">{eyebrow}</p>
            <h2 className="mt-3 font-display text-3xl text-ink">{title}</h2>
            <p className="mt-3 max-w-md text-sm leading-6 text-slate-500">{description}</p>
          </div>
          {children}
          {footer}
        </section>
      </div>
    </div>
  );
}

