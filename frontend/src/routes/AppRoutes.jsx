import { Navigate, Route, Routes } from "react-router-dom";

import { ProtectedRoute } from "../components/ProtectedRoute";
import { useAuth } from "../context/AuthContext";
import { ContractsPage } from "../features/contracts/ContractsPage";
import { InvoiceDetailPage } from "../features/invoices/InvoiceDetailPage";
import { InvoicesPage } from "../features/invoices/InvoicesPage";
import { PublicInvoicePage } from "../features/invoices/PublicInvoicePage";
import { MaintenanceNotesPage } from "../features/maintenance-notes/MaintenanceNotesPage";
import { MeterReadingsPage } from "../features/meter-readings/MeterReadingsPage";
import { RoomsPage } from "../features/rooms/RoomsPage";
import { AppLayout } from "../layouts/AppLayout";
import DashboardPage from "../pages/DashboardPage";
import LoginPage from "../pages/LoginPage";
import RegisterPage from "../pages/RegisterPage";

function PublicRoute({ children }) {
  const { user, isBootstrapping } = useAuth();

  if (isBootstrapping) {
    return <div className="page-shell">Đang tải...</div>;
  }

  if (user?.role === "owner") {
    return <Navigate to="/" replace />;
  }

  return children;
}

export function AppRoutes() {
  return (
    <Routes>
      <Route path="/public/invoices/:publicToken" element={<PublicInvoicePage />} />
      <Route
        path="/login"
        element={
          <PublicRoute>
            <LoginPage />
          </PublicRoute>
        }
      />
      <Route
        path="/register"
        element={
          <PublicRoute>
            <RegisterPage />
          </PublicRoute>
        }
      />
      <Route
        element={
          <ProtectedRoute role="owner">
            <AppLayout />
          </ProtectedRoute>
        }
      >
        <Route index element={<DashboardPage />} />
        <Route path="/rooms" element={<RoomsPage />} />
        <Route path="/contracts" element={<ContractsPage />} />
        <Route path="/meter-readings" element={<MeterReadingsPage />} />
        <Route path="/invoices" element={<InvoicesPage />} />
        <Route path="/invoices/:invoiceId" element={<InvoiceDetailPage />} />
        <Route path="/maintenance-notes" element={<MaintenanceNotesPage />} />
      </Route>
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}
