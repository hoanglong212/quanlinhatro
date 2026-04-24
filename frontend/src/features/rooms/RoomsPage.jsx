import { useEffect, useMemo, useState } from "react";

import { createRoom, deleteRoom, listRooms, updateRoom } from "../../api/rooms";
import { ConfirmDialog } from "../../components/ConfirmDialog";
import { DataTable } from "../../components/DataTable";
import { EmptyState } from "../../components/EmptyState";
import { ErrorBanner } from "../../components/ErrorBanner";
import { FormField } from "../../components/FormField";
import { EditIcon, HomeIcon, PlusIcon, SearchIcon, SparkIcon, TrashIcon } from "../../components/Icons";
import { LoadingSkeleton } from "../../components/LoadingSkeleton";
import { ModalForm } from "../../components/ModalForm";
import { PageHeader } from "../../components/PageHeader";
import { StatCard } from "../../components/StatCard";
import { Button } from "../../components/ui/button";
import { Card } from "../../components/ui/card";
import { useAuth } from "../../context/AuthContext";
import { compactPayload, readForm } from "../../lib/forms";
import { formatMoney } from "../../lib/formatters";

const blankRoom = {
  name: "",
  description: "",
  area_sqm: "",
  default_monthly_rent: "",
  default_electricity_unit_price: "",
  default_water_unit_price: "",
  is_active: "true",
};

export function RoomsPage() {
  const { token } = useAuth();
  const [rooms, setRooms] = useState([]);
  const [search, setSearch] = useState("");
  const [editingRoom, setEditingRoom] = useState(null);
  const [deletingRoom, setDeletingRoom] = useState(null);
  const [isLoading, setIsLoading] = useState(true);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState("");

  async function loadRooms() {
    setIsLoading(true);
    setError("");
    try {
      setRooms(await listRooms(token));
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setIsLoading(false);
    }
  }

  useEffect(() => {
    loadRooms();
  }, [token]);

  const filteredRooms = useMemo(() => {
    const query = search.trim().toLowerCase();
    if (!query) {
      return rooms;
    }
    return rooms.filter((room) => room.name.toLowerCase().includes(query));
  }, [rooms, search]);

  const roomStats = useMemo(() => {
    const activeCount = rooms.filter((room) => room.is_active).length;
    const averageRent =
      rooms.length > 0
        ? rooms.reduce((sum, room) => sum + Number(room.default_monthly_rent ?? 0), 0) / rooms.length
        : 0;
    const pricedCount = rooms.filter(
      (room) => room.default_electricity_unit_price && room.default_water_unit_price,
    ).length;

    return { activeCount, averageRent, pricedCount };
  }, [rooms]);

  async function handleSubmit(event) {
    event.preventDefault();
    setIsSubmitting(true);
    setError("");

    const values = readForm(event);
    const payload = compactPayload({
      name: values.name,
      description: values.description,
      area_sqm: values.area_sqm,
      default_monthly_rent: values.default_monthly_rent,
      default_electricity_unit_price: values.default_electricity_unit_price,
      default_water_unit_price: values.default_water_unit_price,
      is_active: values.is_active === "true",
    });

    try {
      if (editingRoom?.id) {
        await updateRoom(editingRoom.id, payload, token);
      } else {
        await createRoom(payload, token);
      }
      setEditingRoom(null);
      await loadRooms();
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setIsSubmitting(false);
    }
  }

  async function handleDelete() {
    if (!deletingRoom) {
      return;
    }

    setIsSubmitting(true);
    setError("");
    try {
      await deleteRoom(deletingRoom.id, token);
      setDeletingRoom(null);
      await loadRooms();
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setIsSubmitting(false);
    }
  }

  const formValues = editingRoom ?? blankRoom;

  const columns = [
    {
      key: "name",
      header: "Phòng",
      render: (room) => (
        <div>
          <p className="font-semibold text-slate-950">{room.name}</p>
          <p className="mt-1 text-xs text-slate-500">{room.description || "Chưa có mô tả"}</p>
        </div>
      ),
    },
    {
      key: "area_sqm",
      header: "Diện tích",
      render: (room) => (room.area_sqm ? `${room.area_sqm} m2` : "Chưa nhập"),
    },
    {
      key: "default_monthly_rent",
      header: "Tiền thuê",
      render: (room) => formatMoney(room.default_monthly_rent),
    },
    {
      key: "rates",
      header: "Đơn giá điện nước",
      render: (room) => (
        <span className="text-sm text-slate-600">
          Điện {formatMoney(room.default_electricity_unit_price)} / Nước{" "}
          {formatMoney(room.default_water_unit_price)}
        </span>
      ),
    },
    {
      key: "actions",
      header: "Thao tác",
      cellClassName: "text-right",
      className: "text-right",
      render: (room) => (
        <div className="flex justify-end gap-2">
          <Button onClick={() => setEditingRoom(room)} size="sm" variant="outline">
            <EditIcon />
            Sửa
          </Button>
          <Button onClick={() => setDeletingRoom(room)} size="sm" variant="dangerGhost">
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
        action={{ label: "Thêm phòng", icon: <PlusIcon />, onClick: () => setEditingRoom(blankRoom) }}
        description="Tạo và quản lý tiền thuê, diện tích, đơn giá điện nước mặc định cho từng phòng."
        title="Phòng"
      />

      <section className="mb-6 grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
        <StatCard icon={<HomeIcon />} label="Tổng số phòng" value={rooms.length} helper="Phòng đang quản lý" />
        <StatCard
          helper="Sẵn sàng tạo hợp đồng"
          icon={<SparkIcon />}
          label="Phòng hoạt động"
          tone="green"
          value={roomStats.activeCount}
        />
        <StatCard
          helper={`${roomStats.pricedCount} phòng đã có đơn giá điện nước`}
          icon={<HomeIcon />}
          label="Tiền thuê trung bình"
          tone="slate"
          value={formatMoney(roomStats.averageRent)}
        />
      </section>

      <Card className="mb-6 p-4">
        <div className="relative">
          <SearchIcon className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400" />
          <input
            className="h-11 w-full rounded-xl border border-slate-200 bg-white pl-9 pr-3 text-sm outline-none transition focus:border-blue-500 focus:ring-4 focus:ring-blue-600/10"
            onChange={(event) => setSearch(event.target.value)}
            placeholder="Tìm phòng..."
            value={search}
          />
        </div>
      </Card>

      <ErrorBanner message={error} title="Không thể lưu dữ liệu phòng" />

      {isLoading ? (
        <LoadingSkeleton />
      ) : (
        <DataTable
          columns={columns}
          description="Danh sách phòng dùng để tạo hợp đồng, nhập chỉ số và lập hóa đơn."
          empty={
            <EmptyState
              action={{ label: "Tạo phòng", icon: <PlusIcon />, onClick: () => setEditingRoom(blankRoom) }}
              description="Thêm phòng đầu tiên trước khi tạo hợp đồng, chỉ số điện nước hoặc hóa đơn."
              title="Chưa có phòng"
            />
          }
          rows={filteredRooms}
          title="Danh sách phòng"
        />
      )}

      <ModalForm
        error={error}
        isOpen={Boolean(editingRoom)}
        isSubmitting={isSubmitting}
        onClose={() => setEditingRoom(null)}
        onSubmit={handleSubmit}
        submitLabel={editingRoom?.id ? "Cập nhật phòng" : "Tạo phòng"}
        title={editingRoom?.id ? "Sửa phòng" : "Tạo phòng"}
      >
        <div className="grid gap-4 sm:grid-cols-2">
          <FormField defaultValue={formValues.name} label="Tên phòng" name="name" required />
          <FormField defaultValue={formValues.area_sqm ?? ""} label="Diện tích m2" name="area_sqm" type="number" />
          <FormField
            defaultValue={formValues.default_monthly_rent}
            label="Tiền thuê tháng"
            name="default_monthly_rent"
            required
            type="number"
          />
          <FormField
            defaultValue={formValues.default_electricity_unit_price}
            label="Đơn giá điện"
            name="default_electricity_unit_price"
            required
            type="number"
          />
          <FormField
            defaultValue={formValues.default_water_unit_price}
            label="Đơn giá nước"
            name="default_water_unit_price"
            required
            type="number"
          />
          <FormField
            as="select"
            defaultValue={String(formValues.is_active ?? true)}
            label="Trạng thái"
            name="is_active"
            options={[
              { label: "Đang hoạt động", value: "true" },
              { label: "Ngưng hoạt động", value: "false" },
            ]}
          />
        </div>
        <FormField
          as="textarea"
          defaultValue={formValues.description ?? ""}
          label="Mô tả"
          name="description"
        />
      </ModalForm>

      <ConfirmDialog
        description={`Xóa ${deletingRoom?.name}? Chỉ có thể xóa khi phòng chưa có dữ liệu liên quan.`}
        isOpen={Boolean(deletingRoom)}
        isSubmitting={isSubmitting}
        onClose={() => setDeletingRoom(null)}
        onConfirm={handleDelete}
        title="Xóa phòng"
      />
    </>
  );
}
