import type { VibeCode } from "../types/cafe";

export const VIBE_LABELS: Record<VibeCode, string> = {
  study: "Học bài",
  drink_quality: "Nước ngon",
  photography: "Chụp hình",
  affordable: "Giá rẻ",
};

const currency = new Intl.NumberFormat("vi-VN", {
  style: "currency",
  currency: "VND",
  maximumFractionDigits: 0,
});

export function formatPrice(min: number, max: number): string {
  return `${currency.format(min)} – ${currency.format(max)}`;
}
