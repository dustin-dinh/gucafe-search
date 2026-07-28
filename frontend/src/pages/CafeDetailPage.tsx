import { useQuery } from "@tanstack/react-query";
import { Link, useParams } from "react-router";
import { Header } from "../components/layout/Header";
import { formatPrice, VIBE_LABELS } from "../lib/format";
import { cafeApi } from "../services/api";

export function CafeDetailPage() {
  const { slug = "" } = useParams();
  const cafeQuery = useQuery({
    queryKey: ["cafe", slug],
    queryFn: () => cafeApi.getBySlug(slug),
    enabled: Boolean(slug),
  });

  return (
    <div className="min-h-screen bg-cream">
      <Header />
      <main className="mx-auto max-w-5xl px-4 py-8 sm:px-6">
        <Link
          to="/"
          className="inline-flex rounded-lg py-2 font-bold text-coffee-700 hover:text-coffee-900 focus-visible:outline focus-visible:outline-2 focus-visible:outline-coffee-500"
        >
          ← Quay lại danh sách
        </Link>
        {cafeQuery.isPending && (
          <p role="status" className="py-20 text-center text-coffee-700">
            Đang tải thông tin quán...
          </p>
        )}
        {cafeQuery.isError && (
          <div role="alert" className="my-12 rounded-2xl bg-red-50 p-8">
            <h1 className="text-xl font-bold text-red-900">
              Không thể hiển thị quán
            </h1>
            <p className="mt-2 text-red-700">{cafeQuery.error.message}</p>
          </div>
        )}
        {cafeQuery.data && (
          <article className="mt-4 overflow-hidden rounded-3xl border border-stone-200 bg-white shadow-card">
            <img
              src={cafeQuery.data.cover_image_url}
              alt={`Không gian ${cafeQuery.data.name}`}
              onError={(event) => {
                if (event.currentTarget.dataset.fallbackApplied) return;
                event.currentTarget.dataset.fallbackApplied = "true";
                event.currentTarget.src = "/cafe-placeholder.svg";
              }}
              className="h-64 w-full object-cover sm:h-96"
            />
            <div className="grid gap-8 p-6 sm:p-10 md:grid-cols-[1.4fr_0.6fr]">
              <div>
                <div className="flex flex-wrap items-center gap-3">
                  <h1 className="text-3xl font-black text-coffee-900 sm:text-4xl">
                    {cafeQuery.data.name}
                  </h1>
                  <span className="rounded-full bg-amber-50 px-3 py-1 font-bold text-amber-700">
                    ★ {cafeQuery.data.avg_rating.toFixed(1)}
                  </span>
                </div>
                <p className="mt-4 leading-7 text-stone-700">
                  {cafeQuery.data.description}
                </p>
                <dl className="mt-7 space-y-4">
                  <div>
                    <dt className="font-bold text-coffee-900">Địa chỉ</dt>
                    <dd className="text-stone-600">
                      {cafeQuery.data.address}, {cafeQuery.data.city}
                    </dd>
                  </div>
                  <div>
                    <dt className="font-bold text-coffee-900">Khoảng giá</dt>
                    <dd className="text-stone-600">
                      {formatPrice(
                        cafeQuery.data.price_min,
                        cafeQuery.data.price_max,
                      )}
                    </dd>
                  </div>
                  <div>
                    <dt className="font-bold text-coffee-900">Giờ mở cửa</dt>
                    <dd className="mt-1 space-y-1 text-stone-600">
                      {Object.entries(cafeQuery.data.opening_hours).map(
                        ([days, hours]) => (
                          <p key={days}>
                            {days}: {hours}
                          </p>
                        ),
                      )}
                    </dd>
                  </div>
                </dl>
              </div>
              <aside className="space-y-6">
                <div>
                  <h2 className="font-black text-coffee-900">Gu quán</h2>
                  <div className="mt-2 flex flex-wrap gap-2">
                    {cafeQuery.data.vibes.map((vibe) => (
                      <span
                        key={vibe}
                        className="rounded-full bg-coffee-50 px-3 py-1 text-sm font-semibold text-coffee-700"
                      >
                        {VIBE_LABELS[vibe]}
                      </span>
                    ))}
                  </div>
                </div>
                <div>
                  <h2 className="font-black text-coffee-900">Tiện ích</h2>
                  <ul className="mt-2 space-y-2 text-stone-700">
                    {cafeQuery.data.amenities.map((amenity) => (
                      <li key={amenity}>✓ {amenity}</li>
                    ))}
                  </ul>
                </div>
                <a
                  href={cafeQuery.data.google_maps_url}
                  target="_blank"
                  rel="noreferrer"
                  className="block rounded-xl bg-coffee-700 px-4 py-3 text-center font-bold text-white hover:bg-coffee-900"
                >
                  Mở Google Maps
                </a>
                {Object.entries(cafeQuery.data.social_links).map(
                  ([platform, url]) => (
                    <a
                      key={platform}
                      href={url}
                      target="_blank"
                      rel="noreferrer"
                      className="block text-center font-bold capitalize text-coffee-700 underline underline-offset-4"
                    >
                      {platform}
                    </a>
                  ),
                )}
              </aside>
            </div>
          </article>
        )}
      </main>
    </div>
  );
}
