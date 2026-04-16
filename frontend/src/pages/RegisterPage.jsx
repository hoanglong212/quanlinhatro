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
      eyebrow="Create account"
      title="Start the TroLy MVP"
      description="Register once, receive a JWT-backed session, and land directly in the protected dashboard."
      footer={
        <p className="text-sm text-slate-500">
          Already have an account?{" "}
          <Link className="font-medium text-teal hover:text-ink" to="/login">
            Sign in
          </Link>
        </p>
      }
    >
      <AuthForm error={error} isSubmitting={isSubmitting} mode="register" onSubmit={handleRegister} />
    </AuthLayout>
  );
}

