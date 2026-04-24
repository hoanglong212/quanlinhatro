const moneyFormatter = new Intl.NumberFormat("vi-VN", {
  style: "currency",
  currency: "VND",
  maximumFractionDigits: 0,
});

const numberFormatter = new Intl.NumberFormat("vi-VN");

export function getCurrentMonth() {
  const now = new Date();
  return `${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, "0")}`;
}

export function getTodayDate() {
  const now = new Date();
  return `${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, "0")}-${String(now.getDate()).padStart(2, "0")}`;
}

export function formatMoney(value) {
  const amount = Number(value ?? 0);
  return moneyFormatter.format(Number.isFinite(amount) ? amount : 0);
}

export function formatNumber(value) {
  const amount = Number(value ?? 0);
  return numberFormatter.format(Number.isFinite(amount) ? amount : 0);
}

export function formatMonthLabel(month) {
  if (!/^\d{4}-\d{2}$/.test(month ?? "")) {
    return month;
  }

  const [year, monthNumber] = month.split("-").map(Number);
  return new Intl.DateTimeFormat("vi-VN", {
    month: "long",
    year: "numeric",
  }).format(new Date(year, monthNumber - 1, 1));
}

export function formatDate(value) {
  if (!value) {
    return "Chưa có ngày";
  }

  return new Intl.DateTimeFormat("vi-VN", {
    day: "numeric",
    month: "short",
    year: "numeric",
  }).format(new Date(value));
}

export function formatStatus(status) {
  const labels = {
    active: "Đang hiệu lực",
    cancelled: "Đã hủy",
    electricity: "Điện",
    ended: "Đã kết thúc",
    other: "Khác",
    paid: "Đã thanh toán",
    pending: "Chờ xử lý",
    pending_confirmation: "Chờ xác nhận",
    room_rent: "Tiền phòng",
    unpaid: "Chưa thanh toán",
    water: "Nước",
  };

  return labels[status] ?? status;
}

export function getInitials(name, email) {
  const source = name || email || "TroLy";
  const words = source.trim().split(/\s+/).filter(Boolean);

  if (words.length >= 2) {
    return `${words[0][0]}${words[1][0]}`.toUpperCase();
  }

  return source.slice(0, 2).toUpperCase();
}
