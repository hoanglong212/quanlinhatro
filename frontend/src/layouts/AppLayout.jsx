import { useEffect, useState } from "react";
import { Outlet, useLocation } from "react-router-dom";

import { Sidebar } from "../components/dashboard/Sidebar";
import { Topbar } from "../components/dashboard/Topbar";
import { useAuth } from "../context/AuthContext";

export function AppLayout() {
  const location = useLocation();
  const { logout, user } = useAuth();
  const [isMobileNavOpen, setIsMobileNavOpen] = useState(false);

  useEffect(() => {
    setIsMobileNavOpen(false);
  }, [location.pathname]);

  return (
    <div className="relative min-h-screen overflow-hidden">
      <div className="pointer-events-none absolute inset-0">
        <div className="absolute left-[-7rem] top-[-6rem] h-72 w-72 rounded-full bg-cyan-200/45 blur-3xl" />
        <div className="absolute right-[-8rem] top-24 h-80 w-80 rounded-full bg-blue-200/35 blur-3xl" />
        <div className="absolute bottom-[-8rem] left-1/3 h-72 w-72 rounded-full bg-emerald-200/30 blur-3xl" />
      </div>

      <div
        className={`fixed inset-0 z-40 bg-slate-950/40 backdrop-blur-sm transition duration-300 lg:hidden ${
          isMobileNavOpen ? "opacity-100" : "pointer-events-none opacity-0"
        }`}
        onClick={() => setIsMobileNavOpen(false)}
      />
      <Sidebar isMobile isOpen={isMobileNavOpen} onClose={() => setIsMobileNavOpen(false)} />

      <div className="relative mx-auto flex min-h-screen max-w-[1600px] gap-4 px-3 py-3 sm:px-4 lg:px-5">
        <div className="hidden shrink-0 lg:block">
          <Sidebar />
        </div>

        <div className="min-w-0 flex-1 rounded-[32px] border border-white/55 bg-[rgba(255,255,255,0.46)] shadow-[0_26px_70px_-42px_rgba(15,23,42,0.45)] backdrop-blur-xl">
          <Topbar
            onLogout={logout}
            onOpenNavigation={() => setIsMobileNavOpen(true)}
            user={user}
          />
          <main className="mx-auto flex max-w-[1380px] flex-col gap-6 px-4 pb-8 pt-5 sm:px-6 sm:pb-10 lg:px-8 lg:pt-8">
            <Outlet />
          </main>
        </div>
      </div>
    </div>
  );
}
