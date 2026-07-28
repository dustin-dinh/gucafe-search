import { useMutation, useQuery } from "@tanstack/react-query";
import { FormEvent } from "react";
import { Link, useParams } from "react-router";
import { adminApi } from "../services/adminApi";

function Section({
  title,
  children,
}: {
  title: string;
  children: React.ReactNode;
}) {
  return (
    <section className="rounded-xl bg-white p-6 shadow-sm">
      <h2 className="text-xl font-black">{title}</h2>
      <div className="mt-4">{children}</div>
    </section>
  );
}

function SubmitState({
  pending,
  success,
}: {
  pending: boolean;
  success: boolean;
}) {
  return (
    <>
      <button
        className="rounded-lg bg-amber-900 px-4 py-2 font-bold text-white disabled:opacity-50"
        disabled={pending}
      >
        {pending ? "Đang lưu..." : "Lưu"}
      </button>
      {success && <span className="ml-3 text-green-700">Đã lưu.</span>}
    </>
  );
}

export function AdminCafeDetailPage() {
  const { id = "" } = useParams();
  const cafe = useQuery({
    queryKey: ["admin-cafe", id],
    queryFn: () => adminApi.getCafe(id),
  });
  const amenities = useQuery({
    queryKey: ["admin-amenities"],
    queryFn: adminApi.listAmenities,
  });
  const vibes = useQuery({
    queryKey: ["admin-vibes"],
    queryFn: adminApi.listVibes,
  });
  const image = useMutation({
    mutationFn: (url: string) => adminApi.createImage(id, url),
  });
  const social = useMutation({
    mutationFn: ({ platform, url }: { platform: string; url: string }) =>
      adminApi.createSocialLink(id, platform, url),
  });
  const hours = useMutation({
    mutationFn: (items: Parameters<typeof adminApi.replaceOpeningHours>[1]) =>
      adminApi.replaceOpeningHours(id, items),
  });
  const amenitySave = useMutation({
    mutationFn: (items: Parameters<typeof adminApi.replaceAmenities>[1]) =>
      adminApi.replaceAmenities(id, items),
  });
  const vibeSave = useMutation({
    mutationFn: (items: Parameters<typeof adminApi.replaceVibes>[1]) =>
      adminApi.replaceVibes(id, items),
  });

  if (cafe.isPending) return <p>Đang tải chi tiết quán...</p>;
  if (cafe.isError)
    return (
      <p className="text-red-700" role="alert">
        Không thể tải chi tiết quán.
      </p>
    );

  return (
    <>
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <Link className="font-bold text-amber-900" to="/admin/cafes">
            ← Danh sách quán
          </Link>
          <h1 className="mt-3 text-3xl font-black">{cafe.data.name}</h1>
          <p className="text-stone-600">{cafe.data.address}</p>
        </div>
        <Link
          className="rounded-lg border px-5 py-3 font-bold"
          to={`/admin/cafes/${id}/edit`}
        >
          Sửa thông tin chung
        </Link>
      </div>
      <div className="mt-6 grid gap-6 lg:grid-cols-2">
        <Section title="Thông tin chung">
          <dl className="grid grid-cols-2 gap-3 text-sm">
            <dt className="font-bold">Slug</dt>
            <dd>{cafe.data.slug}</dd>
            <dt className="font-bold">Trạng thái</dt>
            <dd>{cafe.data.status}</dd>
            <dt className="font-bold">Tọa độ</dt>
            <dd>
              {cafe.data.latitude}, {cafe.data.longitude}
            </dd>
            <dt className="font-bold">Giá</dt>
            <dd>
              {cafe.data.price_min ?? "—"} – {cafe.data.price_max ?? "—"}
            </dd>
          </dl>
        </Section>
        <Section title="Hình ảnh">
          <form
            className="flex gap-3"
            onSubmit={(event) => {
              event.preventDefault();
              image.mutate(
                String(new FormData(event.currentTarget).get("image_url")),
              );
            }}
          >
            <input
              className="min-w-0 flex-1 rounded-lg border p-2"
              name="image_url"
              placeholder="https://..."
              type="url"
              required
            />
            <SubmitState pending={image.isPending} success={image.isSuccess} />
          </form>
        </Section>
        <Section title="Mạng xã hội">
          <form
            className="grid gap-3 sm:grid-cols-[auto_1fr_auto]"
            onSubmit={(event) => {
              event.preventDefault();
              const data = new FormData(event.currentTarget);
              social.mutate({
                platform: String(data.get("platform")),
                url: String(data.get("url")),
              });
            }}
          >
            <select className="rounded-lg border p-2" name="platform">
              <option value="facebook">Facebook</option>
              <option value="instagram">Instagram</option>
              <option value="tiktok">TikTok</option>
              <option value="website">Website</option>
            </select>
            <input
              className="min-w-0 rounded-lg border p-2"
              name="url"
              placeholder="https://..."
              type="url"
              required
            />
            <SubmitState pending={social.isPending} success={social.isSuccess} />
          </form>
        </Section>
        <Section title="Giờ mở cửa">
          <p className="mb-3 text-sm text-stone-600">
            Giờ đóng nhỏ hơn giờ mở được hiểu là mở qua nửa đêm.
          </p>
          <form
            className="grid gap-3 sm:grid-cols-5"
            onSubmit={(event: FormEvent<HTMLFormElement>) => {
              event.preventDefault();
              const data = new FormData(event.currentTarget);
              const closed = data.get("is_closed") === "on";
              hours.mutate([
                {
                  day_of_week: Number(data.get("day_of_week")),
                  open_time: closed ? null : String(data.get("open_time")),
                  close_time: closed ? null : String(data.get("close_time")),
                  is_closed: closed,
                },
              ]);
            }}
          >
            <select className="rounded-lg border p-2" name="day_of_week">
              {["Thứ hai", "Thứ ba", "Thứ tư", "Thứ năm", "Thứ sáu", "Thứ bảy", "Chủ nhật"].map(
                (day, index) => (
                  <option value={index} key={day}>
                    {day}
                  </option>
                ),
              )}
            </select>
            <input
              aria-label="Giờ mở"
              className="rounded-lg border p-2"
              name="open_time"
              type="time"
              defaultValue="07:00"
            />
            <input
              aria-label="Giờ đóng"
              className="rounded-lg border p-2"
              name="close_time"
              type="time"
              defaultValue="22:00"
            />
            <label className="flex items-center gap-2">
              <input name="is_closed" type="checkbox" /> Đóng cửa
            </label>
            <SubmitState pending={hours.isPending} success={hours.isSuccess} />
          </form>
        </Section>
        <Section title="Tiện ích">
          {amenities.isPending && <p>Đang tải tiện ích...</p>}
          {amenities.data && (
            <form
              onSubmit={(event) => {
                event.preventDefault();
                const selected = new Set(
                  new FormData(event.currentTarget)
                    .getAll("amenity")
                    .map(String),
                );
                amenitySave.mutate(
                  amenities.data.map((item) => ({
                    amenity_id: item.id,
                    available: selected.has(item.id),
                    notes: null,
                  })),
                );
              }}
            >
              <div className="mb-4 grid gap-2 sm:grid-cols-2">
                {amenities.data.map((item) => (
                  <label className="flex gap-2" key={item.id}>
                    <input name="amenity" type="checkbox" value={item.id} />
                    {item.name}
                  </label>
                ))}
              </div>
              <SubmitState
                pending={amenitySave.isPending}
                success={amenitySave.isSuccess}
              />
            </form>
          )}
        </Section>
        <Section title="Điểm gu">
          {vibes.isPending && <p>Đang tải điểm gu...</p>}
          {vibes.data && (
            <form
              onSubmit={(event) => {
                event.preventDefault();
                const data = new FormData(event.currentTarget);
                vibeSave.mutate(
                  vibes.data.map((item) => ({
                    vibe_tag_id: item.id,
                    score: Number(data.get(`vibe-${item.id}`)),
                    source: "admin" as const,
                  })),
                );
              }}
            >
              <div className="mb-4 space-y-3">
                {vibes.data.map((item) => (
                  <label className="grid grid-cols-[9rem_1fr_3rem] gap-3" key={item.id}>
                    <span>{item.name}</span>
                    <input
                      aria-label={`Điểm ${item.name}`}
                      name={`vibe-${item.id}`}
                      type="range"
                      min="0"
                      max="1"
                      step="0.01"
                      defaultValue="0.5"
                      onInput={(event) => {
                        const output = event.currentTarget.nextElementSibling;
                        if (output) output.textContent = event.currentTarget.value;
                      }}
                    />
                    <output>0.5</output>
                  </label>
                ))}
              </div>
              <SubmitState
                pending={vibeSave.isPending}
                success={vibeSave.isSuccess}
              />
            </form>
          )}
        </Section>
      </div>
    </>
  );
}
