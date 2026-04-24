import { formatMoney, formatNumber } from "../../lib/formatters";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "../ui/card";

const segments = [
  { key: "paid", label: "Đã thanh toán", color: "bg-green-500", amountKey: "paid_amount", countKey: "paid_count" },
  {
    key: "pending",
    label: "Chờ xác nhận",
    color: "bg-yellow-400",
    amountKey: null,
    countKey: "pending_count",
  },
  { key: "unpaid", label: "Chưa thanh toán", color: "bg-red-500", amountKey: "unpaid_amount", countKey: "unpaid_count" },
];

export function PaymentDistribution({ summary }) {
  const totalCount = Number(summary?.total_invoices ?? 0);

  return (
    <Card>
      <CardHeader>
        <div>
          <CardTitle>Phân bổ thanh toán</CardTitle>
          <CardDescription>Tỷ lệ trạng thái hóa đơn trong tháng đã chọn.</CardDescription>
        </div>
      </CardHeader>
      <CardContent>
        <div className="flex h-3 overflow-hidden rounded-full bg-slate-100">
          {segments.map((segment) => {
            const count = Number(summary?.[segment.countKey] ?? 0);
            const width = totalCount > 0 ? `${(count / totalCount) * 100}%` : "0%";

            return (
              <div
                className={segment.color}
                key={segment.key}
                style={{ width }}
                title={`${segment.label}: ${count}`}
              />
            );
          })}
        </div>

        <div className="mt-6 grid gap-3">
          {segments.map((segment) => (
            <div className="flex items-center justify-between gap-4" key={segment.key}>
              <div className="flex items-center gap-3">
                <span className={`h-2.5 w-2.5 rounded-full ${segment.color}`} />
                <span className="text-sm font-medium text-slate-700">{segment.label}</span>
              </div>
              <div className="text-right">
                <p className="text-sm font-semibold text-slate-950">
                  {formatNumber(summary?.[segment.countKey])}
                </p>
                {segment.amountKey ? (
                  <p className="text-xs text-slate-500">{formatMoney(summary?.[segment.amountKey])}</p>
                ) : null}
              </div>
            </div>
          ))}
        </div>
      </CardContent>
    </Card>
  );
}
