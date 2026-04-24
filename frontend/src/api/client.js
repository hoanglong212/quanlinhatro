import axios from "axios";

export const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "/api/v1";

export const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    "Content-Type": "application/json",
  },
});

export function authHeader(token) {
  return token ? { Authorization: `Bearer ${token}` } : {};
}

function normalizeError(error) {
  const detail = error.response?.data?.detail;
  const translations = {
    "Could not validate credentials.": "Phiên đăng nhập không hợp lệ. Vui lòng đăng nhập lại.",
    "Not enough permissions.": "Bạn không có quyền thực hiện thao tác này.",
    "Room not found.": "Không tìm thấy phòng.",
    "Room name already exists.": "Tên phòng đã tồn tại.",
    "Room cannot be deleted because it has related records.": "Không thể xóa phòng vì đã có dữ liệu liên quan.",
    "Contract not found.": "Không tìm thấy hợp đồng.",
    "Meter reading not found.": "Không tìm thấy chỉ số điện nước.",
    "Meter reading already exists for this room and month.": "Phòng này đã có chỉ số cho tháng đã chọn.",
    "Current readings must be greater than or equal to previous readings.":
      "Chỉ số hiện tại phải lớn hơn hoặc bằng chỉ số cũ.",
    "Invoice not found.": "Không tìm thấy hóa đơn.",
    "Invoice already exists for this room and month.": "Hóa đơn cho phòng và tháng này đã tồn tại.",
    "VNPay payment is not configured.": "Chưa cấu hình VNPay. Vui lòng thêm TmnCode và HashSecret.",
    "Invoice amount is invalid for VNPay payment.": "Số tiền hóa đơn không hợp lệ để thanh toán VNPay.",
    "Invalid VNPay signature.": "Chữ ký VNPay không hợp lệ.",
    "Invalid VNPay payment reference.": "Mã tham chiếu VNPay không hợp lệ.",
    "Maintenance note not found.": "Không tìm thấy ghi chú.",
    "Request failed.": "Yêu cầu thất bại.",
  };

  if (typeof detail === "string") {
    return new Error(translations[detail] ?? detail);
  }

  if (Array.isArray(detail) && detail[0]?.msg) {
    const firstError = detail[0];
    const location = Array.isArray(firstError.loc) ? firstError.loc.join(".") : "";
    return new Error(location ? `${location}: ${firstError.msg}` : firstError.msg);
  }

  if (error.response?.status === 401) {
    return new Error("Vui lòng đăng nhập để tiếp tục.");
  }

  return new Error("Yêu cầu thất bại.");
}

export async function request({ token, headers, ...config }) {
  try {
    const response = await apiClient.request({
      ...config,
      headers: {
        ...authHeader(token),
        ...(headers || {}),
      },
    });

    return response.data;
  } catch (error) {
    throw normalizeError(error);
  }
}
