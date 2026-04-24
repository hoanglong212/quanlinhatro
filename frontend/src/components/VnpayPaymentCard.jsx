import { useEffect, useState } from "react";

import { formatDate, formatMoney } from "../lib/formatters";
import { CopyIcon, DownloadIcon, ExternalLinkIcon, QrCodeIcon, RefreshIcon } from "./Icons";
import { createQrDataUrl, downloadDataUrl } from "./InvoiceQr";
import { Button } from "./ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "./ui/card";

export function vnpayQrFileName(invoice) {
  const source = invoice?.invoice_number || `hoa-don-${invoice?.id ?? "troly"}`;
  const safeSource = String(source)
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .replace(/[^a-zA-Z0-9_-]+/g, "-")
    .replace(/^-+|-+$/g, "")
    .toLowerCase();
  return `vnpay-${safeSource || "hoa-don"}.png`;
}

export function VnpayQrDownloadButton({ disabled, fileName, onCreatePayment, onError }) {
  const [isDownloading, setIsDownloading] = useState(false);

  async function handleDownload() {
    if (disabled) {
      return;
    }

    setIsDownloading(true);
    try {
      const payment = await onCreatePayment();
      const dataUrl = await createQrDataUrl(payment.qr_payload || payment.payment_url);
      downloadDataUrl(dataUrl, fileName);
    } catch (requestError) {
      onError?.(requestError.message);
    } finally {
      setIsDownloading(false);
    }
  }

  return (
    <Button disabled={disabled || isDownloading} onClick={handleDownload} size="sm" variant="outline">
      <QrCodeIcon />
      {isDownloading ? "Đang tạo..." : "Tải QR VNPay"}
    </Button>
  );
}

export function VnpayPaymentCard({ invoice, onCreatePayment }) {
  const [payment, setPayment] = useState(null);
  const [qrDataUrl, setQrDataUrl] = useState("");
  const [copied, setCopied] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    let ignore = false;

    async function loadQr() {
      if (!payment?.qr_payload) {
        setQrDataUrl("");
        return;
      }

      const nextQr = await createQrDataUrl(payment.qr_payload, 340);
      if (!ignore) {
        setQrDataUrl(nextQr);
      }
    }

    loadQr();

    return () => {
      ignore = true;
    };
  }, [payment]);

  async function handleCreatePayment() {
    setIsLoading(true);
    setError("");
    try {
      setPayment(await onCreatePayment());
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setIsLoading(false);
    }
  }

  async function handleCopy() {
    if (!payment?.payment_url) {
      return;
    }

    await navigator.clipboard.writeText(payment.payment_url);
    setCopied(true);
    window.setTimeout(() => setCopied(false), 1400);
  }

  async function handleDownload() {
    if (!payment?.qr_payload) {
      return;
    }

    const dataUrl = qrDataUrl || (await createQrDataUrl(payment.qr_payload));
    downloadDataUrl(dataUrl, vnpayQrFileName(invoice));
  }

  const canCreatePayment = invoice?.payment_status !== "paid";

  return (
    <Card>
      <CardHeader>
        <CardTitle>QR thanh toán VNPay</CardTitle>
      </CardHeader>
      <CardContent className="grid gap-5">
        <div className="rounded-2xl border border-blue-100 bg-gradient-to-br from-blue-50 to-white p-4 text-center">
          {qrDataUrl ? (
            <img
              alt={`QR VNPay ${invoice?.invoice_number ?? ""}`}
              className="mx-auto h-60 w-60 rounded-xl bg-white p-3 shadow-sm"
              src={qrDataUrl}
            />
          ) : (
            <div className="mx-auto flex h-60 w-60 items-center justify-center rounded-xl bg-white text-blue-600 shadow-sm">
              <QrCodeIcon className="h-12 w-12" />
            </div>
          )}
        </div>

        <div className="grid gap-3 rounded-2xl bg-slate-50 p-4">
          <div className="flex items-center justify-between gap-4">
            <span className="text-sm text-slate-500">Số tiền</span>
            <span className="text-sm font-semibold text-slate-950">
              {formatMoney(payment?.amount ?? invoice?.total_amount)}
            </span>
          </div>
          {payment?.expires_at ? (
            <div className="flex items-center justify-between gap-4">
              <span className="text-sm text-slate-500">Hết hạn</span>
              <span className="text-sm font-medium text-slate-900">{formatDate(payment.expires_at)}</span>
            </div>
          ) : null}
        </div>

        {payment?.payment_url ? (
          <p className="break-all rounded-xl bg-slate-50 p-3 text-xs leading-5 text-slate-500">
            {payment.payment_url}
          </p>
        ) : null}

        {error ? (
          <p className="rounded-xl bg-red-50 px-3 py-2 text-sm text-red-700">{error}</p>
        ) : null}

        <div className="grid gap-2 sm:grid-cols-2">
          <Button disabled={!canCreatePayment || isLoading} onClick={handleCreatePayment} variant="primary">
            <RefreshIcon />
            {payment ? "Tạo lại QR" : isLoading ? "Đang tạo..." : "Tạo QR VNPay"}
          </Button>
          <Button disabled={!payment?.qr_payload} onClick={handleDownload} variant="secondary">
            <DownloadIcon />
            Tải QR
          </Button>
          <Button disabled={!payment?.payment_url} onClick={handleCopy} variant="outline">
            <CopyIcon />
            {copied ? "Đã sao chép" : "Sao chép link"}
          </Button>
          <a
            className={`inline-flex h-10 items-center justify-center gap-2 rounded-xl border border-slate-200 bg-white px-4 text-sm font-medium text-slate-700 shadow-sm transition duration-200 hover:-translate-y-0.5 hover:border-blue-200 hover:bg-blue-50 hover:text-blue-700 active:translate-y-0 active:scale-[0.98] ${
              payment?.payment_url ? "" : "pointer-events-none opacity-50"
            }`}
            href={payment?.payment_url || undefined}
            rel="noreferrer"
            target="_blank"
          >
            <ExternalLinkIcon />
            Mở VNPay
          </a>
        </div>

        <p className="text-xs leading-5 text-slate-500">
          QR này chứa link thanh toán VNPay đã ký cho đúng hóa đơn và số tiền. Khi VNPay trả về giao dịch
          thành công, hệ thống sẽ cập nhật hóa đơn thành đã thanh toán.
        </p>
      </CardContent>
    </Card>
  );
}
