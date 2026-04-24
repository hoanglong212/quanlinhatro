import { NavLink } from "react-router-dom";

import { cn } from "../../lib/utils";
import { XIcon } from "../Icons";
import { Button } from "../ui/button";
import { dashboardNavItems } from "./navigation";

function SidebarContent({ onNavigate, showCloseButton = false, onClose }) {
  return (
    <>
      <div className="flex items-start justify-between gap-4 border-b border-white/60 pb-5">
        <div className="flex items-center gap-3">
          <div className="flex h-12 w-12 items-center justify-center rounded-[20px] bg-slate-950 text-sm font-bold text-white shadow-[0_14px_28px_-18px_rgba(15,23,42,0.8)]">
            TL
          </div>
          <div>
            <p className="text-base font-semibold text-slate-950">TroLy</p>
            <p className="text-sm text-slate-500">Quản lý nhà trọ gọn và rõ hơn</p>
          </div>
        </div>
        {showCloseButton ? (
          <Button aria-label="Đóng điều hướng" onClick={onClose} size="icon" variant="ghost">
            <XIcon className="h-5 w-5" />
          </Button>
        ) : null}
      </div>

      <div className="mt-6 rounded-[28px] border border-white/60 bg-white/72 p-4 shadow-[0_18px_40px_-30px_rgba(15,23,42,0.45)]">
        <p className="text-xs font-semibold uppercase tracking-[0.26em] text-slate-400">
          Không gian làm việc
        </p>
        <p className="mt-3 text-lg font-semibold tracking-tight text-slate-950">
          Một bảng điều khiển cho phòng, hợp đồng và hóa đơn.
        </p>
        <p className="mt-2 text-sm leading-6 text-slate-500">
          Giữ mọi thao tác quản lý trong cùng một luồng, tối ưu cho desktop lẫn mobile.
        </p>
      </div>

      <nav className="mt-6 space-y-2.5">
        {dashboardNavItems.map((item) => {
          const Icon = item.Icon;

          return (
            <NavLink
              className={({ isActive }) =>
                cn(
                  "group flex items-start gap-3 rounded-[26px] border px-3.5 py-3 transition duration-200",
                  isActive
                    ? "border-slate-950/5 bg-slate-950 text-white shadow-[0_22px_44px_-28px_rgba(15,23,42,0.8)]"
                    : "border-transparent bg-transparent text-slate-600 hover:border-white/70 hover:bg-white/72 hover:text-slate-950",
                )
              }
              end={item.to === "/"}
              key={item.to}
              onClick={onNavigate}
              to={item.to}
            >
              {({ isActive }) => (
                <>
                  <span
                    className={cn(
                      "mt-0.5 flex h-11 w-11 shrink-0 items-center justify-center rounded-2xl border transition duration-200",
                      isActive
                        ? "border-white/15 bg-white/10 text-white"
                        : "border-white/60 bg-white/80 text-slate-700 group-hover:border-slate-200",
                    )}
                  >
                    <Icon className="h-5 w-5" />
                  </span>
                  <span className="min-w-0">
                    <span className="block text-sm font-semibold">{item.label}</span>
                    <span
                      className={cn(
                        "mt-1 block text-sm leading-5",
                        isActive ? "text-white/72" : "text-slate-500",
                      )}
                    >
                      {item.description}
                    </span>
                  </span>
                </>
              )}
            </NavLink>
          );
        })}
      </nav>

      <div className="mt-auto rounded-[28px] border border-slate-900/6 bg-gradient-to-br from-white via-white to-slate-100/90 p-5 shadow-[0_20px_50px_-34px_rgba(15,23,42,0.5)]">
        <p className="text-sm font-semibold text-slate-950">Luồng làm việc tối ưu</p>
        <div className="mt-4 grid gap-3">
          <div className="rounded-2xl bg-slate-950 px-4 py-3 text-white">
            <p className="text-xs uppercase tracking-[0.2em] text-white/55">Bước 1</p>
            <p className="mt-1 text-sm font-medium">Thiết lập phòng và hợp đồng trước.</p>
          </div>
          <div className="rounded-2xl border border-slate-200 bg-white/90 px-4 py-3">
            <p className="text-xs uppercase tracking-[0.2em] text-slate-400">Bước 2</p>
            <p className="mt-1 text-sm font-medium text-slate-700">
              Nhập chỉ số, tạo hóa đơn và theo dõi thanh toán theo tháng.
            </p>
          </div>
        </div>
      </div>
    </>
  );
}

export function Sidebar({ isMobile = false, isOpen = false, onClose }) {
  if (isMobile) {
    return (
      <aside
        className={cn(
          "fixed inset-y-3 left-3 z-50 flex w-[min(22rem,calc(100vw-1.5rem))] flex-col rounded-[32px] border border-white/60 bg-[rgba(248,250,252,0.92)] p-5 shadow-[0_30px_70px_-34px_rgba(15,23,42,0.75)] backdrop-blur-2xl transition duration-300 lg:hidden",
          isOpen ? "translate-x-0 opacity-100" : "-translate-x-[110%] opacity-0",
        )}
      >
        <SidebarContent onClose={onClose} onNavigate={onClose} showCloseButton />
      </aside>
    );
  }

  return (
    <aside className="sticky top-4 hidden h-[calc(100vh-2rem)] w-[18rem] flex-col rounded-[32px] border border-white/60 bg-[rgba(248,250,252,0.9)] p-5 shadow-[0_30px_70px_-34px_rgba(15,23,42,0.32)] backdrop-blur-2xl lg:flex">
      <SidebarContent />
    </aside>
  );
}
