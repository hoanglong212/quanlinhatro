import { formatDate, formatMoney } from "../../lib/formatters";
import { ExternalLinkIcon } from "../Icons";
import { Button } from "../ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "../ui/card";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "../ui/table";
import { StatusBadge } from "../StatusBadge";

export function InvoiceTable({ invoices }) {
  const recentInvoices = invoices.slice(0, 10);

  return (
    <Card>
      <CardHeader>
        <div>
          <CardTitle>Hóa đơn gần đây</CardTitle>
          <CardDescription>Hiển thị 10 hóa đơn mới nhất theo tháng đang chọn.</CardDescription>
        </div>
      </CardHeader>
      <CardContent className="pt-4">
        {recentInvoices.length === 0 ? (
          <div className="rounded-2xl border border-dashed border-slate-200 bg-slate-50 px-6 py-10 text-center">
            <p className="text-sm font-medium text-slate-700">Chưa có hóa đơn trong tháng này</p>
            <p className="mt-1 text-sm text-slate-500">Hóa đơn sau khi tạo sẽ hiển thị tại đây.</p>
          </div>
        ) : (
          <Table>
            <TableHeader>
              <TableRow className="hover:bg-transparent">
                <TableHead>Phòng</TableHead>
                <TableHead>Khách thuê</TableHead>
                <TableHead>Số tiền</TableHead>
                <TableHead>Trạng thái</TableHead>
                <TableHead className="text-right">Thao tác</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {recentInvoices.map((invoice) => (
                <TableRow key={invoice.id}>
                  <TableCell>
                    <div>
                      <p className="font-semibold text-slate-950">
                        {invoice.room_name_snapshot || `Phòng #${invoice.room_id}`}
                      </p>
                      <p className="mt-1 text-xs text-slate-500">
                        Hạn {formatDate(invoice.due_date)}
                      </p>
                    </div>
                  </TableCell>
                  <TableCell>
                    <p className="font-medium text-slate-800">
                      {invoice.tenant_name_snapshot || "Khách thuê"}
                    </p>
                    <p className="mt-1 text-xs text-slate-500">
                      {invoice.tenant_phone_snapshot || invoice.tenant_email_snapshot || "Chưa có liên hệ"}
                    </p>
                  </TableCell>
                  <TableCell className="font-semibold text-slate-950">
                    {formatMoney(invoice.total_amount)}
                  </TableCell>
                  <TableCell>
                    <StatusBadge status={invoice.payment_status} />
                  </TableCell>
                  <TableCell className="text-right">
                    <Button
                      disabled={!invoice.public_token}
                      onClick={() =>
                        window.open(`/public/invoices/${invoice.public_token}`, "_blank")
                      }
                      size="sm"
                      variant="ghost"
                    >
                      <ExternalLinkIcon />
                      Mở
                    </Button>
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        )}
      </CardContent>
    </Card>
  );
}
