import { Link } from "react-router";

export function NotFoundPage() {
  return (
    <main className="grid min-h-screen place-items-center bg-cream p-6 text-center">
      <div>
        <p className="text-7xl font-black text-coffee-100">404</p>
        <h1 className="mt-2 text-2xl font-black text-coffee-900">
          Không tìm thấy trang
        </h1>
        <Link
          to="/"
          className="mt-6 inline-block rounded-xl bg-coffee-700 px-5 py-3 font-bold text-white"
        >
          Về trang chủ
        </Link>
      </div>
    </main>
  );
}
