import { useEffect, useId, useMemo, useState } from "react";

import { Button } from "./ui/button";
import { Card, CardContent } from "./ui/card";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "./ui/table";

const PAGE_SIZE_OPTIONS = [10, 20, 50];

export function DataTable({ columns, description, empty, rows, title }) {
  const pageSizeSelectId = useId();
  const [page, setPage] = useState(1);
  const [pageSize, setPageSize] = useState(PAGE_SIZE_OPTIONS[0]);

  const totalPages = Math.max(1, Math.ceil(rows.length / pageSize));

  useEffect(() => {
    if (page > totalPages) {
      setPage(totalPages);
    }
  }, [page, totalPages]);

  useEffect(() => {
    setPage(1);
  }, [pageSize, rows.length]);

  const pagedRows = useMemo(() => {
    const start = (page - 1) * pageSize;
    return rows.slice(start, start + pageSize);
  }, [page, pageSize, rows]);

  const pageStart = rows.length === 0 ? 0 : (page - 1) * pageSize + 1;
  const pageEnd = Math.min(page * pageSize, rows.length);

  return (
    <Card className="overflow-hidden">
      {title || description ? (
        <div className="flex flex-col gap-1 border-b border-slate-100 bg-white px-5 py-4 sm:flex-row sm:items-end sm:justify-between">
          <div>
            {title ? <h2 className="text-base font-semibold text-slate-950">{title}</h2> : null}
            {description ? <p className="mt-1 text-sm text-slate-500">{description}</p> : null}
          </div>
          <span className="w-fit rounded-full bg-slate-100 px-2.5 py-1 text-xs font-semibold text-slate-500">
            {rows.length} bản ghi
          </span>
        </div>
      ) : null}
      <CardContent className="p-0">
        {rows.length === 0 ? (
          <div className="p-6">{empty}</div>
        ) : (
          <>
            <Table>
              <TableHeader className="sticky top-0 z-10 bg-slate-50/90 backdrop-blur">
                <TableRow className="hover:bg-transparent">
                  {columns.map((column) => (
                    <TableHead className={column.className} key={column.key}>
                      {column.header}
                    </TableHead>
                  ))}
                </TableRow>
              </TableHeader>
              <TableBody>
                {pagedRows.map((row) => (
                  <TableRow className="group" key={row.id}>
                    {columns.map((column) => (
                      <TableCell className={column.cellClassName} key={column.key}>
                        {column.render ? column.render(row) : row[column.key]}
                      </TableCell>
                    ))}
                  </TableRow>
                ))}
              </TableBody>
            </Table>
            <div className="flex flex-col gap-3 border-t border-slate-100 bg-white px-4 py-3 sm:flex-row sm:items-center sm:justify-between">
              <p className="text-xs text-slate-500">
                Hiển thị {pageStart}-{pageEnd} / {rows.length}
              </p>
              <div className="flex items-center gap-2">
                <label className="text-xs text-slate-500" htmlFor={pageSizeSelectId}>
                  Mỗi trang
                </label>
                <select
                  className="h-8 rounded-lg border border-slate-200 bg-white px-2 text-xs"
                  id={pageSizeSelectId}
                  onChange={(event) => setPageSize(Number(event.target.value))}
                  value={pageSize}
                >
                  {PAGE_SIZE_OPTIONS.map((size) => (
                    <option key={size} value={size}>
                      {size}
                    </option>
                  ))}
                </select>
                <Button disabled={page <= 1} onClick={() => setPage((current) => current - 1)} size="sm" variant="outline">
                  Trước
                </Button>
                <span className="min-w-16 text-center text-xs text-slate-600">
                  {page}/{totalPages}
                </span>
                <Button
                  disabled={page >= totalPages}
                  onClick={() => setPage((current) => current + 1)}
                  size="sm"
                  variant="outline"
                >
                  Sau
                </Button>
              </div>
            </div>
          </>
        )}
      </CardContent>
    </Card>
  );
}
