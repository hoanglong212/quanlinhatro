import { NavLink } from "react-router-dom";

import { getInitials } from "../../lib/formatters";
import { LogOutIcon } from "../Icons";
import { Button } from "../ui/button";

const mobileItems = [
  { label: "Tổng quan", to: "/" },
  { label: "Phòng", to: "/rooms" },
  { label: "Hợp đồng", to: "/contracts" },
  { label: "Điện nước", to: "/meter-readings" },
  { label: "Hóa đơn", to: "/invoices" },
  { label: "Ghi chú", to: "/maintenance-notes" },
];

export function Topbar({ onLogout, user }) {
  return (
    <header className="sticky top-0 z-20 border-b border-slate-200/80 bg-gray-50/85 backdrop-blur">
      <div className="mx-auto flex min-h-20 max-w-[1200px] flex-col justify-center gap-4 px-4 py-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between gap-4">
          <div className="flex items-center gap-3 lg:hidden">
            <div className="flex h-10 w-10 items-center justify-center rounded-2xl bg-blue-600 text-sm font-bold text-white">
              TL
            </div>
            <div>
              <p className="text-sm font-semibold text-slate-950">TroLy</p>
              <p className="text-xs text-slate-500">Quản lý nhà trọ</p>
            </div>
          </div>

          <div className="ml-auto flex items-center gap-3">
            <div className="hidden items-center gap-3 rounded-2xl border border-slate-200 bg-white py-1.5 pl-2 pr-3 shadow-sm sm:flex">
              <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-slate-900 text-xs font-semibold text-white">
                {getInitials(user?.full_name, user?.email)}
              </div>
              <div className="max-w-44">
                <p className="truncate text-sm font-semibold text-slate-900">{user?.full_name}</p>
                <p className="truncate text-xs text-slate-500">{user?.email}</p>
              </div>
            </div>
            <Button onClick={onLogout} variant="secondary">
              <LogOutIcon />
              Đăng xuất
            </Button>
          </div>
        </div>

        <nav className="flex gap-2 overflow-x-auto lg:hidden">
          {mobileItems.map((item) => (
            <NavLink
              className={({ isActive }) =>
                `whitespace-nowrap rounded-xl px-3 py-2 text-sm font-medium transition ${
                  isActive ? "bg-blue-50 text-blue-700" : "text-slate-600 hover:bg-slate-100"
                }`
              }
              end={item.to === "/"}
              key={item.label}
              to={item.to}
            >
              {item.label}
            </NavLink>
          ))}
        </nav>
      </div>
    </header>
  );
}
