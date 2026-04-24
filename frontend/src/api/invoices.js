import { request } from "./client";

export function listInvoices(token) {
  return request({ url: "/invoices", method: "GET", token });
}

export function getInvoice(invoiceId, token) {
  return request({ url: `/invoices/${invoiceId}`, method: "GET", token });
}

export function generateInvoice(payload, token) {
  return request({ url: "/invoices/generate", method: "POST", data: payload, token });
}

export function getPublicInvoice(publicToken) {
  return request({ url: `/invoices/public/${publicToken}`, method: "GET" });
}

export function confirmInvoicePayment(invoiceId, token) {
  return request({ url: `/invoices/${invoiceId}/confirm-payment`, method: "POST", token });
}

export function markInvoicePaid(invoiceId, token) {
  return request({ url: `/invoices/${invoiceId}/mark-paid`, method: "POST", token });
}

export function markPublicInvoicePaid(publicToken) {
  return request({ url: `/invoices/public/${publicToken}/mark-paid`, method: "POST" });
}

export function createInvoiceVnpayPayment(invoiceId, token) {
  return request({ url: `/invoices/${invoiceId}/vnpay-payment`, method: "POST", token });
}

export function createPublicInvoiceVnpayPayment(publicToken) {
  return request({ url: `/invoices/public/${publicToken}/vnpay-payment`, method: "POST" });
}
