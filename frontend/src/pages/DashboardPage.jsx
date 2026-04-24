import { useEffect, useMemo, useState } from "react";

import { getDashboardSummary } from "../api/dashboard";
import { listInvoices } from "../api/invoices";
import { InvoiceTable } from "../components/dashboard/InvoiceTable";
import { KpiCard } from "../components/dashboard/KpiCard";
import { PaymentDistribution } from "../components/dashboard/PaymentDistribution";
import { ErrorBanner } from "../components/ErrorBanner";
import { RefreshIcon } from "../components/Icons";
import { PageHeader } from "../components/PageHeader";
import { Card } from "../components/ui/card";
import { useAuth } from "../context/AuthContext";
import { formatMoney, formatMonthLabel, formatNumber, getCurrentMonth } from "../lib/formatters";

const emptySummary = {
  total_invoices: 0,
  total_amount: "0",
  paid_amount: "0",
  unpaid_amount: "0",
  pending_count: 0,
  paid_count: 0,
  unpaid_count: 0,
};

function RevenueIcon() {
  return (
    <svg aria-hidden="true" className="h-5 w-5" fill="none" viewBox="0 0 24 24">
      <path
        d="M4 17.5 9 12l4 4 7-8M4 20h16"
        stroke="currentColor"
        strokeLinecap="round"
        strokeLinejoin="round"
        strokeWidth="1.8"
      />
    </svg>
  );
}

function PaidIcon() {
  return (
    <svg aria-hidden="true" className="h-5 w-5" fill="none" viewBox="0 0 24 24">
      <path
        d="m5 12 4 4L19 6"
        stroke="currentColor"
        strokeLinecap="round"
        strokeLinejoin="round"
        strokeWidth="1.8"
      />
    </svg>
  );
}

function UnpaidIcon() {
  return (
    <svg aria-hidden="true" className="h-5 w-5" fill="none" viewBox="0 0 24 24">
      <path
        d="M7 7h10M7 12h10M7 17h6"
        stroke="currentColor"
        strokeLinecap="round"
        strokeLinejoin="round"
        strokeWidth="1.8"
      />
    </svg>
  );
}

function PendingIcon() {
  return (
    <svg aria-hidden="true" className="h-5 w-5" fill="none" viewBox="0 0 24 24">
      <path
        d="M12 6v6l4 2M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0Z"
        stroke="currentColor"
        strokeLinecap="round"
        strokeLinejoin="round"
        strokeWidth="1.8"
      />
    </svg>
  );
}

function LoadingKpis() {
  return Array.from({ length: 4 }).map((_, index) => (
    <Card className="h-36 animate-pulse p-5" key={index}>
      <div className="h-4 w-24 rounded bg-slate-100" />
      <div className="mt-6 h-8 w-32 rounded bg-slate-100" />
      <div className="mt-4 h-3 w-20 rounded bg-slate-100" />
    </Card>
  ));
}

export default function DashboardPage() {
  const { token } = useAuth();
  const [month, setMonth] = useState(getCurrentMonth());
  const [summary, setSummary] = useState(null);
  const [invoices, setInvoices] = useState([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState("");
  const [reloadKey, setReloadKey] = useState(0);

  useEffect(() => {
    let ignore = false;

    async function loadDashboard() {
      setIsLoading(true);
      setError("");

      try {
        const [summaryResponse, invoiceResponse] = await Promise.all([
          getDashboardSummary(month, token),
          listInvoices(token),
        ]);

        if (!ignore) {
          setSummary(summaryResponse);
          setInvoices(invoiceResponse);
        }
      } catch (requestError) {
        if (!ignore) {
          setSummary(emptySummary);
          setInvoices([]);
          setError(requestError.message);
        }
      } finally {
        if (!ignore) {
          setIsLoading(false);
        }
      }
    }

    loadDashboard();

    return () => {
      ignore = true;
    };
  }, [month, reloadKey, token]);

  const displaySummary = summary ?? emptySummary;
  const monthlyInvoices = useMemo(
    () =>
      invoices
        .filter((invoice) => invoice.period_start?.slice(0, 7) === month)
        .sort((left, right) => new Date(right.issued_at) - new Date(left.issued_at)),
    [invoices, month],
  );

  const kpis = [
    {
      label: "Tổng doanh thu",
      value: formatMoney(displaySummary.total_amount),
      helper: `${formatNumber(displaySummary.total_invoices)} hóa đơn`,
      icon: <RevenueIcon />,
    },
    {
      label: "Đã thu",
      value: formatMoney(displaySummary.paid_amount),
      helper: `${formatNumber(displaySummary.paid_count)} đã thanh toán`,
      icon: <PaidIcon />,
    },
    {
      label: "Chưa thu",
      value: formatMoney(displaySummary.unpaid_amount),
      helper: `${formatNumber(displaySummary.unpaid_count)} chưa thanh toán`,
      icon: <UnpaidIcon />,
    },
    {
      label: "Chờ xác nhận",
      value: formatNumber(displaySummary.pending_count),
      helper: "Cần chủ trọ xác nhận",
      icon: <PendingIcon />,
    },
  ];

  return (
    <>
      <PageHeader
        description="Theo dõi doanh thu, trạng thái thanh toán và hóa đơn của khách thuê theo tháng."
        eyebrow={formatMonthLabel(month)}
        title="Tổng quan"
      >
        <label className="mt-5 inline-flex items-center gap-3 rounded-2xl border border-slate-200 bg-white px-3 py-2 shadow-sm">
          <span className="text-sm font-medium text-slate-600">Tháng</span>
          <input
            className="h-9 rounded-xl border border-slate-200 bg-white px-3 text-sm font-medium text-slate-700 outline-none transition focus:border-blue-500 focus:ring-4 focus:ring-blue-600/10"
            onChange={(event) => setMonth(event.target.value)}
            type="month"
            value={month}
          />
        </label>
      </PageHeader>

      <ErrorBanner
        action={{
          label: "Thử lại",
          icon: <RefreshIcon />,
          onClick: () => setReloadKey((currentKey) => currentKey + 1),
        }}
        message={error}
        title="Không thể tải dữ liệu tổng quan"
      />

      <section className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
        {isLoading ? <LoadingKpis /> : kpis.map((kpi) => <KpiCard key={kpi.label} {...kpi} />)}
      </section>

      <section className="mt-6 grid gap-6 xl:grid-cols-[0.82fr_1.18fr]">
        <PaymentDistribution summary={displaySummary} />
        <Card className="overflow-hidden">
          <div className="grid min-h-full gap-6 p-6 md:grid-cols-[1fr_0.9fr]">
            <div>
              <p className="text-base font-semibold text-slate-950">Thu trong tháng</p>
              <p className="mt-1 text-sm leading-6 text-slate-500">
                Số đã thu và chưa thu được tính từ tổng tiền hóa đơn đã lưu.
              </p>
              <div className="mt-8">
                <p className="text-4xl font-semibold tracking-tight text-slate-950">
                  {formatMoney(displaySummary.total_amount)}
                </p>
                <p className="mt-2 text-sm text-slate-500">Đã lập hóa đơn trong {formatMonthLabel(month)}</p>
              </div>
            </div>

            <div className="flex flex-col justify-end gap-3">
              <div className="rounded-2xl bg-green-50 p-4">
                    <p className="text-sm font-medium text-green-700">Đã thu</p>
                <p className="mt-2 text-2xl font-semibold text-green-950">
                  {formatMoney(displaySummary.paid_amount)}
                </p>
              </div>
              <div className="rounded-2xl bg-red-50 p-4">
                    <p className="text-sm font-medium text-red-700">Còn lại</p>
                <p className="mt-2 text-2xl font-semibold text-red-950">
                  {formatMoney(displaySummary.unpaid_amount)}
                </p>
              </div>
            </div>
          </div>
        </Card>
      </section>

      <section className="mt-6">
        <InvoiceTable invoices={monthlyInvoices} />
      </section>
    </>
  );
}
