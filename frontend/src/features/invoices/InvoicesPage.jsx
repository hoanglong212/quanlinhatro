import { useEffect, useMemo, useState } from "react";
import { Link } from "react-router-dom";

import { createInvoiceVnpayPayment, generateInvoice, listInvoices } from "../../api/invoices";
import { listRooms } from "../../api/rooms";
import { DataTable } from "../../components/DataTable";
import { EmptyState } from "../../components/EmptyState";
import { ErrorBanner } from "../../components/ErrorBanner";
import { FormField } from "../../components/FormField";
import { CheckIcon, CopyIcon, EyeIcon, PlusIcon, ReceiptIcon, SearchIcon, SparkIcon } from "../../components/Icons";
import { LoadingSkeleton } from "../../components/LoadingSkeleton";
import { ModalForm } from "../../components/ModalForm";
import { PageHeader } from "../../components/PageHeader";
import { StatCard } from "../../components/StatCard";
import { StatusBadge } from "../../components/StatusBadge";
import { VnpayQrDownloadButton, vnpayQrFileName } from "../../components/VnpayPaymentCard";
import { Button } from "../../components/ui/button";
import { Card } from "../../components/ui/card";
import { useAuth } from "../../context/AuthContext";
import { compactPayload, readForm } from "../../lib/forms";
import { formatDate, formatMoney, getCurrentMonth } from "../../lib/formatters";
import { buildPublicInvoiceUrl } from "../../lib/invoiceLinks";

export function InvoicesPage() {
  const { token } = useAuth();
  const [invoices, setInvoices] = useState([]);
  const [rooms, setRooms] = useState([]);
  const [month, setMonth] = useState(getCurrentMonth());
  const [copiedId, setCopiedId] = useState(null);
  const [search, setSearch] = useState("");
  const [statusFilter, setStatusFilter] = useState("");
  const [roomFilter, setRoomFilter] = useState("");
  const [isGenerating, setIsGenerating] = useState(false);
  const [isLoading, setIsLoading] = useState(true);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState("");

  async function loadData() {
    setIsLoading(true);
    setError("");
    try {
      const [invoiceRows, roomRows] = await Promise.all([listInvoices(token), listRooms(token)]);
      setInvoices(invoiceRows);
      setRooms(roomRows);
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setIsLoading(false);
    }
  }

  useEffect(() => {
    loadData();
  }, [token]);

  const filteredInvoices = useMemo(() => {
    const query = search.trim().toLowerCase();
    return invoices.filter((invoice) => {
      if (invoice.period_start?.slice(0, 7) !== month) {
        return false;
      }
      if (statusFilter && invoice.payment_status !== statusFilter) {
        return false;
      }
      if (roomFilter && String(invoice.room_id) !== roomFilter) {
        return false;
      }
      if (!query) {
        return true;
      }
      const contact = `${invoice.tenant_phone_snapshot || ""} ${invoice.tenant_email_snapshot || ""}`;
      return (
        String(invoice.invoice_number || "").toLowerCase().includes(query) ||
        String(invoice.room_name_snapshot || "").toLowerCase().includes(query) ||
        String(invoice.tenant_name_snapshot || "").toLowerCase().includes(query) ||
        contact.toLowerCase().includes(query)
      );
    });
  }, [invoices, month, roomFilter, search, statusFilter]);

  const invoiceStats = useMemo(() => {
    const totalAmount = filteredInvoices.reduce((sum, invoice) => sum + Number(invoice.total_amount ?? 0), 0);
    const paidAmount = filteredInvoices
      .filter((invoice) => invoice.payment_status === "paid")
      .reduce((sum, invoice) => sum + Number(invoice.total_amount ?? 0), 0);
    const unpaidCount = filteredInvoices.filter((invoice) => invoice.payment_status === "unpaid").length;
    const pendingCount = filteredInvoices.filter(
      (invoice) => invoice.payment_status === "pending_confirmation",
    ).length;

    return { paidAmount, pendingCount, totalAmount, unpaidCount };
  }, [filteredInvoices]);

  const roomOptions = [
    { label: "Chọn phòng", value: "" },
    ...rooms.map((room) => ({ label: room.name, value: room.id })),
  ];

  async function handleGenerate(event) {
    event.preventDefault();
    setIsSubmitting(true);
    setError("");

    const values = readForm(event);
    const payload = compactPayload({
      room_id: values.room_id ? Number(values.room_id) : "",
      month: values.month,
      due_date: values.due_date,
      note: values.note,
    });

    try {
      await generateInvoice(payload, token);
      setIsGenerating(false);
      await loadData();
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setIsSubmitting(false);
    }
  }

  function getPublicUrl(invoice) {
    return buildPublicInvoiceUrl(invoice.public_token);
  }

  async function copyPublicLink(invoice) {
    if (!invoice.public_token) {
      return;
    }
    await navigator.clipboard.writeText(getPublicUrl(invoice));
    setCopiedId(invoice.id);
    window.setTimeout(() => setCopiedId(null), 1400);
  }

  const columns = [
    {
      key: "room",
      header: "Phòng",
      render: (invoice) => (
        <div>
          <p className="font-semibold text-slate-950">{invoice.room_name_snapshot}</p>
          <p className="mt-1 text-xs text-slate-500">{invoice.invoice_number}</p>
        </div>
      ),
    },
    {
      key: "tenant",
      header: "Khách thuê",
      render: (invoice) => (
        <div>
          <p className="font-medium text-slate-800">{invoice.tenant_name_snapshot}</p>
          <p className="mt-1 text-xs text-slate-500">{invoice.tenant_phone_snapshot}</p>
        </div>
      ),
    },
    {
      key: "total",
      header: "Tổng tiền",
      render: (invoice) => formatMoney(invoice.total_amount),
    },
    {
      key: "status",
      header: "Trạng thái",
      render: (invoice) => <StatusBadge status={invoice.payment_status} />,
    },
    {
      key: "due_date",
      header: "Hạn thanh toán",
      render: (invoice) => formatDate(invoice.due_date),
    },
    {
      key: "actions",
      header: "Thao tác",
      cellClassName: "text-right",
      className: "text-right",
      render: (invoice) => (
        <div className="flex justify-end gap-2">
          <Button
            disabled={!invoice.public_token}
            onClick={() => copyPublicLink(invoice)}
            size="sm"
            variant={copiedId === invoice.id ? "success" : "outline"}
          >
            {copiedId === invoice.id ? <CheckIcon /> : <CopyIcon />}
            {copiedId === invoice.id ? "Đã sao chép" : "Sao chép link"}
          </Button>
          <VnpayQrDownloadButton
            disabled={invoice.payment_status === "paid"}
            fileName={vnpayQrFileName(invoice)}
            onCreatePayment={() => createInvoiceVnpayPayment(invoice.id, token)}
            onError={setError}
          />
          <Link
            className="inline-flex h-9 items-center justify-center gap-2 whitespace-nowrap rounded-xl bg-blue-50 px-3 text-sm font-medium text-blue-700 transition duration-200 hover:-translate-y-0.5 hover:bg-blue-100 active:translate-y-0 active:scale-[0.98]"
            to={`/invoices/${invoice.id}`}
          >
            <EyeIcon />
            Xem
          </Link>
        </div>
      ),
    },
  ];

  return (
    <>
      <PageHeader
        action={{ label: "Tạo hóa đơn", icon: <PlusIcon />, onClick: () => setIsGenerating(true) }}
        description="Tạo hóa đơn tháng từ tiền phòng, điều khoản hợp đồng và chỉ số điện nước."
        title="Hóa đơn"
      />

      <section className="mb-6 grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <StatCard
          helper={`${filteredInvoices.length} hóa đơn trong tháng`}
          icon={<ReceiptIcon />}
          label="Tổng đã lập"
          value={formatMoney(invoiceStats.totalAmount)}
        />
        <StatCard
          helper="Thanh toán đã xác nhận"
          icon={<CheckIcon />}
          label="Đã thu"
          tone="green"
          value={formatMoney(invoiceStats.paidAmount)}
        />
        <StatCard
          helper="Chờ khách thuê thanh toán"
          icon={<ReceiptIcon />}
          label="Chưa thanh toán"
          tone="red"
          value={invoiceStats.unpaidCount}
        />
        <StatCard
          helper="Cần chủ trọ xác nhận"
          icon={<SparkIcon />}
          label="Chờ xác nhận"
          tone="yellow"
          value={invoiceStats.pendingCount}
        />
      </section>

      <Card className="mb-6 p-4">
        <div className="grid gap-3 lg:grid-cols-[auto_auto_auto_1fr]">
          <label className="inline-flex flex-col gap-2">
            <span className="text-sm font-medium text-slate-600">Tháng tính tiền</span>
            <input
              className="h-11 rounded-xl border border-slate-200 bg-white px-3 text-sm outline-none transition focus:border-blue-500 focus:ring-4 focus:ring-blue-600/10"
              onChange={(event) => setMonth(event.target.value)}
              type="month"
              value={month}
            />
          </label>
          <label className="inline-flex flex-col gap-2">
            <span className="text-sm font-medium text-slate-600">Phòng</span>
            <select
              className="h-11 rounded-xl border border-slate-200 bg-white px-3 text-sm outline-none transition focus:border-blue-500 focus:ring-4 focus:ring-blue-600/10"
              onChange={(event) => setRoomFilter(event.target.value)}
              value={roomFilter}
            >
              <option value="">Tất cả phòng</option>
              {rooms.map((room) => (
                <option key={room.id} value={room.id}>
                  {room.name}
                </option>
              ))}
            </select>
          </label>
          <label className="inline-flex flex-col gap-2">
            <span className="text-sm font-medium text-slate-600">Trạng thái</span>
            <select
              className="h-11 rounded-xl border border-slate-200 bg-white px-3 text-sm outline-none transition focus:border-blue-500 focus:ring-4 focus:ring-blue-600/10"
              onChange={(event) => setStatusFilter(event.target.value)}
              value={statusFilter}
            >
              <option value="">Tất cả trạng thái</option>
              <option value="paid">Đã thanh toán</option>
              <option value="unpaid">Chưa thanh toán</option>
              <option value="pending_confirmation">Chờ xác nhận</option>
            </select>
          </label>
          <label className="inline-flex flex-col gap-2">
            <span className="text-sm font-medium text-slate-600">Tìm nhanh</span>
            <div className="relative">
              <SearchIcon className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400" />
              <input
                className="h-11 w-full rounded-xl border border-slate-200 bg-white pl-9 pr-3 text-sm outline-none transition focus:border-blue-500 focus:ring-4 focus:ring-blue-600/10"
                onChange={(event) => setSearch(event.target.value)}
                placeholder="Mã hóa đơn, phòng, khách..."
                value={search}
              />
            </div>
          </label>
        </div>
      </Card>

      <ErrorBanner message={error} title="Không thể tải dữ liệu hóa đơn" />

      {isLoading ? (
        <LoadingSkeleton />
      ) : (
        <DataTable
          columns={columns}
          description="Hóa đơn được tạo từ tiền thuê phòng và điện nước trong tháng đã chọn."
          empty={
            <EmptyState
              action={{ label: "Tạo hóa đơn", icon: <PlusIcon />, onClick: () => setIsGenerating(true) }}
              description="Tạo hóa đơn sau khi đã có phòng, hợp đồng và chỉ số điện nước."
              title="Chưa có hóa đơn trong tháng này"
            />
          }
          rows={filteredInvoices}
          title="Danh sách hóa đơn"
        />
      )}

      <ModalForm
        error={error}
        isOpen={isGenerating}
        isSubmitting={isSubmitting}
        onClose={() => setIsGenerating(false)}
        onSubmit={handleGenerate}
        submitLabel="Tạo hóa đơn"
        title="Tạo hóa đơn"
      >
        <div className="grid gap-4 sm:grid-cols-2">
          <FormField as="select" label="Phòng" name="room_id" options={roomOptions} required />
          <FormField defaultValue={month} label="Tháng tính tiền" name="month" required type="month" />
          <FormField label="Hạn thanh toán" name="due_date" type="date" />
        </div>
        <FormField as="textarea" label="Ghi chú" name="note" />
      </ModalForm>
    </>
  );
}
