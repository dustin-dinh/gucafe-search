import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { FormEvent, useState } from "react";
import { Link } from "react-router";
import { adminApi } from "../services/adminApi";

export function AdminCafeListPage() {
  const queryClient = useQueryClient();
  const [query, setQuery] = useState("");
  const [status, setStatus] = useState("");
  const cafes = useQuery({
    queryKey: ["admin-cafes", query, status],
    queryFn: () => adminApi.listCafes(query, status),
  });
  const hide = useMutation({
    mutationFn: adminApi.hideCafe,
    onSuccess: () =>
      queryClient.invalidateQueries({ queryKey: ["admin-cafes"] }),
  });

  function search(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const data = new FormData(event.currentTarget);
    setQuery(String(data.get("q") ?? ""));
    setStatus(String(data.get("status") ?? ""));
  }

  return (
    <>
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-3xl font-black">Quản lý quán</h1>
          <p className="text-stone-600">Tìm, chỉnh sửa và ẩn dữ liệu quán.</p>
        </div>
        <Link
          className="rounded-lg bg-amber-900 px-5 py-3 font-bold text-white"
          to="/admin/cafes/new"
        >
          Thêm quán
        </Link>
      </div>
      <form
        className="mt-6 flex flex-wrap gap-3 rounded-xl bg-white p-4 shadow-sm"
        onSubmit={search}
      >
        <input
          className="min-w-64 flex-1 rounded-lg border p-3"
          name="q"
          placeholder="Tìm tên hoặc địa chỉ"
        />
        <select className="rounded-lg border p-3" name="status">
          <option value="">Mọi trạng thái</option>
          <option value="active">Đang hoạt động</option>
          <option value="draft">Bản nháp</option>
          <option value="hidden">Đã ẩn</option>
          <option value="closed">Đã đóng</option>
        </select>
        <button className="rounded-lg border px-5 font-bold">Tìm</button>
      </form>
      {cafes.isPending && <p className="mt-8">Đang tải danh sách...</p>}
      {cafes.isError && (
        <p className="mt-8 text-red-700" role="alert">
          Không thể tải danh sách quán.
        </p>
      )}
      {cafes.data?.items.length === 0 && (
        <p className="mt-8 rounded-xl bg-white p-8 text-center">
          Chưa có quán phù hợp.
        </p>
      )}
      {cafes.data && cafes.data.items.length > 0 && (
        <div className="mt-6 overflow-x-auto rounded-xl bg-white shadow-sm">
          <table className="w-full min-w-[900px] text-left text-sm">
            <thead className="bg-stone-50">
              <tr>
                {[
                  "Tên",
                  "Địa chỉ",
                  "Quận",
                  "Giá",
                  "Rating",
                  "Status",
                  "Xác minh",
                  "Cập nhật",
                  "Thao tác",
                ].map((heading) => (
                  <th className="p-4" key={heading}>
                    {heading}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {cafes.data.items.map((cafe) => (
                <tr className="border-t" key={cafe.id}>
                  <td className="p-4 font-bold">{cafe.name}</td>
                  <td className="p-4">{cafe.address}</td>
                  <td className="p-4">{cafe.district || "—"}</td>
                  <td className="p-4">
                    {cafe.price_min ?? "—"}–{cafe.price_max ?? "—"}
                  </td>
                  <td className="p-4">{cafe.avg_rating}</td>
                  <td className="p-4">{cafe.status}</td>
                  <td className="p-4">
                    {cafe.last_verified_at?.slice(0, 10) || "—"}
                  </td>
                  <td className="p-4">{cafe.updated_at.slice(0, 10)}</td>
                  <td className="p-4">
                    <div className="flex gap-3">
                      <Link
                        className="font-bold text-amber-900"
                        to={`/admin/cafes/${cafe.id}`}
                      >
                        Xem
                      </Link>
                      <Link
                        className="font-bold text-amber-900"
                        to={`/admin/cafes/${cafe.id}/edit`}
                      >
                        Sửa
                      </Link>
                      {cafe.status !== "hidden" && (
                        <button
                          className="font-bold text-red-700"
                          disabled={hide.isPending}
                          onClick={() => {
                            if (window.confirm(`Ẩn quán “${cafe.name}”?`)) {
                              hide.mutate(cafe.id);
                            }
                          }}
                        >
                          Ẩn
                        </button>
                      )}
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
          <p className="border-t p-4 text-stone-600">
            Tổng cộng: {cafes.data.total}
          </p>
        </div>
      )}
    </>
  );
}
