import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";

import { AuthForm } from "../components/AuthForm";
import { AuthLayout } from "../components/AuthLayout";
import { useAuth } from "../context/AuthContext";

export default function RegisterPage() {
  const navigate = useNavigate();
  const { register, isSubmitting } = useAuth();
  const [error, setError] = useState("");

  async function handleRegister(values) {
    setError("");
    try {
      await register(values);
      navigate("/", { replace: true });
    } catch (requestError) {
      setError(requestError.message);
    }
  }

  return (
    <AuthLayout
      eyebrow="Tạo tài khoản"
      title="Tạo không gian quản lý"
      description="Đăng ký tài khoản chủ trọ để bắt đầu quản lý vận hành nhà trọ trên TroLy."
      footer={
        <p className="text-sm text-slate-500">
          Đã có tài khoản?{" "}
          <Link className="font-medium text-blue-700 hover:text-blue-800" to="/login">
            Đăng nhập
          </Link>
        </p>
      }
    >
      <AuthForm error={error} isSubmitting={isSubmitting} mode="register" onSubmit={handleRegister} />
    </AuthLayout>
  );
}
