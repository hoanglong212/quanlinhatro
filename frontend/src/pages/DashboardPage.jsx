import { useAuth } from "../context/AuthContext";

const checklist = [
  "JWT login and register endpoints are connected to the UI.",
  "Protected route redirects unauthenticated users back to /login.",
  "MySQL-backed SQLAlchemy user model is ready for the next features.",
];

export default function DashboardPage() {
  const { user, logout } = useAuth();

  return (
    <div className="page-shell">
      <div className="w-full max-w-6xl rounded-[2rem] bg-white/85 p-6 shadow-glow backdrop-blur sm:p-8">
        <div className="flex flex-col gap-6 border-b border-slate-200 pb-8 lg:flex-row lg:items-end lg:justify-between">
          <div>
            <p className="text-sm uppercase tracking-[0.22em] text-teal">Dashboard</p>
            <h1 className="mt-3 font-display text-4xl text-ink">TroLy MVP is live.</h1>
            <p className="mt-3 max-w-2xl text-sm leading-7 text-slate-500">
              This page is protected by the FastAPI JWT flow. Use it as the landing area for your
              first product features.
            </p>
          </div>

          <button className="secondary-button" onClick={logout} type="button">
            Log out
          </button>
        </div>

        <div className="mt-8 grid gap-6 lg:grid-cols-[1.1fr_0.9fr]">
          <section className="rounded-[1.5rem] bg-mist p-6">
            <p className="text-sm uppercase tracking-[0.2em] text-slate-500">Authenticated user</p>
            <dl className="mt-5 grid gap-4">
              <div>
                <dt className="text-xs uppercase tracking-[0.18em] text-slate-400">Full name</dt>
                <dd className="mt-1 text-lg font-medium text-ink">{user?.full_name}</dd>
              </div>
              <div>
                <dt className="text-xs uppercase tracking-[0.18em] text-slate-400">Email</dt>
                <dd className="mt-1 text-lg font-medium text-ink">{user?.email}</dd>
              </div>
              <div>
                <dt className="text-xs uppercase tracking-[0.18em] text-slate-400">Account status</dt>
                <dd className="mt-1 text-lg font-medium text-teal">
                  {user?.is_active ? "Active" : "Inactive"}
                </dd>
              </div>
            </dl>
          </section>

          <section className="rounded-[1.5rem] bg-ink p-6 text-white">
            <p className="text-sm uppercase tracking-[0.2em] text-white/60">Next steps</p>
            <div className="mt-5 space-y-4">
              {checklist.map((item) => (
                <div
                  key={item}
                  className="rounded-2xl border border-white/10 bg-white/5 px-4 py-3 text-sm leading-6 text-white/85"
                >
                  {item}
                </div>
              ))}
            </div>
          </section>
        </div>
      </div>
    </div>
  );
}
