import { NavLink } from "react-router-dom";

import { WrenchIcon } from "../Icons";
import { cn } from "../../lib/utils";

const navItems = [
  {
    label: "Tổng quan",
    to: "/",
    icon: (
      <svg aria-hidden="true" className="h-5 w-5" fill="none" viewBox="0 0 24 24">
        <path
          d="M4 13h7V4H4v9Zm9 7h7v-7h-7v7ZM4 20h7v-5H4v5Zm9-9h7V4h-7v7Z"
          stroke="currentColor"
          strokeLinejoin="round"
          strokeWidth="1.8"
        />
      </svg>
    ),
  },
  {
    label: "Phòng",
    to: "/rooms",
    icon: (
      <svg aria-hidden="true" className="h-5 w-5" fill="none" viewBox="0 0 24 24">
        <path
          d="M4 20V8l8-4 8 4v12M9 20v-7h6v7"
          stroke="currentColor"
          strokeLinecap="round"
          strokeLinejoin="round"
          strokeWidth="1.8"
        />
      </svg>
    ),
  },
  {
    label: "Hợp đồng",
    to: "/contracts",
    icon: (
      <svg aria-hidden="true" className="h-5 w-5" fill="none" viewBox="0 0 24 24">
        <path
          d="M7 4h7l3 3v13H7V4Zm7 0v4h3M9.5 12h5M9.5 16h5"
          stroke="currentColor"
          strokeLinecap="round"
          strokeLinejoin="round"
          strokeWidth="1.8"
        />
      </svg>
    ),
  },
  {
    label: "Chỉ số điện nước",
    to: "/meter-readings",
    icon: (
      <svg aria-hidden="true" className="h-5 w-5" fill="none" viewBox="0 0 24 24">
        <path
          d="M5 19V5h14v14H5Zm4-4V9m3 6v-4m3 4V8"
          stroke="currentColor"
          strokeLinecap="round"
          strokeLinejoin="round"
          strokeWidth="1.8"
        />
      </svg>
    ),
  },
  {
    label: "Hóa đơn",
    to: "/invoices",
    icon: (
      <svg aria-hidden="true" className="h-5 w-5" fill="none" viewBox="0 0 24 24">
        <path
          d="M7 3h10v18l-2-1.2L13 21l-2-1.2L9 21l-2-1.2V3Zm3 6h4M10 13h4M10 17h2"
          stroke="currentColor"
          strokeLinecap="round"
          strokeLinejoin="round"
          strokeWidth="1.8"
        />
      </svg>
    ),
  },
  {
    label: "Ghi chú",
    to: "/maintenance-notes",
    icon: <WrenchIcon className="h-5 w-5" />,
  },
];

export function Sidebar() {
  return (
    <aside className="sticky top-0 hidden h-screen w-72 border-r border-slate-200 bg-white/95 px-5 py-6 shadow-sm backdrop-blur lg:flex lg:flex-col">
      <div className="flex items-center gap-3 px-2">
        <div className="flex h-10 w-10 items-center justify-center rounded-2xl bg-blue-600 text-sm font-bold text-white shadow-sm shadow-blue-600/30">
          TL
        </div>
        <div>
          <p className="text-sm font-semibold text-slate-950">TroLy</p>
          <p className="text-xs text-slate-500">Quản lý nhà trọ</p>
        </div>
      </div>

      <nav className="mt-10 space-y-1.5">
        {navItems.map((item) => (
          <NavLink
            className={({ isActive }) =>
              cn(
                "flex items-center gap-3 rounded-2xl px-3 py-2.5 text-sm font-medium transition duration-200",
                isActive
                  ? "bg-blue-50 text-blue-700 shadow-sm shadow-blue-100"
                  : "text-slate-600 hover:bg-slate-100 hover:text-slate-950",
              )
            }
            end={item.to === "/"}
            key={item.label}
            to={item.to}
          >
            {item.icon}
            {item.label}
          </NavLink>
        ))}
      </nav>

      <div className="mt-auto rounded-2xl border border-slate-200 bg-slate-50 p-4">
        <p className="text-sm font-semibold text-slate-950">Không gian quản lý</p>
        <p className="mt-1 text-xs leading-5 text-slate-500">Theo dõi phòng, hóa đơn và chi phí vận hành.</p>
      </div>
    </aside>
  );
}
