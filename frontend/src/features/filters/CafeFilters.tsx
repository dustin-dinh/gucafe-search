import { VIBE_LABELS } from "../../lib/format";
import type { VibeCode } from "../../types/cafe";

export interface FilterState {
  query: string;
  vibes: VibeCode[];
  maxPrice: number;
  sortByRating: boolean;
}

interface Props {
  value: FilterState;
  onChange: (next: FilterState) => void;
}

const vibeCodes = Object.keys(VIBE_LABELS) as VibeCode[];

export function CafeFilters({ value, onChange }: Props) {
  const toggleVibe = (vibe: VibeCode) => {
    const vibes = value.vibes.includes(vibe)
      ? value.vibes.filter((item) => item !== vibe)
      : [...value.vibes, vibe];
    onChange({ ...value, vibes });
  };

  return (
    <section aria-label="Bộ lọc quán" className="space-y-4">
      <label className="block">
        <span className="sr-only">Tìm theo tên hoặc địa chỉ</span>
        <input
          type="search"
          value={value.query}
          onChange={(event) =>
            onChange({ ...value, query: event.target.value })
          }
          placeholder="Tìm tên quán hoặc địa chỉ..."
          className="w-full rounded-2xl border border-stone-300 bg-white px-4 py-3 text-coffee-900 shadow-sm outline-none transition focus:border-coffee-500 focus:ring-4 focus:ring-coffee-100"
        />
      </label>

      <div className="flex flex-wrap gap-2" aria-label="Chọn gu quán">
        {vibeCodes.map((vibe) => {
          const selected = value.vibes.includes(vibe);
          return (
            <button
              key={vibe}
              type="button"
              aria-pressed={selected}
              onClick={() => toggleVibe(vibe)}
              className={`rounded-full border px-3 py-2 text-sm font-semibold transition focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-coffee-500 ${
                selected
                  ? "border-coffee-700 bg-coffee-700 text-white"
                  : "border-stone-300 bg-white text-stone-700 hover:border-coffee-500"
              }`}
            >
              {VIBE_LABELS[vibe]}
            </button>
          );
        })}
      </div>

      <div className="grid gap-3 sm:grid-cols-[1fr_auto_auto] sm:items-end">
        <label className="text-sm font-medium text-stone-700">
          Giá tối đa: {(value.maxPrice / 1000).toFixed(0)}k
          <input
            type="range"
            min="30000"
            max="100000"
            step="10000"
            value={value.maxPrice}
            onChange={(event) =>
              onChange({ ...value, maxPrice: Number(event.target.value) })
            }
            className="mt-2 block w-full accent-coffee-700"
          />
        </label>
        <label className="flex items-center gap-2 rounded-xl border border-stone-300 bg-white px-3 py-2 text-sm font-medium">
          <input
            type="checkbox"
            checked={value.sortByRating}
            onChange={(event) =>
              onChange({ ...value, sortByRating: event.target.checked })
            }
            className="accent-coffee-700"
          />
          Rating cao trước
        </label>
        <button
          type="button"
          onClick={() =>
            onChange({
              query: "",
              vibes: [],
              maxPrice: 100000,
              sortByRating: false,
            })
          }
          className="rounded-xl px-3 py-2 text-sm font-bold text-coffee-700 hover:bg-coffee-100 focus-visible:outline focus-visible:outline-2 focus-visible:outline-coffee-500"
        >
          Xóa bộ lọc
        </button>
      </div>
    </section>
  );
}
