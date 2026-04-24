import { useMemo } from "react";
import { useLocation } from "react-router-dom";

import { getInitials } from "../../lib/formatters";
import { CalendarIcon, LogOutIcon, MenuIcon } from "../Icons";
import { Button } from "../ui/button";
import { getActiveDashboardItem } from "./navigation";

const dayFormatter = new Intl.DateTimeFormat("vi-VN", {
  day: "numeric",
  month: "long",
  weekday: "long",
  year: "numeric",
});

export function Topbar({ onLogout, onOpenNavigation, user }) {
  const location = useLocation();
  const activeItem = useMemo(
    () => getActiveDashboardItem(location.pathname),
    [location.pathname],
  );

  return (
    <header className="sticky top-0 z-30 border-b border-white/55 bg-[rgba(245,247,251,0.8)] backdrop-blur-2xl">
      <div className="mx-auto flex max-w-[1380px] items-center gap-4 px-4 py-4 sm:px-6 lg:px-8">
        <div className="flex min-w-0 flex-1 items-center gap-3">
          <Button
            aria-label="Mở điều hướng"
            className="lg:hidden"
            onClick={onOpenNavigation}
            size="icon"
            variant="secondary"
          >
            <MenuIcon className="h-5 w-5" />
          </Button>

          <div className="min-w-0">
            <p className="text-[11px] font-semibold uppercase tracking-[0.28em] text-slate-400">
              Bảng điều khiển
            </p>
            <div className="mt-1 flex flex-wrap items-center gap-2">
              <h1 className="truncate text-xl font-semibold tracking-tight text-slate-950 sm:text-[1.7rem]">
                {activeItem.label}
              </h1>
              <span className="hidden items-center gap-2 rounded-full border border-white/80 bg-white/80 px-3 py-1 text-xs font-medium text-slate-500 shadow-[0_12px_30px_-24px_rgba(15,23,42,0.45)] sm:inline-flex">
                <CalendarIcon className="h-4 w-4" />
                {dayFormatter.format(new Date())}
              </span>
            </div>
            <p className="hidden max-w-2xl text-sm leading-6 text-slate-500 lg:block">
              {activeItem.description}
            </p>
          </div>
        </div>

        <div className="flex items-center gap-2 sm:gap-3">
          <div className="hidden items-center gap-3 rounded-[24px] border border-white/75 bg-white/90 px-3 py-2 shadow-[0_18px_38px_-28px_rgba(15,23,42,0.45)] md:flex">
            <div className="flex h-11 w-11 items-center justify-center rounded-2xl bg-slate-950 text-sm font-semibold text-white">
              {getInitials(user?.full_name, user?.email)}
            </div>
            <div className="max-w-48">
              <p className="truncate text-sm font-semibold text-slate-950">{user?.full_name}</p>
              <p className="truncate text-xs text-slate-500">{user?.email}</p>
            </div>
          </div>

          <Button onClick={onLogout} size="sm" variant="secondary">
            <LogOutIcon className="h-4 w-4" />
            Đăng xuất
          </Button>
        </div>
      </div>
    </header>
  );
}
