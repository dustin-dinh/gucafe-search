export type VibeCode =
  | "study"
  | "drink_quality"
  | "photography"
  | "affordable";

export interface Cafe {
  id: string;
  name: string;
  slug: string;
  description: string;
  address: string;
  ward: string | null;
  district: string;
  city: string;
  latitude: number;
  longitude: number;
  price_min: number;
  price_max: number;
  avg_rating: number;
  cover_image_url: string;
  images: string[];
  google_maps_url: string;
  status: string;
  vibes: VibeCode[];
  amenities: string[];
  opening_hours: Record<string, string>;
  social_links: Record<string, string>;
  last_verified_at: string;
}

export interface CafeListResponse {
  items: Cafe[];
  total: number;
  limit: number;
  offset: number;
}
