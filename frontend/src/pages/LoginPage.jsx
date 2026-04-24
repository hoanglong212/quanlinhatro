import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";

import { AuthForm } from "../components/AuthForm";
import { AuthLayout } from "../components/AuthLayout";
import { useAuth } from "../context/AuthContext";

export default function LoginPage() {
  const navigate = useNavigate();
  const { login, isSubmitting } = useAuth();
  const [error, setError] = useState("");

  async function handleLogin(values) {
    setError("");
    try {
      await login(values);
      navigate("/", { replace: true });
    } catch (requestError) {
      setError(requestError.message);
    }
  }

  return (
    <AuthLayout
      eyebrow="Chào mừng trở lại"
      title="Đăng nhập TroLy"
      description="Quản lý phòng, hợp đồng, chỉ số điện nước, hóa đơn và thanh toán trong một không gian gọn gàng."
      footer={
        <p className="text-sm text-slate-500">
          Chưa có tài khoản?{" "}
          <Link className="font-medium text-blue-700 hover:text-blue-800" to="/register">
            Tạo tài khoản
          </Link>
        </p>
      }
    >
      <AuthForm error={error} isSubmitting={isSubmitting} mode="login" onSubmit={handleLogin} />
    </AuthLayout>
  );
}
