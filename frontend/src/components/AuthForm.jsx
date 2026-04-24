import { useState } from "react";

import { Button } from "./ui/button";

export function AuthForm({ mode, onSubmit, isSubmitting, error }) {
  const [formData, setFormData] = useState({
    full_name: "",
    email: "",
    password: "",
  });

  const isRegister = mode === "register";

  function handleChange(event) {
    const { name, value } = event.target;
    setFormData((current) => ({ ...current, [name]: value }));
  }

  async function handleSubmit(event) {
    event.preventDefault();
    const payload = isRegister
      ? formData
      : {
          email: formData.email,
          password: formData.password,
        };

    await onSubmit(payload);
  }

  return (
    <form className="grid gap-4" onSubmit={handleSubmit}>
      {isRegister ? (
        <label className="grid gap-2">
          <span className="text-sm font-medium text-slate-600">Họ và tên</span>
          <input
            className="input-field"
            name="full_name"
            type="text"
          placeholder="Nguyễn Văn An"
            required
            value={formData.full_name}
            onChange={handleChange}
          />
        </label>
      ) : null}

      <label className="grid gap-2">
        <span className="text-sm font-medium text-slate-600">Email</span>
        <input
          className="input-field"
          name="email"
          type="email"
          placeholder="you@example.com"
          required
          value={formData.email}
          onChange={handleChange}
        />
      </label>

      <label className="grid gap-2">
        <span className="text-sm font-medium text-slate-600">Mật khẩu</span>
        <input
          className="input-field"
          name="password"
          type="password"
          placeholder="Ít nhất 6 ký tự"
          required
          minLength={6}
          value={formData.password}
          onChange={handleChange}
        />
      </label>

      {error ? (
        <div className="rounded-2xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">
          {error}
        </div>
      ) : null}

      <Button className="mt-2 w-full" disabled={isSubmitting} type="submit">
        {isSubmitting ? "Vui lòng chờ..." : isRegister ? "Tạo tài khoản" : "Đăng nhập"}
      </Button>
    </form>
  );
}
