export function buildPublicInvoiceUrl(publicToken) {
  const baseUrl = (import.meta.env.VITE_PUBLIC_APP_URL || window.location.origin).replace(/\/$/, "");
  return `${baseUrl}/public/invoices/${publicToken}`;
}

export function invoiceQrFileName(invoice) {
  const source = invoice?.invoice_number || `hoa-don-${invoice?.id ?? "troly"}`;
  const safeSource = String(source)
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .replace(/[^a-zA-Z0-9_-]+/g, "-")
    .replace(/^-+|-+$/g, "")
    .toLowerCase();
  return `qr-${safeSource || "hoa-don"}.png`;
}
