import { useQuery } from "@tanstack/react-query";
import { lazy, Suspense, useMemo, useState } from "react";
import { Header } from "../components/layout/Header";
import { CafeCard } from "../features/cafes/CafeCard";
import {
  CafeFilters,
  type FilterState,
} from "../features/filters/CafeFilters";
import { cafeApi } from "../services/api";
import type { Cafe } from "../types/cafe";

const CafeMap = lazy(() => import("../features/map/CafeMap"));

const initialFilters: FilterState = {
  query: "",
  vibes: [],
  maxPrice: 100000,
  sortByRating: false,
};

export function HomePage() {
  const [filters, setFilters] = useState(initialFilters);
  const [selectedCafe, setSelectedCafe] = useState<Cafe | null>(null);
  const cafesQuery = useQuery({ queryKey: ["cafes"], queryFn: cafeApi.list });

  const cafes = useMemo(() => {
    const query = filters.query.trim().toLocaleLowerCase("vi");
    const filtered = (cafesQuery.data?.items ?? []).filter(
      (cafe) =>
        (!query ||
          cafe.name.toLocaleLowerCase("vi").includes(query) ||
          cafe.address.toLocaleLowerCase("vi").includes(query)) &&
        (filters.vibes.length === 0 ||
          filters.vibes.some((vibe) => cafe.vibes.includes(vibe))) &&
        cafe.price_min <= filters.maxPrice,
    );
    return filters.sortByRating
      ? [...filtered].sort((a, b) => b.avg_rating - a.avg_rating)
      : filtered;
  }, [cafesQuery.data, filters]);

  const selectCafe = (cafe: Cafe) => {
    setSelectedCafe(cafe);
    document
      .getElementById(`cafe-${cafe.slug}`)
      ?.scrollIntoView({ behavior: "smooth", block: "nearest" });
  };

  return (
    <div className="min-h-screen bg-cream">
      <Header />
      <main className="mx-auto max-w-[1500px] px-4 py-7 sm:px-6">
        <div className="mb-7 max-w-2xl">
          <p className="mb-2 text-sm font-black uppercase tracking-[0.18em] text-sage">
            Khám phá Thủ Đức
          </p>
          <h1 className="text-3xl font-black tracking-tight text-coffee-900 sm:text-5xl">
            Hôm nay bạn muốn tìm quán có gu gì?
          </h1>
        </div>

        <CafeFilters value={filters} onChange={setFilters} />

        {cafesQuery.isPending && (
          <div role="status" className="grid min-h-72 place-items-center">
            <p className="animate-pulse font-semibold text-coffee-700">
              Đang tìm quán hợp gu...
            </p>
          </div>
        )}

        {cafesQuery.isError && (
          <div role="alert" className="my-10 rounded-2xl bg-red-50 p-6 text-red-800">
            <p className="font-bold">Chưa thể tải danh sách quán.</p>
            <p className="mt-1 text-sm">{cafesQuery.error.message}</p>
            <button
              type="button"
              onClick={() => void cafesQuery.refetch()}
              className="mt-4 rounded-xl bg-red-800 px-4 py-2 font-bold text-white"
            >
              Thử lại
            </button>
          </div>
        )}

        {cafesQuery.isSuccess && (
          <div className="mt-7 grid gap-6 lg:grid-cols-[minmax(360px,0.9fr)_minmax(480px,1.1fr)]">
            <section aria-labelledby="cafe-list-title" className="lg:order-1">
              <div className="mb-4 flex items-end justify-between">
                <div>
                  <h2 id="cafe-list-title" className="text-xl font-black text-coffee-900">
                    Quán dành cho bạn
                  </h2>
                  <p className="text-sm text-stone-600">{cafes.length} kết quả</p>
                </div>
              </div>
              {cafes.length === 0 ? (
                <div className="rounded-2xl border border-dashed border-stone-300 bg-white p-10 text-center">
                  <p className="text-lg font-bold text-coffee-900">
                    Chưa tìm thấy quán phù hợp
                  </p>
                  <p className="mt-2 text-sm text-stone-600">
                    Thử bỏ bớt gu hoặc tăng mức giá tối đa.
                  </p>
                </div>
              ) : (
                <div className="grid gap-4 sm:grid-cols-2 lg:max-h-[720px] lg:overflow-y-auto lg:pr-2">
                  {cafes.map((cafe) => (
                    <CafeCard
                      key={cafe.id}
                      cafe={cafe}
                      selected={selectedCafe?.id === cafe.id}
                      onSelect={selectCafe}
                    />
                  ))}
                </div>
              )}
            </section>
            <section aria-label="Vị trí các quán" className="min-h-[460px] lg:sticky lg:top-4 lg:order-2 lg:h-[720px]">
              <Suspense
                fallback={
                  <div
                    role="status"
                    className="grid h-full min-h-[420px] place-items-center rounded-3xl bg-coffee-100 text-sm font-semibold text-coffee-700"
                  >
                    Đang tải bản đồ...
                  </div>
                }
              >
                <CafeMap
                  cafes={cafes}
                  selectedCafe={selectedCafe}
                  onSelect={selectCafe}
                />
              </Suspense>
            </section>
          </div>
        )}
      </main>
    </div>
  );
}
