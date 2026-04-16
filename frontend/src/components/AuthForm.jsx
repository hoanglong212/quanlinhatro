import { useState } from "react";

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
          <span className="text-sm font-medium text-slate-600">Full name</span>
          <input
            className="input-field"
            name="full_name"
            type="text"
            placeholder="Tran Minh Quan"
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
        <span className="text-sm font-medium text-slate-600">Password</span>
        <input
          className="input-field"
          name="password"
          type="password"
          placeholder="At least 6 characters"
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

      <button className="primary-button mt-2" disabled={isSubmitting} type="submit">
        {isSubmitting ? "Please wait..." : isRegister ? "Create account" : "Sign in"}
      </button>
    </form>
  );
}
