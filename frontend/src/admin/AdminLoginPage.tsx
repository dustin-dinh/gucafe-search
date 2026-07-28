import { FormEvent, useState } from "react";
import { Navigate, useNavigate } from "react-router";
import { ApiError } from "../services/api";
import { adminApi, adminSession } from "../services/adminApi";

export function AdminLoginPage() {
  const navigate = useNavigate();
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  if (adminSession.getToken()) {
    return <Navigate to="/admin/cafes" replace />;
  }

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    setSubmitting(true);
    const data = new FormData(event.currentTarget);
    try {
      const response = await adminApi.login(
        String(data.get("email")),
        String(data.get("password")),
      );
      adminSession.setToken(response.access_token);
      navigate("/admin/cafes", { replace: true });
    } catch (caught) {
      setError(
        caught instanceof ApiError
          ? caught.message
          : "Không thể đăng nhập. Vui lòng thử lại.",
      );
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <main className="grid min-h-screen place-items-center bg-amber-50 p-6">
      <form
        className="w-full max-w-md rounded-2xl bg-white p-8 shadow-xl"
        onSubmit={submit}
      >
        <p className="font-bold uppercase tracking-widest text-amber-800">
          GuCafe Finder
        </p>
        <h1 className="mt-2 text-3xl font-black">Đăng nhập quản trị</h1>
        <label className="mt-7 block font-semibold">
          Email
          <input
            className="mt-2 w-full rounded-lg border p-3"
            name="email"
            type="email"
            autoComplete="username"
            required
          />
        </label>
        <label className="mt-4 block font-semibold">
          Mật khẩu
          <input
            className="mt-2 w-full rounded-lg border p-3"
            name="password"
            type="password"
            autoComplete="current-password"
            required
          />
        </label>
        {error && (
          <p className="mt-4 rounded-lg bg-red-50 p-3 text-red-800" role="alert">
            {error}
          </p>
        )}
        <button
          className="mt-6 w-full rounded-lg bg-amber-900 p-3 font-bold text-white disabled:opacity-50"
          disabled={submitting}
        >
          {submitting ? "Đang đăng nhập..." : "Đăng nhập"}
        </button>
      </form>
    </main>
  );
}
