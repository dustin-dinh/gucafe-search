import { Link } from "react-router";
import { formatPrice, VIBE_LABELS } from "../../lib/format";
import type { Cafe } from "../../types/cafe";

interface Props {
  cafe: Cafe;
  selected: boolean;
  onSelect: (cafe: Cafe) => void;
}

export function CafeCard({ cafe, selected, onSelect }: Props) {
  return (
    <article
      id={`cafe-${cafe.slug}`}
      onClick={() => onSelect(cafe)}
      className={`overflow-hidden rounded-2xl border bg-white shadow-card transition ${
        selected
          ? "border-coffee-500 ring-2 ring-coffee-100"
          : "border-stone-200 hover:-translate-y-0.5 hover:border-coffee-300"
      }`}
    >
      <img
        src={cafe.cover_image_url}
        alt={`Không gian ${cafe.name}`}
        onError={(event) => {
          if (event.currentTarget.dataset.fallbackApplied) return;
          event.currentTarget.dataset.fallbackApplied = "true";
          event.currentTarget.src = "/cafe-placeholder.svg";
        }}
        className="h-40 w-full object-cover"
        loading="lazy"
      />
      <div className="space-y-3 p-4">
        <div className="flex items-start justify-between gap-3">
          <div>
            <h3 className="font-bold text-coffee-900">{cafe.name}</h3>
            <p className="mt-1 line-clamp-1 text-sm text-stone-600">
              {cafe.address}
            </p>
          </div>
          <span className="whitespace-nowrap rounded-full bg-amber-50 px-2 py-1 text-sm font-bold text-amber-700">
            ★ {cafe.avg_rating.toFixed(1)}
          </span>
        </div>
        <p className="text-sm font-semibold text-coffee-700">
          {formatPrice(cafe.price_min, cafe.price_max)}
        </p>
        <div className="flex flex-wrap gap-1.5">
          {cafe.vibes.map((vibe) => (
            <span
              key={vibe}
              className="rounded-full bg-coffee-50 px-2 py-1 text-xs font-medium text-coffee-700"
            >
              {VIBE_LABELS[vibe]}
            </span>
          ))}
        </div>
        <div className="flex gap-2">
          <Link
            to={`/cafes/${cafe.slug}`}
            className="flex-1 rounded-xl bg-coffee-700 px-3 py-2 text-center text-sm font-bold text-white hover:bg-coffee-900 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-coffee-500"
          >
            Xem chi tiết
          </Link>
          <a
            href={cafe.google_maps_url}
            target="_blank"
            rel="noreferrer"
            onClick={(event) => event.stopPropagation()}
            className="rounded-xl border border-stone-300 px-3 py-2 text-sm font-bold text-stone-700 hover:border-coffee-500"
          >
            Chỉ đường
          </a>
        </div>
      </div>
    </article>
  );
}
