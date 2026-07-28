import { useEffect, useState } from "react";
import { Link, Navigate, Outlet, useNavigate } from "react-router";
import { adminApi, adminSession } from "../services/adminApi";

export function AdminLayout() {
  const navigate = useNavigate();
  const [authenticated, setAuthenticated] = useState(
    Boolean(adminSession.getToken()),
  );

  useEffect(() => {
    const unauthorized = () => setAuthenticated(false);
    window.addEventListener("gucafe:unauthorized", unauthorized);
    return () =>
      window.removeEventListener("gucafe:unauthorized", unauthorized);
  }, []);

  if (!authenticated) {
    return <Navigate to="/admin/login" replace />;
  }

  async function logout() {
    await adminApi.logout().catch(() => undefined);
    adminSession.clear();
    navigate("/admin/login", { replace: true });
  }

  return (
    <div className="min-h-screen bg-stone-100 text-stone-900">
      <header className="border-b bg-white">
        <div className="mx-auto flex max-w-7xl items-center gap-5 px-6 py-4">
          <Link className="text-xl font-black text-amber-900" to="/admin/cafes">
            GuCafe Admin
          </Link>
          <Link className="text-sm font-semibold" to="/">
            Xem trang công khai
          </Link>
          <button className="ml-auto text-sm font-semibold" onClick={logout}>
            Đăng xuất
          </button>
        </div>
      </header>
      <main className="mx-auto max-w-7xl px-6 py-8">
        <Outlet />
      </main>
    </div>
  );
}
