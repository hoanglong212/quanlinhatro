import { Outlet } from "react-router-dom";

import { Sidebar } from "../components/dashboard/Sidebar";
import { Topbar } from "../components/dashboard/Topbar";
import { useAuth } from "../context/AuthContext";

export function AppLayout() {
  const { logout, user } = useAuth();

  return (
    <div className="flex min-h-screen bg-gray-50 text-slate-950 [background-image:linear-gradient(to_right,rgba(148,163,184,0.12)_1px,transparent_1px),linear-gradient(to_bottom,rgba(148,163,184,0.12)_1px,transparent_1px)] [background-size:56px_56px]">
      <Sidebar />
      <div className="min-w-0 flex-1">
        <Topbar onLogout={logout} user={user} />
        <main className="animate-page-in mx-auto max-w-[1200px] px-4 py-8 sm:px-6 lg:px-8">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
