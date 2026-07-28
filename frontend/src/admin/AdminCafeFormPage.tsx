import { useMutation, useQuery } from "@tanstack/react-query";
import { FormEvent, InputHTMLAttributes, TextareaHTMLAttributes } from "react";
import { Link, useNavigate, useParams } from "react-router";
import { ApiError } from "../services/api";
import { adminApi } from "../services/adminApi";
import type { AdminCafe, AdminCafeWrite } from "../types/admin";

const emptyCafe: AdminCafeWrite = {
  name: "",
  slug: "",
  description: "",
  address: "",
  ward: "",
  district: "",
  city: "TP. Hồ Chí Minh",
  latitude: 10.85,
  longitude: 106.77,
  price_min: null,
  price_max: null,
  avg_rating: 0,
  cover_image_url: null,
  google_maps_url: null,
  status: "draft",
  last_verified_at: null,
};

function Field({
  label,
  ...props
}: InputHTMLAttributes<HTMLInputElement> & { label: string }) {
  return (
    <label className="block font-semibold">
      {label}
      <input className="mt-1 w-full rounded-lg border p-3" {...props} />
    </label>
  );
}

function TextArea({
  label,
  ...props
}: TextareaHTMLAttributes<HTMLTextAreaElement> & { label: string }) {
  return (
    <label className="block font-semibold md:col-span-2">
      {label}
      <textarea className="mt-1 w-full rounded-lg border p-3" {...props} />
    </label>
  );
}

function toWrite(form: FormData): AdminCafeWrite {
  const nullableNumber = (name: string) => {
    const value = String(form.get(name) ?? "");
    return value === "" ? null : Number(value);
  };
  const nullableText = (name: string) => {
    const value = String(form.get(name) ?? "").trim();
    return value || null;
  };
  return {
    name: String(form.get("name")).trim(),
    slug: String(form.get("slug")).trim(),
    description: nullableText("description"),
    address: String(form.get("address")).trim(),
    ward: nullableText("ward"),
    district: nullableText("district"),
    city: String(form.get("city")).trim(),
    latitude: Number(form.get("latitude")),
    longitude: Number(form.get("longitude")),
    price_min: nullableNumber("price_min"),
    price_max: nullableNumber("price_max"),
    avg_rating: Number(form.get("avg_rating")),
    cover_image_url: nullableText("cover_image_url"),
    google_maps_url: nullableText("google_maps_url"),
    status: form.get("status") as AdminCafeWrite["status"],
    last_verified_at: nullableText("last_verified_at"),
  };
}

export function AdminCafeFormPage() {
  const { id } = useParams();
  const navigate = useNavigate();
  const cafe = useQuery({
    queryKey: ["admin-cafe", id],
    queryFn: () => adminApi.getCafe(id!),
    enabled: Boolean(id),
  });
  const save = useMutation({
    mutationFn: (data: AdminCafeWrite) =>
      id ? adminApi.updateCafe(id, data) : adminApi.createCafe(data),
    onSuccess: (saved: AdminCafe) => navigate(`/admin/cafes/${saved.id}`),
  });

  if (id && cafe.isPending) return <p>Đang tải quán...</p>;
  if (id && cafe.isError)
    return (
      <p className="text-red-700" role="alert">
        Không thể tải dữ liệu quán.
      </p>
    );

  const value = cafe.data ?? emptyCafe;

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const data = toWrite(new FormData(event.currentTarget));
    if (
      data.price_min !== null &&
      data.price_max !== null &&
      data.price_max < data.price_min
    ) {
      event.currentTarget.price_max.setCustomValidity(
        "Giá tối đa phải lớn hơn hoặc bằng giá tối thiểu.",
      );
      event.currentTarget.reportValidity();
      return;
    }
    save.mutate(data);
  }

  return (
    <>
      <Link className="font-bold text-amber-900" to="/admin/cafes">
        ← Danh sách quán
      </Link>
      <h1 className="mt-4 text-3xl font-black">
        {id ? "Chỉnh sửa quán" : "Thêm quán"}
      </h1>
      <form
        className="mt-6 grid gap-5 rounded-xl bg-white p-6 shadow-sm md:grid-cols-2"
        onSubmit={submit}
      >
        <Field label="Tên" name="name" defaultValue={value.name} required />
        <Field
          label="Slug"
          name="slug"
          defaultValue={value.slug}
          pattern="[a-z0-9]+(?:-[a-z0-9]+)*"
          required
        />
        <TextArea
          label="Mô tả"
          name="description"
          defaultValue={value.description ?? ""}
        />
        <TextArea
          label="Địa chỉ"
          name="address"
          defaultValue={value.address}
          required
        />
        <Field label="Phường" name="ward" defaultValue={value.ward ?? ""} />
        <Field
          label="Quận"
          name="district"
          defaultValue={value.district ?? ""}
        />
        <Field label="Thành phố" name="city" defaultValue={value.city} required />
        <span />
        <Field
          label="Vĩ độ"
          name="latitude"
          type="number"
          min="-90"
          max="90"
          step="any"
          defaultValue={value.latitude}
          required
        />
        <Field
          label="Kinh độ"
          name="longitude"
          type="number"
          min="-180"
          max="180"
          step="any"
          defaultValue={value.longitude}
          required
        />
        <Field
          label="Giá tối thiểu"
          name="price_min"
          type="number"
          min="0"
          defaultValue={value.price_min ?? ""}
        />
        <Field
          label="Giá tối đa"
          name="price_max"
          type="number"
          min="0"
          defaultValue={value.price_max ?? ""}
          onInput={(event) => event.currentTarget.setCustomValidity("")}
        />
        <Field
          label="Rating"
          name="avg_rating"
          type="number"
          min="0"
          max="5"
          step="0.1"
          defaultValue={value.avg_rating}
          required
        />
        <label className="block font-semibold">
          Trạng thái
          <select
            className="mt-1 w-full rounded-lg border p-3"
            name="status"
            defaultValue={value.status}
          >
            <option value="draft">Bản nháp</option>
            <option value="active">Đang hoạt động</option>
            <option value="hidden">Đã ẩn</option>
            <option value="closed">Đã đóng</option>
          </select>
        </label>
        <Field
          label="Ảnh đại diện URL"
          name="cover_image_url"
          type="url"
          defaultValue={value.cover_image_url ?? ""}
        />
        <Field
          label="Google Maps URL"
          name="google_maps_url"
          type="url"
          defaultValue={value.google_maps_url ?? ""}
        />
        <Field
          label="Ngày xác minh"
          name="last_verified_at"
          type="datetime-local"
          defaultValue={value.last_verified_at?.slice(0, 16) ?? ""}
        />
        <div className="flex items-end">
          <button
            className="w-full rounded-lg bg-amber-900 p-3 font-bold text-white disabled:opacity-50"
            disabled={save.isPending}
          >
            {save.isPending ? "Đang lưu..." : "Lưu quán"}
          </button>
        </div>
        {save.isError && (
          <p className="md:col-span-2 text-red-700" role="alert">
            {save.error instanceof ApiError
              ? save.error.message
              : "Không thể lưu quán."}
          </p>
        )}
      </form>
    </>
  );
}
