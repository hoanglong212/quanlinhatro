import { useEffect, useMemo, useState } from "react";

import { createContract, deleteContract, listContracts, updateContract } from "../../api/contracts";
import { listRooms } from "../../api/rooms";
import { ConfirmDialog } from "../../components/ConfirmDialog";
import { DataTable } from "../../components/DataTable";
import { EmptyState } from "../../components/EmptyState";
import { ErrorBanner } from "../../components/ErrorBanner";
import { FormField } from "../../components/FormField";
import { EditIcon, FileTextIcon, PlusIcon, SearchIcon, SparkIcon, TrashIcon } from "../../components/Icons";
import { LoadingSkeleton } from "../../components/LoadingSkeleton";
import { ModalForm } from "../../components/ModalForm";
import { PageHeader } from "../../components/PageHeader";
import { StatCard } from "../../components/StatCard";
import { StatusBadge } from "../../components/StatusBadge";
import { Button } from "../../components/ui/button";
import { Card } from "../../components/ui/card";
import { useAuth } from "../../context/AuthContext";
import { compactPayload, readForm } from "../../lib/forms";
import { formatMoney } from "../../lib/formatters";

const blankContract = {
  room_id: "",
  tenant_name: "",
  tenant_phone: "",
  tenant_email: "",
  start_date: "",
  end_date: "",
  status: "active",
  monthly_rent: "",
  deposit_amount: "0",
  electricity_unit_price: "",
  water_unit_price: "",
  note: "",
};

export function ContractsPage() {
  const { token } = useAuth();
  const [contracts, setContracts] = useState([]);
  const [rooms, setRooms] = useState([]);
  const [editingContract, setEditingContract] = useState(null);
  const [deletingContract, setDeletingContract] = useState(null);
  const [search, setSearch] = useState("");
  const [statusFilter, setStatusFilter] = useState("");
  const [isLoading, setIsLoading] = useState(true);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState("");

  async function loadData() {
    setIsLoading(true);
    setError("");
    try {
      const [contractRows, roomRows] = await Promise.all([listContracts(token), listRooms(token)]);
      setContracts(contractRows);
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

  const roomNameById = useMemo(
    () => Object.fromEntries(rooms.map((room) => [room.id, room.name])),
    [rooms],
  );

  const contractStats = useMemo(() => {
    const activeCount = contracts.filter((contract) => contract.status === "active").length;
    const endedCount = contracts.filter((contract) => contract.status === "ended").length;
    const cancelledCount = contracts.filter((contract) => contract.status === "cancelled").length;

    return { activeCount, cancelledCount, endedCount };
  }, [contracts]);

  const filteredContracts = useMemo(() => {
    const query = search.trim().toLowerCase();
    return contracts.filter((contract) => {
      if (statusFilter && contract.status !== statusFilter) {
        return false;
      }
      if (!query) {
        return true;
      }
      const roomName = roomNameById[contract.room_id] || `Phòng #${contract.room_id}`;
      const contact = `${contract.tenant_phone || ""} ${contract.tenant_email || ""}`;
      return (
        roomName.toLowerCase().includes(query) ||
        contract.tenant_name.toLowerCase().includes(query) ||
        contact.toLowerCase().includes(query)
      );
    });
  }, [contracts, roomNameById, search, statusFilter]);

  async function handleSubmit(event) {
    event.preventDefault();
    setIsSubmitting(true);
    setError("");

    const values = readForm(event);
    const payload = compactPayload({
      room_id: values.room_id ? Number(values.room_id) : "",
      tenant_name: values.tenant_name,
      tenant_phone: values.tenant_phone,
      tenant_email: values.tenant_email,
      start_date: values.start_date,
      end_date: values.end_date,
      status: values.status,
      monthly_rent: values.monthly_rent,
      deposit_amount: values.deposit_amount || "0",
      electricity_unit_price: values.electricity_unit_price,
      water_unit_price: values.water_unit_price,
      note: values.note,
    });

    try {
      if (editingContract?.id) {
        const {
          room_id: _roomId,
          tenant_name: _tenantName,
          tenant_phone: _tenantPhone,
          tenant_email: _tenantEmail,
          ...updatePayload
        } = payload;
        await updateContract(editingContract.id, updatePayload, token);
      } else {
        await createContract(payload, token);
      }
      setEditingContract(null);
      await loadData();
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setIsSubmitting(false);
    }
  }

  async function handleDelete() {
    if (!deletingContract) {
      return;
    }
    setIsSubmitting(true);
    setError("");
    try {
      await deleteContract(deletingContract.id, token);
      setDeletingContract(null);
      await loadData();
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setIsSubmitting(false);
    }
  }

  const formValues = editingContract ?? blankContract;
  const roomOptions = [
    { label: "Chọn phòng", value: "" },
    ...rooms.map((room) => ({ label: room.name, value: room.id })),
  ];

  const columns = [
    {
      key: "room",
      header: "Phòng",
      render: (contract) => (
        <div>
          <p className="font-semibold text-slate-950">
            {roomNameById[contract.room_id] || `Phòng #${contract.room_id}`}
          </p>
          <p className="mt-1 text-xs text-slate-500">ID khách thuê {contract.tenant_id}</p>
        </div>
      ),
    },
    {
      key: "tenant",
      header: "Khách thuê",
      render: (contract) => (
        <div>
          <p className="font-medium text-slate-800">{contract.tenant_name}</p>
          <p className="mt-1 text-xs text-slate-500">{contract.tenant_phone || contract.tenant_email}</p>
        </div>
      ),
    },
    {
      key: "dates",
      header: "Thời gian",
      render: (contract) => `${contract.start_date} đến ${contract.end_date || "chưa kết thúc"}`,
    },
    {
      key: "monthly_rent",
      header: "Tiền thuê",
      render: (contract) => formatMoney(contract.monthly_rent),
    },
    {
      key: "status",
      header: "Trạng thái",
      render: (contract) => <StatusBadge status={contract.status} />,
    },
    {
      key: "actions",
      header: "Thao tác",
      cellClassName: "text-right",
      className: "text-right",
      render: (contract) => (
        <div className="flex justify-end gap-2">
          <Button onClick={() => setEditingContract(contract)} size="sm" variant="outline">
            <EditIcon />
            Sửa
          </Button>
          <Button onClick={() => setDeletingContract(contract)} size="sm" variant="dangerGhost">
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
          label: "Thêm hợp đồng",
          icon: <PlusIcon />,
          onClick: () => setEditingContract(blankContract),
        }}
        description="Liên kết khách thuê với phòng và quản lý trạng thái hợp đồng."
        title="Hợp đồng"
      />

      <section className="mb-6 grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <StatCard icon={<FileTextIcon />} label="Tổng hợp đồng" value={contracts.length} helper="Tất cả bản ghi" />
        <StatCard
          helper="Đang tính tiền"
          icon={<SparkIcon />}
          label="Đang hiệu lực"
          tone="green"
          value={contractStats.activeCount}
        />
        <StatCard
          helper="Đã hoàn tất"
          icon={<FileTextIcon />}
          label="Đã kết thúc"
          tone="slate"
          value={contractStats.endedCount}
        />
        <StatCard
          helper="Dừng trước hạn"
          icon={<FileTextIcon />}
          label="Đã hủy"
          tone="yellow"
          value={contractStats.cancelledCount}
        />
      </section>

      <Card className="mb-6 p-4">
        <div className="grid gap-3 sm:grid-cols-[1fr_auto]">
          <div className="relative">
            <SearchIcon className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400" />
            <input
              className="h-11 w-full rounded-xl border border-slate-200 bg-white pl-9 pr-3 text-sm outline-none transition focus:border-blue-500 focus:ring-4 focus:ring-blue-600/10"
              onChange={(event) => setSearch(event.target.value)}
              placeholder="Tìm theo phòng, tên khách, SĐT/email..."
              value={search}
            />
          </div>
          <select
            className="h-11 rounded-xl border border-slate-200 bg-white px-3 text-sm outline-none transition focus:border-blue-500 focus:ring-4 focus:ring-blue-600/10"
            onChange={(event) => setStatusFilter(event.target.value)}
            value={statusFilter}
          >
            <option value="">Tất cả trạng thái</option>
            <option value="active">Đang hiệu lực</option>
            <option value="ended">Đã kết thúc</option>
            <option value="cancelled">Đã hủy</option>
          </select>
        </div>
      </Card>

      <ErrorBanner message={error} title="Không thể lưu dữ liệu hợp đồng" />

      {isLoading ? (
        <LoadingSkeleton />
      ) : (
        <DataTable
          columns={columns}
          description="Các thỏa thuận thuê phòng và thông tin tính tiền theo từng khách thuê."
          empty={
            <EmptyState
              action={{ label: "Tạo hợp đồng", icon: <PlusIcon />, onClick: () => setEditingContract(blankContract) }}
              description="Tạo hợp đồng và nhập thông tin khách thuê trực tiếp trong biểu mẫu."
              title="Chưa có hợp đồng"
            />
          }
          rows={filteredContracts}
          title="Danh sách hợp đồng"
        />
      )}

      <ModalForm
        error={error}
        isOpen={Boolean(editingContract)}
        isSubmitting={isSubmitting}
        onClose={() => setEditingContract(null)}
        onSubmit={handleSubmit}
        submitLabel={editingContract?.id ? "Cập nhật hợp đồng" : "Tạo hợp đồng"}
        title={editingContract?.id ? "Sửa hợp đồng" : "Tạo hợp đồng"}
      >
        <div className="grid gap-4 sm:grid-cols-2">
          <FormField
            as="select"
            defaultValue={formValues.room_id}
            disabled={Boolean(editingContract?.id)}
            label="Phòng"
            name="room_id"
            options={roomOptions}
            required
          />
          <FormField
            defaultValue={formValues.tenant_name ?? ""}
            disabled={Boolean(editingContract?.id)}
            label="Tên khách thuê"
            name="tenant_name"
            required
          />
          <FormField
            defaultValue={formValues.tenant_phone ?? ""}
            disabled={Boolean(editingContract?.id)}
            label="Số điện thoại khách thuê"
            name="tenant_phone"
          />
          <FormField
            defaultValue={formValues.tenant_email ?? ""}
            disabled={Boolean(editingContract?.id)}
            label="Email khách thuê"
            name="tenant_email"
            type="email"
          />
          {!editingContract?.id ? (
            <p className="-mt-2 text-xs leading-5 text-slate-500 sm:col-start-2">
              Dùng email của khách thuê. Có thể để trống nếu khách thuê chưa có tài khoản.
            </p>
          ) : null}
          <FormField
            defaultValue={formValues.start_date}
            label="Ngày bắt đầu"
            name="start_date"
            required
            type="date"
          />
          <FormField defaultValue={formValues.end_date ?? ""} label="Ngày kết thúc" name="end_date" type="date" />
          <FormField
            as="select"
            defaultValue={formValues.status}
            label="Trạng thái"
            name="status"
            options={[
              { label: "Đang hiệu lực", value: "active" },
              { label: "Đã kết thúc", value: "ended" },
              { label: "Đã hủy", value: "cancelled" },
            ]}
          />
          <FormField
            defaultValue={formValues.monthly_rent}
            label="Tiền thuê tháng"
            name="monthly_rent"
            required
            type="number"
          />
          <FormField
            defaultValue={formValues.deposit_amount ?? "0"}
            label="Tiền cọc"
            name="deposit_amount"
            type="number"
          />
          <FormField
            defaultValue={formValues.electricity_unit_price}
            label="Đơn giá điện"
            name="electricity_unit_price"
            required
            type="number"
          />
          <FormField
            defaultValue={formValues.water_unit_price}
            label="Đơn giá nước"
            name="water_unit_price"
            required
            type="number"
          />
        </div>
        <FormField as="textarea" defaultValue={formValues.note ?? ""} label="Ghi chú" name="note" />
      </ModalForm>

      <ConfirmDialog
        description={`Xóa hợp đồng #${deletingContract?.id}? Chỉ có thể xóa khi chưa có dữ liệu phụ thuộc.`}
        isOpen={Boolean(deletingContract)}
        isSubmitting={isSubmitting}
        onClose={() => setDeletingContract(null)}
        onConfirm={handleDelete}
        title="Xóa hợp đồng"
      />
    </>
  );
}
