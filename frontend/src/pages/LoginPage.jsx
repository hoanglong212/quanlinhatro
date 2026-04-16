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
      eyebrow="Welcome back"
      title="Sign in to TroLy"
      description="Use the seeded MVP auth flow to test protected frontend and backend routes."
      footer={
        <p className="text-sm text-slate-500">
          Need an account?{" "}
          <Link className="font-medium text-teal hover:text-ink" to="/register">
            Create one
          </Link>
        </p>
      }
    >
      <AuthForm error={error} isSubmitting={isSubmitting} mode="login" onSubmit={handleLogin} />
    </AuthLayout>
  );
}

