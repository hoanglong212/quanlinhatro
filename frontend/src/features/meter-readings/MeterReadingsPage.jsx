import { useEffect, useMemo, useRef, useState } from "react";

import {
  createMeterReading,
  deleteMeterReading,
  listMeterReadings,
  updateMeterReading,
} from "../../api/meterReadings";
import { listRooms } from "../../api/rooms";
import { ConfirmDialog } from "../../components/ConfirmDialog";
import { DataTable } from "../../components/DataTable";
import { EmptyState } from "../../components/EmptyState";
import { ErrorBanner } from "../../components/ErrorBanner";
import { FormField } from "../../components/FormField";
import { EditIcon, GaugeIcon, PlusIcon, SearchIcon, SparkIcon, TrashIcon } from "../../components/Icons";
import { LoadingSkeleton } from "../../components/LoadingSkeleton";
import { ModalForm } from "../../components/ModalForm";
import { PageHeader } from "../../components/PageHeader";
import { StatCard } from "../../components/StatCard";
import { Button } from "../../components/ui/button";
import { Card } from "../../components/ui/card";
import { useAuth } from "../../context/AuthContext";
import { compactPayload } from "../../lib/forms";
import { getCurrentMonth } from "../../lib/formatters";

const blankReading = {
  room_id: "",
  month: getCurrentMonth(),
  previous_electric: "",
  current_electric: "",
  previous_water: "",
  current_water: "",
  note: "",
};

export function MeterReadingsPage() {
  const { token } = useAuth();
  const [readings, setReadings] = useState([]);
  const [rooms, setRooms] = useState([]);
  const [roomFilter, setRoomFilter] = useState("");
  const [monthFilter, setMonthFilter] = useState("");
  const [search, setSearch] = useState("");
  const [editingReading, setEditingReading] = useState(null);
  const [deletingReading, setDeletingReading] = useState(null);
  const [formValues, setFormValues] = useState(blankReading);
  const autofillSourceRef = useRef("");
  const [isLoading, setIsLoading] = useState(true);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState("");

  async function loadData() {
    setIsLoading(true);
    setError("");
    try {
      const [readingRows, roomRows] = await Promise.all([listMeterReadings(token), listRooms(token)]);
      setReadings(readingRows);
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

  useEffect(() => {
    if (!editingReading) {
      autofillSourceRef.current = "";
      setFormValues(blankReading);
      return;
    }
    autofillSourceRef.current = "";
    setFormValues({
      ...blankReading,
      ...editingReading,
      room_id: editingReading.room_id ?? "",
      month: editingReading.month ?? getCurrentMonth(),
      previous_electric: editingReading.previous_electric ?? "",
      current_electric: editingReading.current_electric ?? "",
      previous_water: editingReading.previous_water ?? "",
      current_water: editingReading.current_water ?? "",
      note: editingReading.note ?? "",
    });
  }, [editingReading]);

  const roomNameById = useMemo(
    () => Object.fromEntries(rooms.map((room) => [room.id, room.name])),
    [rooms],
  );

  const filteredReadings = useMemo(() => {
    const query = search.trim().toLowerCase();
    return readings.filter((reading) => {
      if (roomFilter && String(reading.room_id) !== roomFilter) {
        return false;
      }
      if (monthFilter && reading.month !== monthFilter) {
        return false;
      }
      if (!query) {
        return true;
      }
      const roomName = roomNameById[reading.room_id] || `phong #${reading.room_id}`;
      return roomName.toLowerCase().includes(query) || String(reading.note || "").toLowerCase().includes(query);
    });
  }, [monthFilter, readings, roomFilter, roomNameById, search]);

  const readingStats = useMemo(() => {
    const currentMonth = getCurrentMonth();
    const currentMonthCount = readings.filter((reading) => reading.month === currentMonth).length;
    const roomCount = new Set(readings.map((reading) => reading.room_id)).size;

    return { currentMonth, currentMonthCount, roomCount };
  }, [readings]);

  useEffect(() => {
    if (!editingReading || editingReading.id) {
      return;
    }
    if (!formValues.room_id || !/^\d{4}-(0[1-9]|1[0-2])$/.test(formValues.month || "")) {
      return;
    }
    const triggerKey = `${formValues.room_id}|${formValues.month}`;
    if (autofillSourceRef.current === triggerKey) {
      return;
    }
    autofillSourceRef.current = triggerKey;

    const toMonthKey = (month) => {
      const [year, monthNumber] = month.split("-").map(Number);
      return year * 100 + monthNumber;
    };
    const targetMonthKey = toMonthKey(formValues.month);
    const latestPreviousReading = readings
      .filter(
        (reading) =>
          Number(reading.room_id) === Number(formValues.room_id) &&
          /^\d{4}-(0[1-9]|1[0-2])$/.test(reading.month || "") &&
          toMonthKey(reading.month) < targetMonthKey,
      )
      .sort((a, b) => toMonthKey(b.month) - toMonthKey(a.month) || b.id - a.id)[0];

    setFormValues((prev) => ({
      ...prev,
      previous_electric: latestPreviousReading?.current_electric ?? "",
      previous_water: latestPreviousReading?.current_water ?? "",
    }));
  }, [editingReading, formValues.month, formValues.room_id, readings]);

  function handleFormFieldChange(event) {
    const { name, value } = event.target;
    setFormValues((prev) => ({ ...prev, [name]: value }));
  }

  async function handleSubmit(event) {
    event.preventDefault();
    setIsSubmitting(true);
    setError("");

    const payload = compactPayload({
      room_id: formValues.room_id ? Number(formValues.room_id) : "",
      month: formValues.month,
      previous_electric: formValues.previous_electric,
      current_electric: formValues.current_electric,
      previous_water: formValues.previous_water,
      current_water: formValues.current_water,
      note: formValues.note,
    });

    try {
      if (editingReading?.id) {
        const { room_id: _roomId, ...updatePayload } = payload;
        await updateMeterReading(editingReading.id, updatePayload, token);
      } else {
        await createMeterReading(payload, token);
      }
      setEditingReading(null);
      await loadData();
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setIsSubmitting(false);
    }
  }

  async function handleDelete() {
    if (!deletingReading) {
      return;
    }
    setIsSubmitting(true);
    setError("");
    try {
      await deleteMeterReading(deletingReading.id, token);
      setDeletingReading(null);
      await loadData();
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setIsSubmitting(false);
    }
  }

  const roomOptions = [
    { label: "Chọn phòng", value: "" },
    ...rooms.map((room) => ({ label: room.name, value: room.id })),
  ];

  const columns = [
    {
      key: "room",
      header: "Phòng",
      render: (reading) => (
        <div>
          <p className="font-semibold text-slate-950">
            {roomNameById[reading.room_id] || `Phòng #${reading.room_id}`}
          </p>
          <p className="mt-1 text-xs text-slate-500">{reading.month}</p>
        </div>
      ),
    },
    {
      key: "electric",
      header: "Điện",
      render: (reading) => `${reading.previous_electric} -> ${reading.current_electric}`,
    },
    {
      key: "water",
      header: "Nước",
      render: (reading) => `${reading.previous_water} -> ${reading.current_water}`,
    },
    {
      key: "note",
      header: "Ghi chú",
      render: (reading) => reading.note || "Chưa có ghi chú",
    },
    {
      key: "actions",
      header: "Thao tác",
      cellClassName: "text-right",
      className: "text-right",
      render: (reading) => (
        <div className="flex justify-end gap-2">
          <Button onClick={() => setEditingReading(reading)} size="sm" variant="outline">
            <EditIcon />
            Sửa
          </Button>
          <Button onClick={() => setDeletingReading(reading)} size="sm" variant="dangerGhost">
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
        action={{
          label: "Thêm chỉ số",
          icon: <PlusIcon />,
          onClick: () => setEditingReading({ ...blankReading }),
        }}
        description="Ghi nhận chỉ số điện và nước của từng phòng theo tháng tính tiền."
        title="Chỉ số điện nước"
      />

      <section className="mb-6 grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
        <StatCard icon={<GaugeIcon />} label="Tổng chỉ số" value={readings.length} helper="Tất cả các tháng" />
        <StatCard
          helper={`Đã nhập trong ${readingStats.currentMonth}`}
          icon={<SparkIcon />}
          label="Tháng hiện tại"
          tone="green"
          value={readingStats.currentMonthCount}
        />
        <StatCard
          helper="Phòng đã có ít nhất một chỉ số"
          icon={<GaugeIcon />}
          label="Phòng đã ghi nhận"
          tone="slate"
          value={readingStats.roomCount}
        />
      </section>

      <Card className="mb-6 p-4">
        <div className="grid gap-3 lg:grid-cols-[auto_auto_1fr]">
          <label className="inline-flex flex-col gap-2">
            <span className="text-sm font-medium text-slate-600">Lọc phòng</span>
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
          </label>
          <label className="inline-flex flex-col gap-2">
            <span className="text-sm font-medium text-slate-600">Lọc tháng</span>
            <input
              className="h-11 rounded-xl border border-slate-200 bg-white px-3 text-sm outline-none transition focus:border-blue-500 focus:ring-4 focus:ring-blue-600/10"
              onChange={(event) => setMonthFilter(event.target.value)}
              type="month"
              value={monthFilter}
            />
          </label>
          <label className="inline-flex flex-col gap-2">
            <span className="text-sm font-medium text-slate-600">Tìm nhanh</span>
            <div className="relative">
              <SearchIcon className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400" />
              <input
                className="h-11 w-full rounded-xl border border-slate-200 bg-white pl-9 pr-3 text-sm outline-none transition focus:border-blue-500 focus:ring-4 focus:ring-blue-600/10"
                onChange={(event) => setSearch(event.target.value)}
                placeholder="Tìm theo phòng hoặc ghi chú..."
                value={search}
              />
            </div>
          </label>
        </div>
      </Card>

      <ErrorBanner message={error} title="Không thể lưu chỉ số điện nước" />

      {isLoading ? (
        <LoadingSkeleton />
      ) : (
        <DataTable
          columns={columns}
          description="Chỉ số dùng để tính tiền điện và nước trên hóa đơn."
          empty={
            <EmptyState
              action={{ label: "Tạo chỉ số", icon: <PlusIcon />, onClick: () => setEditingReading({ ...blankReading }) }}
              description="Thêm chỉ số trước khi lập hóa đơn tháng."
              title="Chưa có chỉ số"
            />
          }
          rows={filteredReadings}
          title="Lịch sử chỉ số"
        />
      )}

      <ModalForm
        error={error}
        isOpen={Boolean(editingReading)}
        isSubmitting={isSubmitting}
        onClose={() => setEditingReading(null)}
        onSubmit={handleSubmit}
        submitLabel={editingReading?.id ? "Cập nhật chỉ số" : "Tạo chỉ số"}
        title={editingReading?.id ? "Sửa chỉ số điện nước" : "Tạo chỉ số điện nước"}
      >
        <div className="grid gap-4 sm:grid-cols-2">
          <FormField
            as="select"
            onChange={handleFormFieldChange}
            value={formValues.room_id}
            disabled={Boolean(editingReading?.id)}
            label="Phòng"
            name="room_id"
            options={roomOptions}
            required
          />
          <FormField
            label="Tháng"
            name="month"
            onChange={handleFormFieldChange}
            required
            type="month"
            value={formValues.month}
          />
          <FormField
            onChange={handleFormFieldChange}
            label="Chỉ số điện cũ"
            name="previous_electric"
            type="number"
            value={formValues.previous_electric}
          />
          <FormField
            onChange={handleFormFieldChange}
            label="Chỉ số điện mới"
            name="current_electric"
            required
            type="number"
            value={formValues.current_electric}
          />
          <FormField
            onChange={handleFormFieldChange}
            label="Chỉ số nước cũ"
            name="previous_water"
            type="number"
            value={formValues.previous_water}
          />
          <FormField
            onChange={handleFormFieldChange}
            label="Chỉ số nước mới"
            name="current_water"
            required
            type="number"
            value={formValues.current_water}
          />
        </div>
        <FormField
          as="textarea"
          label="Ghi chú"
          name="note"
          onChange={handleFormFieldChange}
          value={formValues.note ?? ""}
        />
      </ModalForm>

      <ConfirmDialog
        description="Xóa chỉ số này? Chỉ số đã dùng để lập hóa đơn sẽ không thể xóa."
        isOpen={Boolean(deletingReading)}
        isSubmitting={isSubmitting}
        onClose={() => setDeletingReading(null)}
        onConfirm={handleDelete}
        title="Xóa chỉ số điện nước"
      />
    </>
  );
}
