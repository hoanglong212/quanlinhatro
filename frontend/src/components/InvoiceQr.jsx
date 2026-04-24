import QRCode from "qrcode";
import { useEffect, useState } from "react";

import { CopyIcon, DownloadIcon, QrCodeIcon } from "./Icons";
import { Button } from "./ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "./ui/card";

const qrOptions = {
  errorCorrectionLevel: "M",
  margin: 2,
  width: 260,
  color: {
    dark: "#0f172a",
    light: "#ffffff",
  },
};

export async function createQrDataUrl(publicUrl, width = 900) {
  return QRCode.toDataURL(publicUrl, {
    ...qrOptions,
    width,
  });
}

export function downloadDataUrl(dataUrl, fileName) {
  const link = document.createElement("a");
  link.href = dataUrl;
  link.download = fileName;
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
}

export function InvoiceQrDownloadButton({ disabled, fileName, publicUrl }) {
  const [isDownloading, setIsDownloading] = useState(false);

  async function handleDownload() {
    if (!publicUrl || disabled) {
      return;
    }

    setIsDownloading(true);
    try {
      const dataUrl = await createQrDataUrl(publicUrl);
      downloadDataUrl(dataUrl, fileName);
    } finally {
      setIsDownloading(false);
    }
  }

  return (
    <Button disabled={disabled || isDownloading} onClick={handleDownload} size="sm" variant="outline">
      <QrCodeIcon />
      {isDownloading ? "Đang tạo..." : "Tải QR"}
    </Button>
  );
}

export function InvoiceQrCard({ fileName, invoiceNumber, publicUrl, roomName, tenantName }) {
  const [qrDataUrl, setQrDataUrl] = useState("");
  const [copied, setCopied] = useState(false);

  useEffect(() => {
    let ignore = false;

    async function loadQr() {
      if (!publicUrl) {
        setQrDataUrl("");
        return;
      }

      const nextQr = await createQrDataUrl(publicUrl, 320);
      if (!ignore) {
        setQrDataUrl(nextQr);
      }
    }

    loadQr();

    return () => {
      ignore = true;
    };
  }, [publicUrl]);

  async function handleCopy() {
    await navigator.clipboard.writeText(publicUrl);
    setCopied(true);
    window.setTimeout(() => setCopied(false), 1400);
  }

  async function handleDownload() {
    const dataUrl = qrDataUrl || (await createQrDataUrl(publicUrl));
    downloadDataUrl(dataUrl, fileName);
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle>QR gửi khách thuê</CardTitle>
      </CardHeader>
      <CardContent className="grid gap-5">
        <div className="rounded-2xl border border-slate-200 bg-slate-50 p-4 text-center">
          {qrDataUrl ? (
            <img
              alt={`QR hóa đơn ${invoiceNumber}`}
              className="mx-auto h-56 w-56 rounded-xl bg-white p-3 shadow-sm"
              src={qrDataUrl}
            />
          ) : (
            <div className="mx-auto flex h-56 w-56 animate-pulse items-center justify-center rounded-xl bg-white text-slate-400">
              <QrCodeIcon className="h-10 w-10" />
            </div>
          )}
        </div>

        <div>
          <p className="text-sm font-semibold text-slate-950">{invoiceNumber}</p>
          <p className="mt-1 text-sm text-slate-500">
            {roomName} / {tenantName}
          </p>
          <p className="mt-3 break-all rounded-xl bg-slate-50 p-3 text-xs leading-5 text-slate-500">
            {publicUrl}
          </p>
        </div>

        <div className="grid gap-2 sm:grid-cols-2">
          <Button disabled={!publicUrl} onClick={handleDownload} variant="primary">
            <DownloadIcon />
            Tải QR
          </Button>
          <Button disabled={!publicUrl} onClick={handleCopy} variant="secondary">
            <CopyIcon />
            {copied ? "Đã sao chép" : "Sao chép link"}
          </Button>
        </div>

        <p className="text-xs leading-5 text-slate-500">
          Chủ trọ có thể gửi ảnh QR này cho khách thuê. Khi quét, khách sẽ mở trang hóa đơn công khai để xem và bấm
          đã thanh toán.
        </p>
      </CardContent>
    </Card>
  );
}
