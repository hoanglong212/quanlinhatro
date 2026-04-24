import { useEffect, useMemo, useState } from "react";

import {
  createMaintenanceNote,
  deleteMaintenanceNote,
  listMaintenanceNotes,
  updateMaintenanceNote,
} from "../../api/maintenanceNotes";
import { listRooms } from "../../api/rooms";
import { ConfirmDialog } from "../../components/ConfirmDialog";
import { DataTable } from "../../components/DataTable";
import { EmptyState } from "../../components/EmptyState";
import { ErrorBanner } from "../../components/ErrorBanner";
import { FormField } from "../../components/FormField";
import { EditIcon, PlusIcon, SearchIcon, TrashIcon, WrenchIcon } from "../../components/Icons";
import { LoadingSkeleton } from "../../components/LoadingSkeleton";
import { ModalForm } from "../../components/ModalForm";
import { PageHeader } from "../../components/PageHeader";
import { StatCard } from "../../components/StatCard";
import { Button } from "../../components/ui/button";
import { Card } from "../../components/ui/card";
import { useAuth } from "../../context/AuthContext";
import { compactPayload, readForm } from "../../lib/forms";
import { formatDate, formatMoney, getCurrentMonth, getTodayDate } from "../../lib/formatters";

const blankNote = {
  room_id: "",
  note_date: getTodayDate(),
  title: "",
  amount: "0",
  items: "",
  note: "",
};

export function MaintenanceNotesPage() {
  const { token } = useAuth();
  const [notes, setNotes] = useState([]);
  const [rooms, setRooms] = useState([]);
  const [search, setSearch] = useState("");
  const [roomFilter, setRoomFilter] = useState("");
  const [editingNote, setEditingNote] = useState(null);
  const [deletingNote, setDeletingNote] = useState(null);
  const [isLoading, setIsLoading] = useState(true);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState("");

  async function loadData() {
    setIsLoading(true);
    setError("");
    try {
      const [noteRows, roomRows] = await Promise.all([listMaintenanceNotes(token), listRooms(token)]);
      setNotes(noteRows);
      setRooms(roomRows);
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setIsLoading(false);
    }
  }

  useEffect(() => {
    loadData();
  }, [token]);

  const roomOptions = [
    { label: "Chọn phòng", value: "" },
    ...rooms.map((room) => ({ label: room.name, value: room.id })),
  ];

  const filteredNotes = useMemo(() => {
    const query = search.trim().toLowerCase();
    return notes.filter((note) => {
      const matchesRoom = !roomFilter || String(note.room_id) === roomFilter;
      const content = `${note.room_name} ${note.title} ${note.items ?? ""} ${note.note ?? ""}`.toLowerCase();
      const matchesSearch = !query || content.includes(query);
      return matchesRoom && matchesSearch;
    });
  }, [notes, roomFilter, search]);

  const stats = useMemo(() => {
    const totalAmount = notes.reduce((sum, note) => sum + Number(note.amount ?? 0), 0);
    const currentMonthCount = notes.filter((note) => note.note_date?.slice(0, 7) === getCurrentMonth()).length;
    const affectedRooms = new Set(notes.map((note) => note.room_id)).size;

    return { affectedRooms, currentMonthCount, totalAmount };
  }, [notes]);

  async function handleSubmit(event) {
    event.preventDefault();
    setIsSubmitting(true);
    setError("");

    const values = readForm(event);
    const payload = compactPayload({
      room_id: values.room_id ? Number(values.room_id) : "",
      note_date: values.note_date,
      title: values.title,
      amount: values.amount || "0",
      items: values.items,
      note: values.note,
    });

    try {
      if (editingNote?.id) {
        await updateMaintenanceNote(editingNote.id, payload, token);
      } else {
        await createMaintenanceNote(payload, token);
      }
      setEditingNote(null);
      await loadData();
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setIsSubmitting(false);
    }
  }

  async function handleDelete() {
    if (!deletingNote) {
      return;
    }
    setIsSubmitting(true);
    setError("");
    try {
      await deleteMaintenanceNote(deletingNote.id, token);
      setDeletingNote(null);
      await loadData();
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setIsSubmitting(false);
    }
  }

  const formValues = editingNote ?? blankNote;
  const columns = [
    {
      key: "room",
      header: "Phòng",
      render: (note) => (
        <div>
          <p className="font-semibold text-slate-950">{note.room_name}</p>
          <p className="mt-1 text-xs text-slate-500">{formatDate(note.note_date)}</p>
        </div>
      ),
    },
    {
      key: "title",
      header: "Sự việc",
      render: (note) => (
        <div>
          <p className="font-medium text-slate-800">{note.title}</p>
          <p className="mt-1 text-xs text-slate-500">{note.note || "Chưa có ghi chú thêm"}</p>
        </div>
      ),
    },
    {
      key: "items",
      header: "Đã mua/sửa",
      render: (note) => note.items || "Chưa nhập",
    },
    {
      key: "amount",
      header: "Chi phí",
      render: (note) => <span className="font-semibold text-slate-950">{formatMoney(note.amount)}</span>,
    },
    {
      key: "actions",
      header: "Thao tác",
      cellClassName: "text-right",
      className: "text-right",
      render: (note) => (
        <div className="flex justify-end gap-2">
          <Button onClick={() => setEditingNote(note)} size="sm" variant="outline">
            <EditIcon />
            Sửa
          </Button>
          <Button onClick={() => setDeletingNote(note)} size="sm" variant="dangerGhost">
            <TrashIcon />
            Xóa
          </Button>
        </div>
      ),
    },
  ];

  return (
    <>
      <PageHeader
        action={{ label: "Thêm ghi chú", icon: <PlusIcon />, onClick: () => setEditingNote(blankNote) }}
        description="Ghi lại sự cố, vật tư đã mua và chi phí sửa chữa theo từng phòng."
        title="Ghi chú sửa chữa"
      />

      <section className="mb-6 grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
        <StatCard
          helper="Tổng chi phí đã ghi nhận"
          icon={<WrenchIcon />}
          label="Chi phí sửa chữa"
          value={formatMoney(stats.totalAmount)}
        />
        <StatCard
          helper="Ghi chú phát sinh trong tháng này"
          icon={<WrenchIcon />}
          label="Tháng này"
          tone="yellow"
          value={stats.currentMonthCount}
        />
        <StatCard
          helper="Số phòng có ghi chú"
          icon={<WrenchIcon />}
          label="Phòng liên quan"
          tone="green"
          value={stats.affectedRooms}
        />
      </section>

      <Card className="mb-6 p-4">
        <div className="grid gap-3 lg:grid-cols-[1fr_220px]">
          <div className="relative">
            <SearchIcon className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400" />
            <input
              className="h-11 w-full rounded-xl border border-slate-200 bg-white pl-9 pr-3 text-sm outline-none transition focus:border-blue-500 focus:ring-4 focus:ring-blue-600/10"
              onChange={(event) => setSearch(event.target.value)}
              placeholder="Tìm theo phòng, sự việc, vật tư..."
              value={search}
            />
          </div>
          <select
            className="h-11 rounded-xl border border-slate-200 bg-white px-3 text-sm outline-none transition focus:border-blue-500 focus:ring-4 focus:ring-blue-600/10"
            onChange={(event) => setRoomFilter(event.target.value)}
            value={roomFilter}
          >
            <option value="">Tất cả phòng</option>
            {rooms.map((room) => (
              <option key={room.id} value={room.id}>
                {room.name}
              </option>
            ))}
          </select>
        </div>
      </Card>

      <ErrorBanner message={error} title="Không thể lưu ghi chú" />

      {isLoading ? (
        <LoadingSkeleton />
      ) : (
        <DataTable
          columns={columns}
          description="Theo dõi các khoản chi như sửa máy lạnh, thay bóng đèn, mua vật tư hoặc bảo trì phòng."
          empty={
            <EmptyState
              action={{ label: "Thêm ghi chú", icon: <PlusIcon />, onClick: () => setEditingNote(blankNote) }}
              description="Thêm ghi chú đầu tiên để theo dõi chi phí sửa chữa theo phòng."
              title="Chưa có ghi chú"
            />
          }
          rows={filteredNotes}
          title="Danh sách ghi chú"
        />
      )}

      <ModalForm
        error={error}
        isOpen={Boolean(editingNote)}
        isSubmitting={isSubmitting}
        onClose={() => setEditingNote(null)}
        onSubmit={handleSubmit}
        submitLabel={editingNote?.id ? "Cập nhật ghi chú" : "Tạo ghi chú"}
        title={editingNote?.id ? "Sửa ghi chú" : "Thêm ghi chú"}
      >
        <div className="grid gap-4 sm:grid-cols-2">
          <FormField
            as="select"
            defaultValue={formValues.room_id}
            label="Phòng"
            name="room_id"
            options={roomOptions}
            required
          />
          <FormField defaultValue={formValues.note_date} label="Ngày phát sinh" name="note_date" required type="date" />
          <FormField defaultValue={formValues.title} label="Tiêu đề" name="title" required />
          <FormField defaultValue={formValues.amount ?? "0"} label="Chi phí" name="amount" type="number" />
        </div>
        <FormField
          as="textarea"
          defaultValue={formValues.items ?? ""}
          label="Đã mua/sửa những gì"
          name="items"
        />
        <FormField as="textarea" defaultValue={formValues.note ?? ""} label="Ghi chú thêm" name="note" />
      </ModalForm>

      <ConfirmDialog
        description={`Xóa ghi chú "${deletingNote?.title}"? Thao tác này không thể hoàn tác.`}
        isOpen={Boolean(deletingNote)}
        isSubmitting={isSubmitting}
        onClose={() => setDeletingNote(null)}
        onConfirm={handleDelete}
        title="Xóa ghi chú"
      />
    </>
  );
}
