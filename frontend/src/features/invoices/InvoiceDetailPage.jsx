import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";

import { confirmInvoicePayment, createInvoiceVnpayPayment, getInvoice } from "../../api/invoices";
import { ErrorBanner } from "../../components/ErrorBanner";
import { ArrowLeftIcon, CheckIcon, ExternalLinkIcon } from "../../components/Icons";
import { InvoiceItemsList } from "../../components/InvoiceItemsList";
import { InvoiceQrCard } from "../../components/InvoiceQr";
import { LoadingSkeleton } from "../../components/LoadingSkeleton";
import { PageHeader } from "../../components/PageHeader";
import { StatusBadge } from "../../components/StatusBadge";
import { VnpayPaymentCard } from "../../components/VnpayPaymentCard";
import { Button } from "../../components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "../../components/ui/card";
import { useAuth } from "../../context/AuthContext";
import { formatDate, formatMoney } from "../../lib/formatters";
import { buildPublicInvoiceUrl, invoiceQrFileName } from "../../lib/invoiceLinks";

export function InvoiceDetailPage() {
  const { invoiceId } = useParams();
  const { token } = useAuth();
  const [invoice, setInvoice] = useState(null);
  const [isLoading, setIsLoading] = useState(true);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState("");

  async function loadInvoice() {
    setIsLoading(true);
    setError("");
    try {
      setInvoice(await getInvoice(invoiceId, token));
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setIsLoading(false);
    }
  }

  useEffect(() => {
    loadInvoice();
  }, [invoiceId, token]);

  async function handleConfirmPayment() {
    setIsSubmitting(true);
    setError("");
    try {
      setInvoice(await confirmInvoicePayment(invoice.id, token));
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setIsSubmitting(false);
    }
  }

  if (isLoading) {
    return <LoadingSkeleton rows={6} />;
  }

  if (!invoice) {
    return (
      <Card className="p-6">
        <p className="font-semibold text-slate-950">Không thể mở hóa đơn</p>
        <p className="mt-2 text-sm text-slate-500">{error || "Không tìm thấy hóa đơn."}</p>
      </Card>
    );
  }

  const publicUrl = buildPublicInvoiceUrl(invoice.public_token);
  const canConfirm = invoice.payment_status === "pending_confirmation";

  return (
    <>
      <PageHeader
        description={`${invoice.room_name_snapshot} / ${invoice.tenant_name_snapshot}`}
        eyebrow={invoice.invoice_number}
        title="Chi tiết hóa đơn"
      >
        <Link
          className="mt-4 inline-flex items-center gap-2 text-sm font-medium text-blue-700 transition hover:text-blue-800"
          to="/invoices"
        >
          <ArrowLeftIcon />
          Quay lại hóa đơn
        </Link>
      </PageHeader>

      <ErrorBanner message={error} title="Không thể cập nhật thanh toán" />

      <div className="grid gap-6 xl:grid-cols-[0.9fr_1.1fr]">
        <div className="grid gap-6">
          <Card>
            <CardHeader>
              <CardTitle>Tóm tắt</CardTitle>
            </CardHeader>
            <CardContent className="grid gap-5">
              <div className="rounded-2xl bg-slate-950 p-5 text-white">
                <p className="text-sm text-white/60">Tổng hóa đơn</p>
                <p className="mt-3 text-4xl font-semibold tracking-tight">{formatMoney(invoice.total_amount)}</p>
                <div className="mt-5 flex items-center justify-between gap-3">
                  <span className="text-sm text-white/60">Trạng thái</span>
                  <StatusBadge status={invoice.payment_status} />
                </div>
              </div>

              <div className="grid gap-3 rounded-2xl bg-slate-50 p-4">
                <div className="flex items-center justify-between gap-4">
                  <span className="text-sm text-slate-500">Kỳ tính tiền</span>
                  <span className="text-sm font-medium text-slate-900">
                    {invoice.period_start} đến {invoice.period_end}
                  </span>
                </div>
                <div className="flex items-center justify-between gap-4">
                  <span className="text-sm text-slate-500">Hạn thanh toán</span>
                  <span className="text-sm font-medium text-slate-900">{formatDate(invoice.due_date)}</span>
                </div>
              </div>

              <div className="rounded-2xl bg-slate-50 p-4">
                <p className="text-sm font-semibold text-slate-950">Khách thuê</p>
                <p className="mt-2 text-sm text-slate-600">{invoice.tenant_name_snapshot}</p>
                <p className="text-sm text-slate-500">
                  {invoice.tenant_phone_snapshot || invoice.tenant_email_snapshot}
                </p>
              </div>

              <Button
                disabled={!canConfirm || isSubmitting}
                onClick={handleConfirmPayment}
                variant={canConfirm ? "success" : "secondary"}
              >
                <CheckIcon />
                {canConfirm ? "Xác nhận thanh toán" : "Không cần xác nhận"}
              </Button>
              <a
                className="inline-flex h-10 items-center justify-center gap-2 rounded-xl border border-slate-200 bg-white px-4 text-sm font-medium text-slate-700 transition hover:-translate-y-0.5 hover:bg-slate-50 active:translate-y-0 active:scale-[0.98]"
                href={publicUrl}
                rel="noreferrer"
                target="_blank"
              >
                <ExternalLinkIcon />
                Mở hóa đơn công khai
              </a>
            </CardContent>
          </Card>

          <VnpayPaymentCard
            invoice={invoice}
            onCreatePayment={() => createInvoiceVnpayPayment(invoice.id, token)}
          />

          <InvoiceQrCard
            fileName={invoiceQrFileName(invoice)}
            invoiceNumber={invoice.invoice_number}
            publicUrl={publicUrl}
            roomName={invoice.room_name_snapshot}
            tenantName={invoice.tenant_name_snapshot}
          />
        </div>

        <InvoiceItemsList invoice={invoice} />
      </div>
    </>
  );
}
