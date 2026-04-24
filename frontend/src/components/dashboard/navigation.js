import {
  BuildingIcon,
  FileTextIcon,
  GaugeIcon,
  LayoutGridIcon,
  ReceiptIcon,
  WrenchIcon,
} from "../Icons";

export const dashboardNavItems = [
  {
    description: "Theo dõi doanh thu, tỷ lệ thanh toán và hoạt động vận hành trong tháng.",
    Icon: LayoutGridIcon,
    label: "Tổng quan",
    to: "/",
  },
  {
    description: "Quản lý danh sách phòng, đơn giá mặc định và trạng thái khai thác.",
    Icon: BuildingIcon,
    label: "Phòng",
    to: "/rooms",
  },
  {
    description: "Theo dõi hợp đồng thuê, người thuê và điều khoản tính tiền.",
    Icon: FileTextIcon,
    label: "Hợp đồng",
    to: "/contracts",
  },
  {
    description: "Cập nhật chỉ số điện nước để tính tiền chính xác theo từng tháng.",
    Icon: GaugeIcon,
    label: "Chỉ số điện nước",
    to: "/meter-readings",
  },
  {
    description: "Tạo hóa đơn, chia sẻ liên kết thanh toán và kiểm soát công nợ.",
    Icon: ReceiptIcon,
    label: "Hóa đơn",
    to: "/invoices",
  },
  {
    description: "Lưu các ghi chú vận hành, sửa chữa và việc cần theo dõi.",
    Icon: WrenchIcon,
    label: "Ghi chú",
    to: "/maintenance-notes",
  },
];

export function getActiveDashboardItem(pathname) {
  return (
    dashboardNavItems.find((item) =>
      item.to === "/" ? pathname === "/" : pathname.startsWith(item.to),
    ) ?? dashboardNavItems[0]
  );
}
