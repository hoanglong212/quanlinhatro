import { formatMoney, formatNumber, formatStatus } from "../lib/formatters";
import { Card, CardContent, CardHeader, CardTitle } from "./ui/card";

export function InvoiceItemsList({ invoice }) {
  const items = invoice?.items ?? [];

  return (
    <Card>
      <CardHeader>
        <CardTitle>Chi tiết khoản tính</CardTitle>
      </CardHeader>
      <CardContent className="pt-4">
        <div className="divide-y divide-slate-100">
          {items.map((item) => (
            <div className="grid gap-3 py-4 sm:grid-cols-[1fr_auto]" key={item.id}>
              <div>
                <p className="font-semibold text-slate-950">{item.description}</p>
                <p className="mt-1 text-sm text-slate-500">
                  {formatStatus(item.item_type)} / {formatNumber(item.quantity)} {item.unit || "đơn vị"} x{" "}
                  {formatMoney(item.unit_price)}
                </p>
              </div>
              <p className="font-semibold text-slate-950">{formatMoney(item.line_total)}</p>
            </div>
          ))}
        </div>
      </CardContent>
    </Card>
  );
}
