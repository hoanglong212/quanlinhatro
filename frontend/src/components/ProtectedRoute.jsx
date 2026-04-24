import { Navigate, useLocation } from "react-router-dom";

import { useAuth } from "../context/AuthContext";

export function ProtectedRoute({ children, role }) {
  const { user, isBootstrapping } = useAuth();
  const location = useLocation();
  const roleLabel = role === "owner" ? "chủ trọ" : role;

  if (isBootstrapping) {
    return <div className="page-shell text-lg font-medium text-slate-500">Đang tải không gian làm việc...</div>;
  }

  if (!user) {
    return <Navigate to="/login" replace state={{ from: location }} />;
  }

  if (role && user.role !== role) {
    return (
      <div className="page-shell text-center">
        <div className="rounded-2xl border border-slate-200 bg-white p-8 shadow-sm">
          <p className="text-lg font-semibold text-slate-950">Không có quyền truy cập</p>
          <p className="mt-2 text-sm text-slate-500">Khu vực này chỉ dành cho vai trò {roleLabel}.</p>
        </div>
      </div>
    );
  }

  return children;
}
