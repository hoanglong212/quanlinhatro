import { useEffect, useState } from "react";
import { useParams } from "react-router-dom";

import { createPublicInvoiceVnpayPayment, getPublicInvoice, markPublicInvoicePaid } from "../../api/invoices";
import { ErrorBanner } from "../../components/ErrorBanner";
import { CheckIcon, ReceiptIcon } from "../../components/Icons";
import { InvoiceItemsList } from "../../components/InvoiceItemsList";
import { LoadingSkeleton } from "../../components/LoadingSkeleton";
import { StatusBadge } from "../../components/StatusBadge";
import { VnpayPaymentCard } from "../../components/VnpayPaymentCard";
import { Button } from "../../components/ui/button";
import { Card, CardContent } from "../../components/ui/card";
import { useAuth } from "../../context/AuthContext";
import { formatDate, formatMoney } from "../../lib/formatters";

export function PublicInvoicePage() {
  const { publicToken } = useParams();
  const { user } = useAuth();
  const [invoice, setInvoice] = useState(null);
  const [isLoading, setIsLoading] = useState(true);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState("");

  async function loadInvoice() {
    setIsLoading(true);
    setError("");
    try {
      setInvoice(await getPublicInvoice(publicToken));
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setIsLoading(false);
    }
  }

  useEffect(() => {
    loadInvoice();
  }, [publicToken]);

  async function handleMarkPaid() {
    setIsSubmitting(true);
    setError("");
    try {
      setInvoice(await markPublicInvoicePaid(publicToken));
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setIsSubmitting(false);
    }
  }

  const canMarkPaid = invoice?.payment_status === "unpaid";

  return (
    <div className="min-h-screen bg-gray-50 px-4 py-10 text-slate-950 [background-image:linear-gradient(to_right,rgba(148,163,184,0.14)_1px,transparent_1px),linear-gradient(to_bottom,rgba(148,163,184,0.14)_1px,transparent_1px)] [background-size:48px_48px]">
      <div className="mx-auto max-w-4xl">
        <div className="mb-8 flex items-center justify-between gap-4 rounded-2xl border border-slate-200 bg-white/90 px-4 py-3 shadow-sm backdrop-blur">
          <div className="flex items-center gap-3">
            <div className="flex h-10 w-10 items-center justify-center rounded-2xl bg-blue-600 text-sm font-bold text-white">
              TL
            </div>
            <div>
              <p className="text-sm font-semibold text-slate-950">TroLy</p>
              <p className="text-xs text-slate-500">Thanh toán hóa đơn</p>
            </div>
          </div>
          {user ? (
            <p className="truncate text-sm text-slate-500">Đang đăng nhập: {user.full_name}</p>
          ) : (
            <p className="text-sm text-slate-500">Link hóa đơn công khai</p>
          )}
        </div>

        {isLoading ? (
          <LoadingSkeleton rows={6} />
        ) : invoice ? (
          <>
            <ErrorBanner message={error} title="Không thể cập nhật thanh toán" />

            <Card className="mb-6 overflow-hidden">
              <CardContent className="grid gap-8 p-6 md:grid-cols-[1.1fr_0.9fr]">
                <div>
                  <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-blue-50 text-blue-700">
                    <ReceiptIcon className="h-5 w-5" />
                  </div>
                  <p className="mt-5 text-sm font-medium text-blue-600">{invoice.invoice_number}</p>
                  <h1 className="mt-2 text-3xl font-semibold tracking-tight text-slate-950">
                    {invoice.room_name_snapshot}
                  </h1>
                  <p className="mt-2 text-sm text-slate-500">
                    Kỳ tính tiền {invoice.period_start} đến {invoice.period_end}
                  </p>
                  <div className="mt-6 rounded-2xl bg-slate-50 p-4">
                    <p className="text-sm font-semibold text-slate-950">{invoice.tenant_name_snapshot}</p>
                    <p className="mt-1 text-sm text-slate-500">
                      {invoice.tenant_phone_snapshot || invoice.tenant_email_snapshot}
                    </p>
                  </div>
                </div>

                <div className="rounded-2xl bg-slate-950 p-5 text-white shadow-xl shadow-slate-950/20">
                  <p className="text-sm text-white/60">Số tiền cần thanh toán</p>
                  <p className="mt-3 text-4xl font-semibold tracking-tight">
                    {formatMoney(invoice.total_amount)}
                  </p>
                  <div className="mt-5 flex items-center justify-between gap-3">
                    <span className="text-sm text-white/60">Hạn thanh toán</span>
                    <span className="text-sm font-medium">{formatDate(invoice.due_date)}</span>
                  </div>
                  <div className="mt-4 flex items-center justify-between gap-3">
                    <span className="text-sm text-white/60">Trạng thái</span>
                    <StatusBadge status={invoice.payment_status} />
                  </div>
                  <Button
                    className="mt-6 w-full bg-white text-slate-950 hover:bg-slate-100 active:bg-slate-200"
                    disabled={!canMarkPaid || isSubmitting}
                    onClick={handleMarkPaid}
                  >
                    <CheckIcon />
                    {canMarkPaid ? "Đã thanh toán" : "Thanh toán đã được cập nhật"}
                  </Button>
                  <p className="mt-3 text-xs leading-5 text-white/55">
                    Sau khi bấm, chủ trọ sẽ nhận trạng thái chờ xác nhận thanh toán.
                  </p>
                </div>
              </CardContent>
            </Card>

            <div className="mb-6">
              <VnpayPaymentCard
                invoice={invoice}
                onCreatePayment={() => createPublicInvoiceVnpayPayment(publicToken)}
              />
            </div>

            <InvoiceItemsList invoice={invoice} />
          </>
        ) : (
          <Card className="p-6">
            <p className="font-semibold text-slate-950">Không tìm thấy hóa đơn</p>
            <p className="mt-2 text-sm text-slate-500">{error}</p>
          </Card>
        )}
      </div>
    </div>
  );
}
